#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import BatteryState
from std_msgs.msg import String

class TelemetryPub(Node):
    def __init__(self):
        super().__init__('telemetry_pub')
        self.latest_speed = None
        self.latest_batt = None

        self.sub_odom = self.create_subscription(Odometry, '/odom', self.on_odom, 10)
        self.sub_batt = self.create_subscription(BatteryState, '/battery_state', self.on_batt, 10)
        self.pub = self.create_publisher(String, '/tb3/status', 10)

        self.declare_parameter('rate_hz', 5.0)
        dt = 1.0 / float(self.get_parameter('rate_hz').value)
        self.timer = self.create_timer(dt, self.publish_status)

        self.get_logger().info('telemetry_pub listening to /odom and /battery_state')

    def on_odom(self, msg: Odometry):
        v = msg.twist.twist.linear
        self.latest_speed = math.sqrt(v.x*v.x + v.y*v.y + v.z*v.z)

    def on_batt(self, msg: BatteryState):
        self.latest_batt = msg

    def publish_status(self):
        if self.latest_speed is None or self.latest_batt is None:
            return
        pct = (self.latest_batt.percentage or 0.0) * 100.0
        volt = self.latest_batt.voltage
        text = f"Speed: {self.latest_speed:.3f} m/s | Battery: {pct:.1f}% @ {volt:.2f} V"
        self.pub.publish(String(data=text))

def main():
    rclpy.init()
    node = TelemetryPub()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
