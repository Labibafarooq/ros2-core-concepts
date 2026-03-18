#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
from tf2_ros import Buffer, TransformListener, TransformException

class PayloadListener(Node):
    """Listen TF base_link←payload and publish PoseStamped + diagnostics."""
    def __init__(self):
        super().__init__("payload_listener")
        self.declare_parameters("", [
            ("target_frame", "base_link"),
            ("source_frame", "payload"),
            ("lookup_rate_hz", 20.0),
            ("diagnostic_timeout_sec", 2.0),
        ])
        self.target = self.get_parameter("target_frame").value
        self.source = self.get_parameter("source_frame").value
        self.timeout = float(self.get_parameter("diagnostic_timeout_sec").value)

        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)

        self.pose_pub = self.create_publisher(PoseStamped, "/tb3/payload_pose", 10)
        self.diag_pub = self.create_publisher(String, "/tb3/diagnostics", 10)
        self.last_ok = self.get_clock().now()

        dt = 1.0 / float(self.get_parameter("lookup_rate_hz").value)
        self.create_timer(dt, self.tick)
        self.get_logger().info(f"Listening TF {self.target} <- {self.source}")

    def tick(self):
        try:
            tf = self.buffer.lookup_transform(self.target, self.source, rclpy.time.Time())
            pose = PoseStamped()
            pose.header = tf.header
            pose.header.frame_id = self.target
            pose.pose.position.x = tf.transform.translation.x
            pose.pose.position.y = tf.transform.translation.y
            pose.pose.position.z = tf.transform.translation.z
            pose.pose.orientation = tf.transform.rotation
            self.pose_pub.publish(pose)
            self.last_ok = self.get_clock().now()
        except TransformException as e:
            now = self.get_clock().now()
            if (now - self.last_ok).nanoseconds * 1e-9 > self.timeout:
                msg = String()
                msg.data = f"[payload_listener] TF lookup failed >{self.timeout:.1f}s: {e}"
                self.diag_pub.publish(msg)

def main():
    rclpy.init()
    node = PayloadListener()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
