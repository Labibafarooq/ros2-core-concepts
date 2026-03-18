#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import BatteryState
from std_msgs.msg import Header

class BatterySim(Node):
    def __init__(self):
        super().__init__('battery_sim')
        self.declare_parameter('initial_percentage', 1.0)   # 1.0 == 100%
        self.declare_parameter('discharge_per_sec', 0.0005) # ~0.05% per second
        self.declare_parameter('rate_hz', 10.0)
        self.declare_parameter('voltage_full', 12.6)
        self.declare_parameter('voltage_empty', 10.5)

        self.percentage = float(self.get_parameter('initial_percentage').value)
        self.discharge = float(self.get_parameter('discharge_per_sec').value)
        self.v_full = float(self.get_parameter('voltage_full').value)
        self.v_empty = float(self.get_parameter('voltage_empty').value)

        self.pub = self.create_publisher(BatteryState, '/battery_state', 10)
        dt = 1.0 / float(self.get_parameter('rate_hz').value)
        self.timer = self.create_timer(dt, self.tick)

        self.get_logger().info(
            f'battery_sim started (initial={self.percentage*100:.1f}%, d={self.discharge*100:.3f}%/s)'
        )

    def tick(self):
        self.percentage = max(0.0, self.percentage - self.discharge)
        msg = BatteryState()
        msg.header = Header()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.percentage = self.percentage
        msg.power_supply_status = BatteryState.POWER_SUPPLY_STATUS_DISCHARGING
        msg.voltage = self.v_empty + (self.v_full - self.v_empty) * self.percentage
        msg.present = True
        self.pub.publish(msg)

def main():
    rclpy.init()
    node = BatterySim()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

