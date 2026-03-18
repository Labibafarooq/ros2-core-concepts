#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped

def quat_from_yaw(yaw: float):
    cy = math.cos(yaw * 0.5)
    sy = math.sin(yaw * 0.5)
    return (0.0, 0.0, sy, cy)

class PosePublisher(Node):
    """
    Publishes PoseStamped on /target_pose in frame_id (default 'world').
    The pose follows a circle of radius r with angular speed omega.
    """
    def __init__(self):
        super().__init__('pose_publisher')

        # Parameters
        self.declare_parameter('frame_id', 'world')
        self.declare_parameter('r', 1.0)         # radius [m]
        self.declare_parameter('omega', 0.5)     # angular speed [rad/s]
        self.declare_parameter('z', 0.0)         # constant z [m]
        self.declare_parameter('rate_hz', 10.0)  # publish rate

        self.frame_id = self.get_parameter('frame_id').get_parameter_value().string_value
        self.r = float(self.get_parameter('r').value)
        self.omega = float(self.get_parameter('omega').value)
        self.z = float(self.get_parameter('z').value)
        self.rate_hz = float(self.get_parameter('rate_hz').value)

        self.pub = self.create_publisher(PoseStamped, '/target_pose', 10)

        period = 1.0 / self.rate_hz if self.rate_hz > 0 else 0.1
        self.t0 = self.get_clock().now()
        self.timer = self.create_timer(period, self.tick)

        self.get_logger().info(
            f"Publishing /target_pose @ {self.rate_hz:.1f} Hz | "
            f"radius={self.r}, omega={self.omega} rad/s, z={self.z}, frame='{self.frame_id}'"
        )

    def tick(self):
        now = self.get_clock().now()
        t = (now.nanoseconds - self.t0.nanoseconds) * 1e-9

        x = self.r * math.cos(self.omega * t)
        y = self.r * math.sin(self.omega * t)

        # Optional: orientation roughly tangent to the circle
        yaw = math.atan2(self.r * self.omega * math.cos(self.omega * t),
                         -self.r * self.omega * math.sin(self.omega * t))
        qx, qy, qz, qw = quat_from_yaw(yaw)

        msg = PoseStamped()
        msg.header.stamp = now.to_msg()
        msg.header.frame_id = self.frame_id
        msg.pose.position.x = x
        msg.pose.position.y = y
        msg.pose.position.z = self.z
        msg.pose.orientation.x = qx
        msg.pose.orientation.y = qy
        msg.pose.orientation.z = qz
        msg.pose.orientation.w = qw

        self.pub.publish(msg)

def main():
    rclpy.init()
    node = PosePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
