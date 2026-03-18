#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy, ReliabilityPolicy, HistoryPolicy
from geometry_msgs.msg import PoseStamped

class GoalSpoofer(Node):
    def __init__(self):
        super().__init__('goal_spoofer')
        # Latched-like: TRANSIENT_LOCAL keeps the last message for late subscribers
        qos = QoSProfile(
            depth=1,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            reliability=ReliabilityPolicy.RELIABLE,
            history=HistoryPolicy.KEEP_LAST
        )
        self.pub = self.create_publisher(PoseStamped, '/tb3/goal', qos)
        # Parameters
        self.declare_parameter('x', 1.0)
        self.declare_parameter('y', 0.5)
        self.declare_parameter('z', 0.0)
        self.publish_once()

    def publish_once(self):
        msg = PoseStamped()
        msg.header.frame_id = 'world'
        msg.pose.position.x = float(self.get_parameter('x').value)
        msg.pose.position.y = float(self.get_parameter('y').value)
        msg.pose.position.z = float(self.get_parameter('z').value)
        msg.pose.orientation.w = 1.0
        self.pub.publish(msg)
        self.get_logger().info('Published /tb3/goal once.')
        # Exit shortly after to keep process clean
        self.create_timer(0.5, self.shutdown)

    def shutdown(self):
        rclpy.shutdown()

def main():
    rclpy.init()
    node = GoalSpoofer()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
