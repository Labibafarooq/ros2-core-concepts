import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

THRESHOLD = 30.0  # fixed warning level


class TemperatureMonitor(Node):
    def __init__(self):
        super().__init__('temperature_monitor')
        self.subscription = self.create_subscription(
            Float64,
            '/temperature',
            self.callback_temperature,
            10)
        self.get_logger().info('temperature_monitor started. Listening on /temperature ...')

    def callback_temperature(self, msg):
        value = msg.data
        if value > THRESHOLD:
            self.get_logger().warn(f'⚠️  Temperature {value:.2f} °C exceeds {THRESHOLD:.1f} °C!')
        else:
            self.get_logger().info(f'Temperature OK: {value:.2f} °C')


def main():
    rclpy.init()
    node = TemperatureMonitor()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
