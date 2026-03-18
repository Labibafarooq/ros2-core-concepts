#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from visualization_msgs.msg import Marker, MarkerArray
from builtin_interfaces.msg import Duration

class BeaconMarkers(Node):
    def __init__(self):
        super().__init__('beacon_markers')
        self.payload_pose = None
        self.goal_pose = None

        self.sub_payload = self.create_subscription(
            PoseStamped, '/tb3/payload_pose', self.on_payload, 10)
        self.sub_goal = self.create_subscription(
            PoseStamped, '/tb3/goal', self.on_goal, 10)

        # Publish as MarkerArray on /tb3/markers (easier to add in RViz)
        self.pub = self.create_publisher(MarkerArray, '/tb3/markers', 10)

        self.declare_parameter('rate_hz', 10.0)
        dt = 1.0 / float(self.get_parameter('rate_hz').value)
        self.timer = self.create_timer(dt, self.publish_markers)

        self.get_logger().info('beacon_markers -> /tb3/markers (payload + goal markers)')

    def on_payload(self, msg: PoseStamped):
        self.payload_pose = msg

    def on_goal(self, msg: PoseStamped):
        self.goal_pose = msg

    def make_marker(self, pose_msg: PoseStamped, ns: str, mid: int, r, g, b, scale_xyz):
        m = Marker()
        m.header = pose_msg.header
        m.ns = ns
        m.id = mid
        m.type = Marker.SPHERE
        m.action = Marker.ADD
        m.pose = pose_msg.pose
        m.scale.x, m.scale.y, m.scale.z = scale_xyz
        m.color.r, m.color.g, m.color.b = r, g, b
        m.color.a = 1.0
        m.lifetime = Duration(sec=0, nanosec=0)
        return m

    def publish_markers(self):
        arr = MarkerArray()
        if self.payload_pose is not None:
            arr.markers.append(
                self.make_marker(self.payload_pose, 'payload', 1, 0.2, 0.8, 0.2, (0.12, 0.12, 0.12))
            )
        if self.goal_pose is not None:
            arr.markers.append(
                self.make_marker(self.goal_pose, 'goal', 2, 0.9, 0.2, 0.2, (0.16, 0.16, 0.16))
            )
        if arr.markers:
            self.pub.publish(arr)

def main():
    rclpy.init()
    node = BeaconMarkers()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
