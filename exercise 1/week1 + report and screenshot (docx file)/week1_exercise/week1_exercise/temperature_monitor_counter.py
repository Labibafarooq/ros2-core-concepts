import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64
from collections import deque

THRESHOLD = 30.0
WINDOW = 20  # last 20 readings

class TemperatureMonitorCounter(Node):
    def __init__(self):
        super().__init__('temperature_monitor_counter')
        self.sub = self.create_subscription(Float64, '/temperature', self._cb, 10)
        self.last_readings = deque(maxlen=WINDOW)
        self.total_seen = 0
        self.get_logger().info('temperature_monitor_counter started. Listening on /temperature ...')

    def _cb(self, msg: Float64):
        value = float(msg.data)
        self.last_readings.append(value)
        self.total_seen += 1

        # Same behavior as Task 2
        if value > THRESHOLD:
            self.get_logger().warn(f'WARNING: {value:.2f} °C exceeds {THRESHOLD:.1f} °C')
        else:
            self.get_logger().info(f'OK: {value:.2f} °C')

        # After every 20 readings, report % violations over the last 20
        if len(self.last_readings) == WINDOW and (self.total_seen % WINDOW == 0):
            violations = sum(1 for v in self.last_readings if v > THRESHOLD)
            percent = 100.0 * violations / WINDOW
            self.get_logger().info(
                f'Last {WINDOW} readings: {violations}/{WINDOW} '
                f'({percent:.1f}%) above {THRESHOLD:.1f} °C'
            )

def main():
    rclpy.init()
    node = TemperatureMonitorCounter()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
