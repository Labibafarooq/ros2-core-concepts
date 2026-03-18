#!/usr/bin/env python3
import os
import csv
import math
from typing import List, Tuple

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.qos import QoSProfile, QoSDurabilityPolicy, QoSHistoryPolicy

from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from ament_index_python.packages import get_package_share_directory
import yaml


def yaw_to_quat(z_yaw: float) -> Tuple[float, float, float, float]:
    """Convert yaw (rad) to quaternion (x,y,z,w)."""
    half = z_yaw * 0.5
    return 0.0, 0.0, math.sin(half), math.cos(half)


class WaypointNavClient(Node):
    """
    Loads 2D waypoints (x,y,yaw) from YAML and sends them sequentially to
    nav2 NavigateToPose. Publishes the current goal to /tb3/current_goal and
    logs CSV results to ~/.ros/waypoint_results.csv.
    """

    def __init__(self) -> None:
        super().__init__('waypoint_nav_client')

        # Parameters (overridable at launch)
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('timeout_sec', 60.0)
        self.declare_parameter('dry_run', False)

        # Default YAML file installed with the package
        installed_yaml = os.path.join(
            get_package_share_directory('week5_exercise'), 'config', 'waypoints.yaml'
        )
        self.declare_parameter('yaml_path', installed_yaml)

        # Default CSV in ~/.ros
        default_csv = os.path.join(os.path.expanduser('~'), '.ros', 'waypoint_results.csv')
        self.declare_parameter('result_csv', default_csv)

        # Read params
        self._frame_id: str = self.get_parameter('frame_id').get_parameter_value().string_value
        self._timeout: float = self.get_parameter('timeout_sec').get_parameter_value().double_value
        self._dry_run: bool = self.get_parameter('dry_run').get_parameter_value().bool_value
        yaml_param: str = self.get_parameter('yaml_path').get_parameter_value().string_value
        self._yaml_path: str = self._resolve_yaml_path(yaml_param, installed_yaml)
        self._csv_path: str = self.get_parameter('result_csv').get_parameter_value().string_value

        # Load waypoints
        self._waypoints = self._load_waypoints(self._yaml_path, self._frame_id)

        # Publisher for visualization (latched/transient local)
        qos = QoSProfile(
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=1,
            durability=QoSDurabilityPolicy.TRANSIENT_LOCAL
        )
        self._goal_pub = self.create_publisher(PoseStamped, '/tb3/current_goal', qos)

        # Action client
        self._action_client = ActionClient(self, NavigateToPose, '/navigate_to_pose')
        self.get_logger().info('Binding to action server: /navigate_to_pose')

        # Ensure CSV exists with header
        os.makedirs(os.path.dirname(self._csv_path), exist_ok=True)
        if not os.path.exists(self._csv_path):
            with open(self._csv_path, 'w', newline='') as f:
                csv.writer(f).writerow(['index', 'x', 'y', 'yaw', 'result', 'elapsed_sec', 'mode'])

        # One-shot startup timer (prevents generator/subscript errors)
        self._start_timer = self.create_timer(0.2, self._start_once)

        self.get_logger().info(
            f'WaypointNavClient started | dry_run={self._dry_run} | '
            f'timeout={self._timeout:.1f}s | yaml={self._yaml_path} | csv={self._csv_path}'
        )

    # ---------- helpers ----------

    def _resolve_yaml_path(self, path: str, default_file: str) -> str:
        """Resolve yaml_path param to a real file; fall back to installed default if needed."""
        # Empty or directory -> default
        if not path or os.path.isdir(path):
            return default_file

        # If relative, resolve relative to the package share
        if not os.path.isabs(path):
            base = get_package_share_directory('week5_exercise')
            path = os.path.normpath(os.path.join(base, path))

        # If still invalid, warn and use default
        if os.path.isdir(path) or not os.path.exists(path):
            self.get_logger().warn(
                f'yaml_path invalid ("{path}"); falling back to installed: {default_file}'
            )
            return default_file

        return path

    def _load_waypoints(self, path: str, frame_id: str) -> List[PoseStamped]:
        with open(path, 'r') as f:
            data = yaml.safe_load(f) or {}

        wps = []
        frame = data.get('frame_id', frame_id)
        for wp in data.get('waypoints', []):
            x = float(wp['x'])
            y = float(wp['y'])
            yaw = float(wp.get('yaw', 0.0))
            qx, qy, qz, qw = yaw_to_quat(yaw)

            msg = PoseStamped()
            msg.header.frame_id = frame
            msg.pose.position.x = x
            msg.pose.position.y = y
            msg.pose.position.z = 0.0
            msg.pose.orientation.x = qx
            msg.pose.orientation.y = qy
            msg.pose.orientation.z = qz
            msg.pose.orientation.w = qw
            wps.append(msg)

        if not wps:
            self.get_logger().warn('No waypoints found in YAML — using origin (0,0,0)')
            msg = PoseStamped()
            msg.header.frame_id = frame
            msg.pose.orientation.w = 1.0
            wps.append(msg)
        return wps

    def _publish_goal(self, pose: PoseStamped):
        pose.header.stamp = self.get_clock().now().to_msg()
        self._goal_pub.publish(pose)

    def _append_csv(self, row):
        with open(self._csv_path, 'a', newline='') as f:
            csv.writer(f).writerow(row)

    # ---------- start flow ----------

    def _start_once(self):
        # cancel one-shot timer
        if getattr(self, '_start_timer', None) is not None:
            try:
                self._start_timer.cancel()
            except Exception:
                pass
            self._start_timer = None

        if self._dry_run:
            self._run_dry()
            return

        # Wait briefly for Nav2; if missing, fall back to dry
        if not self._action_client.wait_for_server(timeout_sec=10.0):
            self.get_logger().warn('Nav2 action server not available; switching to dry_run.')
            self._run_dry()
            return

        self._run_with_nav2()

    # ---------- modes ----------

    def _run_dry(self):
        mode = 'dry'
        for idx, pose in enumerate(self._waypoints):
            self._publish_goal(pose)
            # emulate ~3s of travel
            start = self.get_clock().now()
            while (self.get_clock().now() - start).nanoseconds < int(3.0 * 1e9):
                rclpy.spin_once(self, timeout_sec=0.05)
            self._append_csv([
                idx,
                f'{pose.pose.position.x:.3f}',
                f'{pose.pose.position.y:.3f}',
                f'{2.0*math.atan2(pose.pose.orientation.z, pose.pose.orientation.w):.3f}',
                'success',
                f'{3.000:.3f}',
                mode
            ])
        self.get_logger().info(f'All waypoints processed (dry). CSV: {self._csv_path}')
        self.destroy_node()
        rclpy.shutdown()

    def _run_with_nav2(self):
        mode = 'nav2'
        for idx, pose in enumerate(self._waypoints):
            self._publish_goal(pose)

            goal_msg = NavigateToPose.Goal()
            goal_msg.pose = pose

            start_time = self.get_clock().now()
            send_future = self._action_client.send_goal_async(goal_msg)
            rclpy.spin_until_future_complete(self, send_future, timeout_sec=self._timeout)

            if not send_future.done() or send_future.result() is None:
                elapsed = (self.get_clock().now() - start_time).nanoseconds / 1e9
                self._append_csv([idx, f'{pose.pose.position.x:.3f}', f'{pose.pose.position.y:.3f}',
                                  f'{2.0*math.atan2(pose.pose.orientation.z, pose.pose.orientation.w):.3f}',
                                  'timeout', f'{elapsed:.3f}', mode])
                self.get_logger().warn(f'Waypoint {idx} timed out sending goal.')
                continue

            goal_handle = send_future.result()
            if not goal_handle.accepted:
                elapsed = (self.get_clock().now() - start_time).nanoseconds / 1e9
                self._append_csv([idx, f'{pose.pose.position.x:.3f}', f'{pose.pose.position.y:.3f}',
                                  f'{2.0*math.atan2(pose.pose.orientation.z, pose.pose.orientation.w):.3f}',
                                  'rejected', f'{elapsed:.3f}', mode])
                self.get_logger().warn(f'Waypoint {idx} rejected by server.')
                continue

            # Wait for result
            result_future = goal_handle.get_result_async()
            rclpy.spin_until_future_complete(self, result_future, timeout_sec=self._timeout)
            elapsed = (self.get_clock().now() - start_time).nanoseconds / 1e9

            if not result_future.done() or result_future.result() is None:
                self._append_csv([idx, f'{pose.pose.position.x:.3f}', f'{pose.pose.position.y:.3f}',
                                  f'{2.0*math.atan2(pose.pose.orientation.z, pose.pose.orientation.w):.3f}',
                                  'timeout', f'{elapsed:.3f}', mode])
                self.get_logger().warn(f'Waypoint {idx} result timeout.')
                continue

            status = result_future.result().status
            result_text = 'success' if status == 4 else f'status_{status}'
            self._append_csv([idx, f'{pose.pose.position.x:.3f}', f'{pose.pose.position.y:.3f}',
                              f'{2.0*math.atan2(pose.pose.orientation.z, pose.pose.orientation.w):.3f}',
                              result_text, f'{elapsed:.3f}', mode])
            self.get_logger().info(f'Waypoint {idx} -> {result_text} in {elapsed:.2f}s')

        self.get_logger().info(f'All waypoints processed. CSV: {self._csv_path}')
        self.destroy_node()
        rclpy.shutdown()


def main():
    rclpy.init()
    node = WaypointNavClient()
    rclpy.spin(node)


if __name__ == '__main__':
    main()
