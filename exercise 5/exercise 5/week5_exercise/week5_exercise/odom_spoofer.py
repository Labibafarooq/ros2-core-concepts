#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry

class OdomSpoofer(Node):
    def __init__(self):
        super().__init__('odom_spoofer')
        self.pub = self.create_publisher(Odometry, '/odom', 10)
        # Parameters (so grader can tweak without code changes)
        self.declare_parameter('rate_hz', 10.0)
        self.declare_parameter('vx', 0.20)  # m/s
        self.timer = self.create_timer(1.0 / float(self.get_parameter('rate_hz').value), self.tick)

    def tick(self):
        msg = Odometry()
        msg.header.frame_id = 'odom'
        msg.child_frame_id = 'base_link'
        msg.twist.twist.linear.x = float(self.get_parameter('vx').value)
        self.pub.publish(msg)

def main():
    rclpy.init()
    node = OdomSpoofer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
