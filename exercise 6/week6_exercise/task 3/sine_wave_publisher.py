#!/usr/bin/env python3
import math

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class SineWavePublisher(Node):
    """Publishes y(t) = amplitude * sin(omega * t) on /sine_wave."""

    def __init__(self):
        super().__init__('sine_wave_publisher')

        # Declare parameters with defaults
        self.declare_parameter('amplitude', 1.0)
        self.declare_parameter('omega', 2.0)        # rad/s
        self.declare_parameter('publish_hz', 20.0)  # Hz

        # Read parameter values
        self.amplitude = float(self.get_parameter('amplitude').value)
        self.omega = float(self.get_parameter('omega').value)
        self.publish_hz = float(self.get_parameter('publish_hz').value)

        self._start_time = self.get_clock().now()

        self._publisher = self.create_publisher(Float32, '/sine_wave', 10)
        period = 1.0 / self.publish_hz
        self._timer = self.create_timer(period, self._timer_callback)

        self.get_logger().info(
            f'Starting sine_wave_publisher with amplitude={self.amplitude}, '
            f'omega={self.omega} rad/s, publish_hz={self.publish_hz} Hz'
        )

    def _timer_callback(self):
        """Timer callback to compute and publish the sine value."""
        now = self.get_clock().now()
        dt = (now - self._start_time).nanoseconds * 1e-9

        y = self.amplitude * math.sin(self.omega * dt)

        msg = Float32()
        msg.data = float(y)
        self._publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = SineWavePublisher()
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
