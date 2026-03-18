#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from week3_exercise.action import SlewToSetpoint
import tkinter as tk
from tkinter import ttk

class GUIClient(Node):
    def __init__(self, root):
        super().__init__('gui_action_client')
        self.declare_parameter('goal_target', 2.5)
        default_goal = float(self.get_parameter('goal_target').value)

        self._ac = ActionClient(self, SlewToSetpoint, '/slew_to_setpoint')
        self.root = root
        self.root.title("Virtual Actuator Control")

        # GUI layout
        ttk.Label(root, text="Target Position:").grid(column=0, row=0, padx=5, pady=5)
        self.entry = ttk.Entry(root, width=10)
        self.entry.insert(0, str(default_goal))
        self.entry.grid(column=1, row=0, padx=5, pady=5)
        ttk.Button(root, text="Send Goal", command=self.send_goal).grid(column=2, row=0, padx=5, pady=5)

        self.feedback_label = ttk.Label(root, text="Feedback: ")
        self.feedback_label.grid(column=0, row=1, columnspan=3, pady=5)
        self.result_label = ttk.Label(root, text="Result: ")
        self.result_label.grid(column=0, row=2, columnspan=3, pady=5)

        # periodic GUI update
        self.root.after(100, self.spin_once)

    def spin_once(self):
        rclpy.spin_once(self, timeout_sec=0.1)
        self.root.after(100, self.spin_once)

    def send_goal(self):
        try:
            target = float(self.entry.get())
        except ValueError:
            self.result_label.config(text="Enter a valid number!")
            return
        if not self._ac.wait_for_server(timeout_sec=3.0):
            self.result_label.config(text="Server not available")
            return

        goal_msg = SlewToSetpoint.Goal()
        goal_msg.target = target
        self.result_label.config(text=f"Goal sent: {target}")
        future = self._ac.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_cb
        )
        future.add_done_callback(self.goal_response_cb)

    def goal_response_cb(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.result_label.config(text="Goal Rejected")
            return
        self.result_label.config(text="Goal Accepted… executing")
        get_result_future = goal_handle.get_result_async()
        get_result_future.add_done_callback(self.result_cb)

    def feedback_cb(self, feedback_msg):
    fb = feedback_msg.feedback
    self.feedback_label.config(
        text=f"Feedback → current: {fb.current:.2f}, error: {fb.error:.2f}"
    )
    print(f"[GUI] Feedback → current={fb.current:.3f}, error={fb.error:.3f}")

    def result_cb(self, future):
    result = future.result().result
    msg = f"Success={result.success}, time={result.total_time:.2f}s\n{result.message}"
    self.result_label.config(text=msg)
    print(f'[GUI] Result → success={result.success}, total_time={result.total_time:.3f}s, message="{result.message}"')

def main():
    rclpy.init()
    root = tk.Tk()
    node = GUIClient(root)
    try:
        root.mainloop()
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
