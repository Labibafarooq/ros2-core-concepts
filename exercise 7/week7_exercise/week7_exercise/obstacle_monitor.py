import math

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    ReliabilityPolicy,
    HistoryPolicy,
    qos_profile_sensor_data,
)
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool


class ObstacleMonitor(Node):
    """Monitor /scan and publish /safety/violation when obstacles get too close."""

    def __init__(self) -> None:
        super().__init__('obstacle_monitor')

        # Parameters
        self.declare_parameter('use_sensor_qos', True)
        self.declare_parameter('min_distance_threshold', 0.5)
        self.declare_parameter('violation_topic', '/safety/violation')

        use_sensor_qos = bool(self.get_parameter('use_sensor_qos').value)
        threshold = float(self.get_parameter('min_distance_threshold').value)
        violation_topic = str(self.get_parameter('violation_topic').value)

        # Build QoS for subscription
        if use_sensor_qos:
            scan_qos = qos_profile_sensor_data
            self.get_logger().info('Using qos_profile_sensor_data for /scan subscription.')
        else:
            scan_qos = QoSProfile(
                history=HistoryPolicy.KEEP_LAST,
                depth=10,
                reliability=ReliabilityPolicy.RELIABLE,
            )
            self.get_logger().info('Using custom RELIABLE QoS for /scan subscription.')

        self._threshold = threshold

        # Publisher QoS: reliable, small depth
        pub_qos = QoSProfile(
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
            reliability=ReliabilityPolicy.RELIABLE,
        )

        self._pub_violation = self.create_publisher(Bool, violation_topic, pub_qos)
        self._sub_scan = self.create_subscription(
            LaserScan,
            '/scan',
            self._on_scan,
            scan_qos,
        )

        self.get_logger().info(
            f'ObstacleMonitor started with threshold={self._threshold:.2f} m, '
            f'publishing Bool on {violation_topic}.'
        )

    def _on_scan(self, msg: LaserScan) -> None:
        """Callback for LaserScan messages: compute min range, publish violation, log latency."""
        # Compute minimal valid range
        min_range = math.inf
        for r in msg.ranges:
            if math.isfinite(r) and msg.range_min <= r <= msg.range_max:
                if r < min_range:
                    min_range = r

        if not math.isfinite(min_range):
            # No valid ranges
            min_range = float('inf')

        violation = min_range < self._threshold

        out = Bool()
        out.data = violation
        self._pub_violation.publish(out)

        # Latency: now - header.stamp
        msg_time = Time.from_msg(msg.header.stamp)
        now = self.get_clock().now()
        latency = (now - msg_time).nanoseconds * 1e-9

        self.get_logger().info(
            f'min_range={min_range:.3f} m, '
            f'violation={violation}, '
            f'latency={latency:.4f} s'
        )


def main(args=None) -> None:
    rclpy.init(args=args)
    node = ObstacleMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
