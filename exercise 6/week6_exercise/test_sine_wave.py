import threading
import time

import pytest
import rclpy
from rclpy.executors import MultiThreadedExecutor
from std_msgs.msg import Float32

from week6_exercise.sine_wave_publisher import SineWavePublisher


@pytest.fixture(scope='module')
def ros_context():
    """Initialize and shutdown rclpy once per module."""
    rclpy.init()
    yield
    rclpy.shutdown()


def test_sine_wave_publisher_messages_and_bounds(ros_context):
    """Verify sine_wave_publisher publishes dynamic, bounded values."""
    node_pub = SineWavePublisher()
    amplitude = node_pub.amplitude
    values = []

    class Listener(rclpy.node.Node):
        def __init__(self):
            super().__init__('sine_wave_listener')
            self.create_subscription(Float32, '/sine_wave', self._cb, 10)

        def _cb(self, msg: Float32):
            values.append(msg.data)

    node_sub = Listener()

    executor = MultiThreadedExecutor()
    executor.add_node(node_pub)
    executor.add_node(node_sub)

    thread = threading.Thread(target=executor.spin, daemon=True)
    thread.start()

    N = 5
    timeout = time.time() + 5.0

    try:
        # Wait until we have at least N messages or timeout
        while time.time() < timeout and len(values) < N:
            time.sleep(0.1)

        # 1) At least N messages arrived
        assert len(values) >= N, (
            f'Expected at least {N} /sine_wave messages, got {len(values)}.'
        )

        # 2) Values change over time (not constant)
        first = values[0]
        changing = any(abs(v - first) > 1e-4 for v in values[1:])
        assert changing, 'Sine wave values appear constant; expected variation over time.'

        # 3) Values within amplitude bounds (+ epsilon)
        epsilon = 0.01
        for v in values:
            assert abs(v) <= amplitude + epsilon, (
                f'Sine value {v} exceeded amplitude bound {amplitude} + {epsilon}.'
            )

    finally:
        executor.shutdown()
        node_pub.destroy_node()
        node_sub.destroy_node()
        thread.join(timeout=1.0)
