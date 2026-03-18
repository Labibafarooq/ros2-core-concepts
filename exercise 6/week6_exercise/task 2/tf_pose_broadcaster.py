#!/usr/bin/env python3
import math

from geometry_msgs.msg import TransformStamped
import rclpy
from rclpy.node import Node
from tf2_ros import TransformBroadcaster


def yaw_to_quaternion(yaw: float):
    """Convert yaw (rad) to a quaternion (x, y, z, w) for rotation around Z."""
    half = yaw * 0.5
    return (0.0, 0.0, math.sin(half), math.cos(half))


class TFPoseBroadcaster(Node):
    """
    Broadcasts a transform map -> robot_base that moves in a circle.

    x(t) = R cos(ω t)
    y(t) = R sin(ω t)
    yaw(t) = ω t
    """

    def __init__(self):
        super().__init__('tf_pose_broadcaster')

        # Simple fixed motion parameters
        self.radius = 1.0            # meters
        self.angular_velocity = 0.5  # rad/s
        self.publish_hz = 20.0       # Hz

        self._start_time = self.get_clock().now()
        self._broadcaster = TransformBroadcaster(self)

        period = 1.0 / self.publish_hz
        self._timer = self.create_timer(period, self._timer_cb)

        self.get_logger().info(
            f'Starting TF Pose Broadcaster: radius={self.radius}, '
            f'omega={self.angular_velocity} rad/s, '
            f'publish_hz={self.publish_hz} Hz'
        )

    def _timer_cb(self):
        now = self.get_clock().now()
        dt = (now - self._start_time).nanoseconds * 1e-9  # seconds since start

        # Circular trajectory
        x = self.radius * math.cos(self.angular_velocity * dt)
        y = self.radius * math.sin(self.angular_velocity * dt)
        yaw = self.angular_velocity * dt

        qx, qy, qz, qw = yaw_to_quaternion(yaw)

        t = TransformStamped()
        t.header.stamp = now.to_msg()
        t.header.frame_id = 'map'
        t.child_frame_id = 'robot_base'
        t.transform.translation.x = float(x)
        t.transform.translation.y = float(y)
        t.transform.translation.z = 0.0
        t.transform.rotation.x = qx
        t.transform.rotation.y = qy
        t.transform.rotation.z = qz
        t.transform.rotation.w = qw

        self._broadcaster.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = TFPoseBroadcaster()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
