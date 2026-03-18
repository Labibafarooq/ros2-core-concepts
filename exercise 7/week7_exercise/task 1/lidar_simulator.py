import math
import random

import rclpy
from rclpy.node import Node
from rclpy.clock import Clock
from rclpy.qos import (
    QoSProfile,
    HistoryPolicy,
    ReliabilityPolicy,
    DurabilityPolicy,
    qos_profile_sensor_data,
)
from sensor_msgs.msg import LaserScan


class LidarSimulator(Node):
    """Simulated LiDAR publishing LaserScan on /scan at configurable QoS."""

    def __init__(self) -> None:
        super().__init__('lidar_simulator')

        # --- Parameters ---
        # Publishing rate
        self.declare_parameter('publish_hz', 30.0)

        # Scan geometry
        self.declare_parameter('frame_id', 'laser')
        self.declare_parameter('angle_min', -math.pi / 2)   # -90 deg
        self.declare_parameter('angle_max', math.pi / 2)    # +90 deg
        self.declare_parameter('num_readings', 360)
        self.declare_parameter('range_min', 0.1)
        self.declare_parameter('range_max', 10.0)

        # Noise
        self.declare_parameter('noise_stddev', 0.05)

        # QoS mode: 'sensor_data' or 'custom'
        self.declare_parameter('qos_mode', 'sensor_data')

        # Custom QoS parameters (used if qos_mode == 'custom')
        self.declare_parameter('qos_history', 'keep_last')          # keep_last / keep_all
        self.declare_parameter('qos_depth', 10)
        self.declare_parameter('qos_reliability', 'best_effort')    # best_effort / reliable
        self.declare_parameter('qos_durability', 'volatile')        # volatile / transient_local

        # Build QoS profile
        qos = self._create_qos_profile()

        self.publisher = self.create_publisher(LaserScan, '/scan', qos)

        publish_hz = float(self.get_parameter('publish_hz').value)
        period = 1.0 / publish_hz if publish_hz > 0.0 else 1.0

        self._angle_min = float(self.get_parameter('angle_min').value)
        self._angle_max = float(self.get_parameter('angle_max').value)
        self._num_readings = int(self.get_parameter('num_readings').value)
        self._range_min = float(self.get_parameter('range_min').value)
        self._range_max = float(self.get_parameter('range_max').value)
        self._noise_stddev = float(self.get_parameter('noise_stddev').value)
        self._frame_id = str(self.get_parameter('frame_id').value)

        self._angle_increment = (
            (self._angle_max - self._angle_min) / max(self._num_readings, 1)
        )

        self.get_logger().info(
            f'Starting lidar_simulator with mode={self.get_parameter("qos_mode").value}, '
            f'rate={publish_hz} Hz, '
            f'FOV=[{self._angle_min:.2f}, {self._angle_max:.2f}], '
            f'num_readings={self._num_readings}'
        )

        self._timer = self.create_timer(period, self._on_timer)
        self._t = 0.0  # internal time, used for simple obstacle pattern

    def _create_qos_profile(self) -> QoSProfile:
        """Create a QoSProfile from parameters."""
        mode = str(self.get_parameter('qos_mode').value)

        if mode == 'sensor_data':
            # Predefined profile: BestEffort, depth=10, volatile
            return qos_profile_sensor_data

        # Custom profile
        history_param = str(self.get_parameter('qos_history').value).lower()
        reliability_param = str(self.get_parameter('qos_reliability').value).lower()
        durability_param = str(self.get_parameter('qos_durability').value).lower()
        depth_param = int(self.get_parameter('qos_depth').value)

        history = (
            HistoryPolicy.KEEP_ALL
            if history_param == 'keep_all'
            else HistoryPolicy.KEEP_LAST
        )

        reliability = (
            ReliabilityPolicy.RELIABLE
            if reliability_param == 'reliable'
            else ReliabilityPolicy.BEST_EFFORT
        )

        durability = (
            DurabilityPolicy.TRANSIENT_LOCAL
            if durability_param == 'transient_local'
            else DurabilityPolicy.VOLATILE
        )

        qos = QoSProfile(
            history=history,
            depth=depth_param,
            reliability=reliability,
            durability=durability,
        )

        self.get_logger().info(
            f'Using custom QoS: history={history_param}, depth={depth_param}, '
            f'reliability={reliability_param}, durability={durability_param}'
        )
        return qos

    def _on_timer(self) -> None:
        """Publish a synthetic LaserScan with noise."""
        now = self.get_clock().now()

        msg = LaserScan()
        msg.header.stamp = now.to_msg()  # Header.stamp must reflect publish time
        msg.header.frame_id = self._frame_id

        msg.angle_min = self._angle_min
        msg.angle_max = self._angle_max
        msg.angle_increment = self._angle_increment
        msg.time_increment = 0.0
        msg.scan_time = 0.0
        msg.range_min = self._range_min
        msg.range_max = self._range_max

        # Simple synthetic environment: mostly a wall around 5 m,
        # with one "moving" obstacle closer.
        ranges = []
        obstacle_center_idx = int(
            (math.sin(self._t) * 0.5 + 0.5) * (self._num_readings - 1)
        )
        for i in range(self._num_readings):
            base = 5.0
            if abs(i - obstacle_center_idx) < 5:
                base = 1.0  # obstacle close
            noisy = random.gauss(base, self._noise_stddev)
            noisy = max(self._range_min, min(self._range_max, noisy))
            ranges.append(noisy)

        msg.ranges = ranges

        self.publisher.publish(msg)
        self._t += 0.05


def main(args=None) -> None:
    rclpy.init(args=args)
    node = LidarSimulator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
