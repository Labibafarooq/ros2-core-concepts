#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster, StaticTransformBroadcaster

def rpy_to_quat(roll, pitch, yaw):
    cr, sr = math.cos(roll/2), math.sin(roll/2)
    cp, sp = math.cos(pitch/2), math.sin(pitch/2)
    cy, sy = math.cos(yaw/2), math.sin(yaw/2)
    return (
        sr*cp*cy - cr*sp*sy,
        cr*sp*cy + sr*cp*sy,
        cr*cp*sy - sr*sp*cy,
        cr*cp*cy + sr*sp*sy,
    )

class PayloadBroadcaster(Node):
    """Broadcast static world→base_link and dynamic base_link→payload."""
    def __init__(self):
        super().__init__("payload_broadcaster")

        # static world -> base_link
        self.static_br = StaticTransformBroadcaster(self)
        base = TransformStamped()
        base.header.stamp = self.get_clock().now().to_msg()
        base.header.frame_id = "world"
        base.child_frame_id = "base_link"
        base.transform.translation.x = 0.0
        base.transform.translation.y = 0.0
        base.transform.translation.z = 0.0
        base.transform.rotation.w = 1.0
        self.static_br.sendTransform(base)

        # dynamic base_link -> payload
        self.declare_parameters("", [
            ("x", 0.25), ("y", 0.0), ("z", 0.10),
            ("roll", 0.0), ("pitch", 0.0), ("yaw", 0.0),
            ("rate_hz", 30.0),
        ])
        self.br = TransformBroadcaster(self)
        dt = 1.0 / float(self.get_parameter("rate_hz").value)
        self.create_timer(dt, self.publish_tf)
        self.get_logger().info("Broadcasting TF: world→base_link (static), base_link→payload (dynamic)")

    def publish_tf(self):
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = "base_link"
        t.child_frame_id = "payload"
        t.transform.translation.x = float(self.get_parameter("x").value)
        t.transform.translation.y = float(self.get_parameter("y").value)
        t.transform.translation.z = float(self.get_parameter("z").value)
        qx, qy, qz, qw = rpy_to_quat(
            float(self.get_parameter("roll").value),
            float(self.get_parameter("pitch").value),
            float(self.get_parameter("yaw").value),
        )
        t.transform.rotation.x = qx
        t.transform.rotation.y = qy
        t.transform.rotation.z = qz
        t.transform.rotation.w = qw
        self.br.sendTransform(t)

def main():
    rclpy.init()
    node = PayloadBroadcaster()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == "__main__":
    main()
