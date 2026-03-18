import queue
import threading
from collections import deque

import tkinter as tk
from tkinter import ttk

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

THRESHOLD = 30.0
MIN_T = 15.0
MAX_T = 45.0
WINDOW = 20  # last 20 for percentage


class TempSubCounter(Node):
    def __init__(self, q: queue.Queue):
        super().__init__('temperature_dashboard_counter_sub')
        self._q = q
        self.create_subscription(Float64, '/temperature', self._cb, 10)
        self.get_logger().info('Dashboard(counter) subscribed to /temperature')

    def _cb(self, msg: Float64):
        self._q.put(float(msg.data))


class DashboardCounter(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Temperature — Counter Dashboard')
        self.configure(bg='#111318')

        # Data
        self.values = deque(maxlen=WINDOW)
        self.total_seen = 0
        self.total_viol = 0

        # UI
        pad = 14
        title = tk.Label(self, text='Temperature Monitor (Counter)', fg='white', bg='#111318',
                         font=('Arial', 20, 'bold'))
        title.pack(pady=(pad, 6))

        self.temp_label = tk.Label(self, text='— °C', fg='#d1e8ff', bg='#111318',
                                   font=('Arial', 44, 'bold'))
        self.temp_label.pack(pady=(0, 6))

        self.badge = tk.Label(self, text='Waiting…', fg='white', bg='#444955',
                              font=('Arial', 12, 'bold'), padx=10, pady=4)
        self.badge.pack(pady=(0, pad))

        frame = tk.Frame(self, bg='#111318')
        frame.pack(pady=(0, pad), padx=pad, fill='x')
        self.gauge = ttk.Progressbar(frame, orient='horizontal', mode='determinate', length=420)
        self.gauge.pack(fill='x')

        style = ttk.Style(self)
        style.theme_use('default')
        style.configure('TProgressbar', troughcolor='#23262d', background='#4aa3ff')

        ticks = tk.Label(self, text=f'{MIN_T:.0f}°C             {THRESHOLD:.0f}°C             {MAX_T:.0f}°C',
                         fg='#aab1bd', bg='#111318', font=('Arial', 10))
        ticks.pack()

        self.stats = tk.Label(self, text='Seen: 0   Total violations: 0   Last 20: 0/0 (0.0%)',
                              fg='#cfd6e2', bg='#111318', font=('Arial', 11))
        self.stats.pack(pady=(pad, 6))

        self.listbox = tk.Listbox(self, height=8, fg='#e7eefc', bg='#1a1d24',
                                  font=('Arial', 11), activestyle='none')
        self.listbox.pack(padx=pad, pady=(0, pad), fill='both')

        # ROS thread & queue
        self.q = queue.Queue()
        self.ros_thread = threading.Thread(target=self._ros_spin, daemon=True)
        self.ros_thread.start()
        self.after(100, self._poll_queue)

    def _ros_spin(self):
        rclpy.init()
        node = TempSubCounter(self.q)
        try:
            rclpy.spin(node)
        finally:
            node.destroy_node()
            rclpy.shutdown()

    def _poll_queue(self):
        try:
            while True:
                v = self.q.get_nowait()
                self._update(v)
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    def _update(self, value: float):
        # big number & gauge
        over = value > THRESHOLD
        self.temp_label.config(text=f'{value:.2f} °C', fg=('#5fe08a' if not over else '#ff7b7b'))
        pct = max(0.0, min(1.0, (value - MIN_T) / (MAX_T - MIN_T))) * 100.0
        self.gauge['value'] = pct

        # badge
        if over:
            self.badge.config(text='WARNING', bg='#8a1f2d')
        else:
            self.badge.config(text='OK', bg='#1f6f43')

        # counters
        self.total_seen += 1
        if over:
            self.total_viol += 1

        self.values.append(value)
        v_last20 = sum(1 for v in self.values if v > THRESHOLD)
        pct_last20 = (100.0 * v_last20 / len(self.values)) if self.values else 0.0

        self.stats.config(
            text=f'Seen: {self.total_seen}   Total violations: {self.total_viol}   '
                 f'Last {len(self.values)}: {v_last20}/{len(self.values)} ({pct_last20:.1f}%)'
        )

        # recent list
        self.listbox.delete(0, tk.END)
        for v in reversed(self.values):
            prefix = '⚠️ ' if v > THRESHOLD else '✓ '
            self.listbox.insert(tk.END, f'{prefix}{v:.2f} °C')


def main():
    app = DashboardCounter()
    app.mainloop()


if __name__ == '__main__':
    main()
