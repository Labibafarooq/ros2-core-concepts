import random
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

class TemperatureSensor(Node):
    def __init__(self):
        super().__init__('temperature_sensor')
        self.pub = self.create_publisher(Float64, '/temperature', 10)
        self.timer = self.create_timer(1.0, self.publish_temp)
        self.get_logger().info('temperature_sensor started.')

    def publish_temp(self):
        value = random.uniform(15.0, 45.0)
        msg = Float64()
        msg.data = value
        self.pub.publish(msg)
        self.get_logger().info(f'Published temperature: {value:.2f} °C')

def main():
    rclpy.init()
    node = TemperatureSensor()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
