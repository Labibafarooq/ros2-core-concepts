#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster

def quat_from_yaw(yaw: float):
    cy = math.cos(yaw * 0.5)
    sy = math.sin(yaw * 0.5)
    return (0.0, 0.0, sy, cy)

class DynamicBroadcaster(Node):
    """
    MISCONFIG #2 — Swapped Parent/Child Frames
    Publishes WRONG transform: sensor_frame -> base_link
    (should be base_link -> sensor_frame)
    """

    def __init__(self):
        super().__init__('dynamic_broadcaster')

        # Parameters
        self.declare_parameter('z0', 0.2)
        self.declare_parameter('A',  0.1)
        self.declare_parameter('f',  0.5)
        self.declare_parameter('R',  0.5)
        self.declare_parameter('r',  0.25)
        self.declare_parameter('rate_hz', 10.0)

        self.z0 = float(self.get_parameter('z0').value)
        self.A  = float(self.get_parameter('A').value)
        self.f  = float(self.get_parameter('f').value)
        self.R  = float(self.get_parameter('R').value)
        self.r  = float(self.get_parameter('r').value)
        self.rate_hz = float(self.get_parameter('rate_hz').value)

        # Broadcaster setup
        self.br = TransformBroadcaster(self)
        period = 1.0 / self.rate_hz if self.rate_hz > 0 else 0.1
        self.t0 = self.get_clock().now()
        self.timer = self.create_timer(period, self.tick)

        # Log misconfiguration header
        self.get_logger().info(
            f"[MISCONFIG2] RUNNING FILE: {__file__} | "
            f"Dynamic TF sensor_frame->base_link @ {self.rate_hz:.1f} Hz | "
            f"z(t)= {self.z0}+{self.A}*sin(2π*{self.f}*t), yaw(t)= {self.R}*sin(2π*{self.r}*t)"
        )

    def tick(self):
        now = self.get_clock().now()
        t = (now.nanoseconds - self.t0.nanoseconds) * 1e-9

        z   = self.z0 + self.A * math.sin(2.0 * math.pi * self.f * t)
        yaw = self.R  * math.sin(2.0 * math.pi * self.r * t)
        qx, qy, qz, qw = quat_from_yaw(yaw)

        msg = TransformStamped()
        msg.header.stamp = now.to_msg()
#misconfig2
        # ❌ WRONG ON PURPOSE: Swapped parent and child
        msg.header.frame_id = 'sensor_frame'   # should have been 'base_link'
        msg.child_frame_id  = 'base_link'      # should have been 'sensor_frame'

        msg.transform.translation.x = 0.0
        msg.transform.translation.y = 0.0
        msg.transform.translation.z = z
        msg.transform.rotation.x = qx
        msg.transform.rotation.y = qy
        msg.transform.rotation.z = qz
        msg.transform.rotation.w = qw

        self.br.sendTransform(msg)
        # Optional: keep visible log of what’s being sent
        self.get_logger().info(f"Publishing WRONG TF {msg.header.frame_id} -> {msg.child_frame_id}")

def main():
    rclpy.init()
    node = DynamicBroadcaster()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
