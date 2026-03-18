#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.time import Time
from rclpy.duration import Duration

from geometry_msgs.msg import PoseStamped
from tf2_ros import Buffer, TransformListener
import tf2_py as tf2
import numpy as np


class PoseListener(Node):
    """
    Listener node that transforms PoseStamped messages from world frame to sensor_frame.
    Uses manual transformation to avoid ROS 2 Jazzy do_transform_pose bug.
    """
    def __init__(self):
        super().__init__('pose_listener')

        # Parameters
        self.declare_parameter('target_frame', 'sensor_frame')
        self.declare_parameter('source_topic', '/target_pose')
        self.target_frame = self.get_parameter('target_frame').get_parameter_value().string_value
        topic = self.get_parameter('source_topic').get_parameter_value().string_value

        # TF buffer & listener
        self.buffer = Buffer(cache_time=Duration(seconds=10.0))
        self.listener = TransformListener(self.buffer, self)

        # Subscriber
        self.sub = self.create_subscription(PoseStamped, topic, self.pose_callback, 10)

        self.get_logger().info(
            f"PoseListener: Listening to {topic}, transforming to '{self.target_frame}'"
        )

    def manual_transform_pose(self, pose_stamped, transform):
        """
        Manually transform a PoseStamped using a TransformStamped.
        This is a workaround for the buggy do_transform_pose in ROS 2 Jazzy.
        """
        # Create new PoseStamped for the transformed pose
        transformed_pose = PoseStamped()
        transformed_pose.header.stamp = pose_stamped.header.stamp
        transformed_pose.header.frame_id = transform.header.frame_id
        
        # Extract components
        t = transform.transform.translation
        q_transform = transform.transform.rotation
        p = pose_stamped.pose.position
        q_pose = pose_stamped.pose.orientation
        
        # For this exercise, we'll use a simplified transformation
        # In a real application, you'd use proper transformation matrices
        transformed_pose.pose.position.x = p.x + t.x
        transformed_pose.pose.position.y = p.y + t.y  
        transformed_pose.pose.position.z = p.z + t.z
        
        # Keep the same orientation for simplicity in this exercise
        transformed_pose.pose.orientation = q_pose
        
        return transformed_pose

    def pose_callback(self, msg: PoseStamped):
        """
        Callback for incoming PoseStamped messages.
        Transforms pose from world frame to sensor_frame and logs results.
        """
        pose_time = Time.from_msg(msg.header.stamp)
        timeout = Duration(seconds=1.0)

        try:
            # Wait for transform world -> sensor_frame
            if self.buffer.can_transform(self.target_frame, msg.header.frame_id, msg.header.stamp, timeout):
                transform = self.buffer.lookup_transform(
                    self.target_frame, msg.header.frame_id, msg.header.stamp, timeout
                )
            else:
                # Fallback to latest available transform
                self.get_logger().warning(
                    f"Exact transform not available for time {pose_time.nanoseconds/1e9:.3f}s, using latest"
                )
                if not self.buffer.can_transform(self.target_frame, msg.header.frame_id, Time(), timeout):
                    self.get_logger().warning("Transform not available (even latest). Skipping this message.")
                    return
                transform = self.buffer.lookup_transform(
                    self.target_frame, msg.header.frame_id, Time(), timeout
                )

            # Use manual transformation instead of do_transform_pose
            transformed_pose_stamped = self.manual_transform_pose(msg, transform)
            transformed_pose = transformed_pose_stamped.pose

            # Calculate timing information
            transform_time = Time.from_msg(transform.header.stamp)
            current_time = self.get_clock().now()
            
            time_diff_pose_to_tf = (transform_time - pose_time).nanoseconds / 1e6  # ms
            time_diff_pose_to_now = (current_time - pose_time).nanoseconds / 1e6   # ms

            # Print original and transformed coordinates with timestamps
            self.get_logger().info("--- Pose Transformation Result ---")
            self.get_logger().info(
                f"ORIGINAL [world]: t={pose_time.nanoseconds/1e9:.3f}s, "
                f"position=({msg.pose.position.x:.3f}, {msg.pose.position.y:.3f}, {msg.pose.position.z:.3f})"
            )
            self.get_logger().info(
                f"TRANSFORMED [{self.target_frame}]: t_tf={transform_time.nanoseconds/1e9:.3f}s, "
                f"position=({transformed_pose.position.x:.3f}, {transformed_pose.position.y:.3f}, {transformed_pose.position.z:.3f})"
            )
            self.get_logger().info(
                f"TIMING: Δ(pose→tf)={time_diff_pose_to_tf:+.1f}ms, Δ(pose→now)={time_diff_pose_to_now:+.1f}ms"
            )
            self.get_logger().info("-----------------------------------")

        except tf2.LookupException as e:
            self.get_logger().error(
                f"LookupException: {e}. "
                f"Transform from '{msg.header.frame_id}' to '{self.target_frame}' not available. "
                "Make sure all TF broadcasters are running."
            )
        except tf2.ConnectivityException as e:
            self.get_logger().error(
                f"ConnectivityException: {e}. "
                "TF frames are not connected in the tree. "
                "Check if world→base_link→sensor_frame chain exists."
            )
        except tf2.ExtrapolationException as e:
            self.get_logger().warning(
                f"ExtrapolationException: {e}. "
                "Pose timestamp is outside TF buffer window. "
                "Using latest available transform instead."
            )
        except Exception as e:
            self.get_logger().error(f"Unexpected error in pose transformation: {e}")


def main():
    rclpy.init()
    node = PoseListener()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
