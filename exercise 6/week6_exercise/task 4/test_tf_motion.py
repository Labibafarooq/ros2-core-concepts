import threading
import time

import pytest
import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.time import Time

import tf2_ros

from week6_exercise.tf_pose_broadcaster import TFPoseBroadcaster


@pytest.fixture(scope='module')
def ros_context():
    """Initialize and shutdown rclpy once per module."""
    rclpy.init()
    yield
    rclpy.shutdown()


def test_tf_motion_changes_and_is_fresh(ros_context):
    # Start the TF broadcaster node
    broadcaster = TFPoseBroadcaster()

    # Node that will hold the TF2 Buffer and TransformListener
    tf_node = rclpy.create_node('tf_motion_test_node')
    buffer = tf2_ros.Buffer()
    tf_node.tf_listener = tf2_ros.TransformListener(buffer, tf_node, spin_thread=False)

    # Spin both nodes
    executor = MultiThreadedExecutor()
    executor.add_node(broadcaster)
    executor.add_node(tf_node)

    executor_thread = threading.Thread(target=executor.spin, daemon=True)
    executor_thread.start()

    transforms = []
    deadline = time.time() + 5.0  # collect for up to 5 seconds

    try:
        # Collect at least 2 transforms
        while time.time() < deadline and len(transforms) < 2:
            try:
                tf_msg = buffer.lookup_transform(
                    'map',          # target_frame
                    'robot_base',   # source_frame
                    Time()          # latest available
                )
                transforms.append(tf_msg)
                time.sleep(0.5)
            except (tf2_ros.LookupException,
                    tf2_ros.ConnectivityException,
                    tf2_ros.ExtrapolationException):
                time.sleep(0.1)

        # ---- Assertions ----

        assert len(transforms) >= 2, 'Did not receive enough TF messages.'

        # 1) Check motion
        t0 = transforms[0].transform.translation
        t1 = transforms[-1].transform.translation
        dx = t1.x - t0.x
        dy = t1.y - t0.y
        moved_distance = (dx ** 2 + dy ** 2) ** 0.5

        assert moved_distance > 1e-3, (
            f'Robot did not appear to move in TF (distance={moved_distance}).'
        )

        # 2) Check timestamps advanced
        stamp0 = transforms[0].header.stamp
        stamp1 = transforms[-1].header.stamp

        dt = (stamp1.sec - stamp0.sec) + (stamp1.nanosec - stamp0.nanosec) * 1e-9

        assert dt > 0.1, (
            f'TF timestamps did not advance enough (Δt={dt:.3f}s).'
        )

    finally:
        executor.shutdown()
        broadcaster.destroy_node()
        tf_node.destroy_node()
        executor_thread.join(timeout=1.0)
