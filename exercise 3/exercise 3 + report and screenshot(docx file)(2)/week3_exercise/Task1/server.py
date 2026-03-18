#!/usr/bin/env python3
import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse, CancelResponse
from std_msgs.msg import Float64
from week3_exercise.action import SlewToSetpoint

class SlewServer(Node):
    def __init__(self):
        super().__init__('slew_server')
        # Declare parameters
        for p, v in [('rate_hz', 10.0), ('max_velocity', 0.5),
                     ('tolerance', 0.02), ('initial_position', 0.0)]:
            self.declare_parameter(p, v)

        self.position = float(self.get_parameter('initial_position').value)
        self.pub = self.create_publisher(Float64, '/position', 10)

        # Create Action Server
        self._as = ActionServer(
            self,
            SlewToSetpoint,
            '/slew_to_setpoint',
            execute_callback=self.execute_cb,
            goal_callback=self.goal_cb,
            cancel_callback=self.cancel_cb
        )

        self.get_logger().info('✅ SlewToSetpoint Action Server ready.')

    def goal_cb(self, goal_request: SlewToSetpoint.Goal):
        self.get_logger().info(f'🎯 Goal target = {goal_request.target:.3f}')
        return GoalResponse.ACCEPT

    def cancel_cb(self, goal_handle):
        self.get_logger().info('⚠️ Cancel requested.')
        return CancelResponse.ACCEPT

    def execute_cb(self, goal_handle):
        target = float(goal_handle.request.target)
        rate = float(self.get_parameter('rate_hz').value)
        vmax = float(self.get_parameter('max_velocity').value)
        tol = float(self.get_parameter('tolerance').value)
        dt = 1.0 / max(rate, 1e-6)
        start_t = time.monotonic()

        self.get_logger().info(
            f'Executing → target={target:.3f} (rate={rate}Hz, vmax={vmax}, tol={tol})'
        )

        while rclpy.ok():
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                msg = f'Goal canceled at pos={self.position:.3f}'
                self.get_logger().warn(msg)
                return SlewToSetpoint.Result(
                    success=False,
                    total_time=time.monotonic() - start_t,
                    message=msg
                )

            error = target - self.position
            if abs(error) <= tol:
                self._pub(self.position)
                goal_handle.succeed()
                elapsed = time.monotonic() - start_t
                msg = f'Reached target (|err|={abs(error):.4f})'
                self.get_logger().info(msg)
                return SlewToSetpoint.Result(
                    success=True,
                    total_time=elapsed,
                    message=msg
                )

            step = max(-vmax * dt, min(vmax * dt, error))
            self.position += step

            self._pub(self.position)
            fb = SlewToSetpoint.Feedback()
            fb.current = float(self.position)
            fb.error = float(target - self.position)
            goal_handle.publish_feedback(fb)
            time.sleep(dt)

    def _pub(self, x):
        msg = Float64()
        msg.data = float(x)
        self.pub.publish(msg)

def main():
    rclpy.init()
    node = SlewServer()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
