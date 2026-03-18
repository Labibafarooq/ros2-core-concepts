#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from week3_exercise.action import SlewToSetpoint

class SlewClient(Node):
    def __init__(self):
        super().__init__('slew_client')
        # Parameter (can be overridden from CLI)
        self.declare_parameter('goal_target', 2.5)
        # Action client
        self._ac = ActionClient(self, SlewToSetpoint, '/slew_to_setpoint')
        self._goal_handle = None

    def send(self):
        target = float(self.get_parameter('goal_target').value)
        self.get_logger().info(f'Connecting to /slew_to_setpoint …')
        if not self._ac.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('Action server not available')
            rclpy.shutdown()
            return
        goal = SlewToSetpoint.Goal()
        goal.target = target
        self.get_logger().info(f'Sending goal: target={target:.3f}')
        future = self._ac.send_goal_async(goal, feedback_callback=self.feedback_cb)
        future.add_done_callback(self.goal_response_cb)

    # --- callbacks ---
    def goal_response_cb(self, future):
        self._goal_handle = future.result()
        if not self._goal_handle.accepted:
            self.get_logger().error('Goal rejected')
            rclpy.shutdown()
            return
        self.get_logger().info('Goal accepted; waiting for result…')
        self._goal_handle.get_result_async().add_done_callback(self.result_cb)

    def feedback_cb(self, feedback_msg):
        fb = feedback_msg.feedback
        self.get_logger().info(f'Feedback → current: {fb.current:.3f}, error: {fb.error:.3f}')

    def result_cb(self, future):
        result = future.result().result
        self.get_logger().info(
            f'Result → success={result.success}, total_time={result.total_time:.3f}s, message="{result.message}"'
        )
        rclpy.shutdown()

def main():
    rclpy.init()
    node = SlewClient()
    node.send()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
