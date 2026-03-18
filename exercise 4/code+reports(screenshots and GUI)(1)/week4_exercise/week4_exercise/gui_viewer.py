#!/usr/bin/env python3
import threading
import queue
import math

import rclpy
from rclpy.node import Node
from rclpy.time import Time
from rclpy.duration import Duration

from geometry_msgs.msg import PoseStamped
from tf2_ros import Buffer, TransformListener
import tf2_py as tf2

import tkinter as tk


class TfPoseListener(Node):
    """Subscribes to /target_pose and transforms into target_frame for the GUI."""
    def __init__(self, q: queue.Queue):
        super().__init__('tf_pose_listener_gui')

        # Params
        self.declare_parameter('target_frame', 'sensor_frame')
        self.declare_parameter('source_topic', '/target_pose')
        self.target_frame = self.get_parameter('target_frame').get_parameter_value().string_value
        topic = self.get_parameter('source_topic').get_parameter_value().string_value

        # TF
        self.buffer = Buffer(cache_time=Duration(seconds=10.0))
        self.listener = TransformListener(self.buffer, self)

        # GUI queue
        self.q = q

        # Sub
        self.sub = self.create_subscription(PoseStamped, topic, self.cb, 10)
        self.get_logger().info(f"GUI: Listening to {topic}, transforming -> '{self.target_frame}'")

    @staticmethod
    def _manual_transform_pose(pose_stamped: PoseStamped, transform):
        """Minimal position-only transform: new_pos = R*pos + t; keep orientation same (demo)."""
        # Translation
        t = transform.transform.translation
        # Rotation quaternion
        q = transform.transform.rotation
        # Input position
        px, py, pz = pose_stamped.pose.position.x, pose_stamped.pose.position.y, pose_stamped.pose.position.z

        # Convert quaternion -> rotation matrix (only what we need; keep simple)
        # R from unit quaternion (x,y,z,w)
        qx, qy, qz, qw = q.x, q.y, q.z, q.w
        # Normalize (defensive)
        n = math.sqrt(qx*qx + qy*qy + qz*qz + qw*qw) or 1.0
        qx, qy, qz, qw = qx/n, qy/n, qz/n, qw/n

        # Rotation matrix elements
        r11 = 1 - 2*(qy*qy + qz*qz)
        r12 = 2*(qx*qy - qz*qw)
        r13 = 2*(qx*qz + qy*qw)
        r21 = 2*(qx*qy + qz*qw)
        r22 = 1 - 2*(qx*qx + qz*qz)
        r23 = 2*(qy*qz - qx*qw)
        r31 = 2*(qx*qz - qy*qw)
        r32 = 2*(qy*qz + qx*qw)
        r33 = 1 - 2*(qx*qx + qy*qy)

        # Apply R*pos + t
        x = r11*px + r12*py + r13*pz + t.x
        y = r21*px + r22*py + r23*pz + t.y
        z = r31*px + r32*py + r33*pz + t.z
        return (x, y, z)

    def cb(self, msg: PoseStamped):
        pose_time = Time.from_msg(msg.header.stamp)
        timeout = Duration(seconds=1.0)

        try:
            if self.buffer.can_transform(self.target_frame, msg.header.frame_id, msg.header.stamp, timeout):
                tf_stamped = self.buffer.lookup_transform(
                    self.target_frame, msg.header.frame_id, msg.header.stamp, timeout
                )
            else:
                if not self.buffer.can_transform(self.target_frame, msg.header.frame_id, Time(), timeout):
                    return
                tf_stamped = self.buffer.lookup_transform(self.target_frame, msg.header.frame_id, Time(), timeout)

            # Transform (manual to avoid do_transform_pose quirk on Jazzy)
            x_t, y_t, z_t = self._manual_transform_pose(msg, tf_stamped)

            tf_stamp = Time.from_msg(tf_stamped.header.stamp)
            now = self.get_clock().now()
            d_pose_tf  = (tf_stamp - pose_time).nanoseconds / 1e6
            d_pose_now = (now - pose_time).nanoseconds / 1e6

            data = {
                "orig_frame": msg.header.frame_id or "world",
                "target_frame": self.target_frame,
                "orig": (msg.pose.position.x, msg.pose.position.y, msg.pose.position.z),
                "xform": (x_t, y_t, z_t),
                "t_pose": pose_time.nanoseconds/1e9,
                "t_tf": tf_stamp.nanoseconds/1e9,
                "d_pose_tf_ms": d_pose_tf,
                "d_pose_now_ms": d_pose_now
            }
            # Push to GUI
            try:
                self.q.put_nowait(data)
            except queue.Full:
                pass

        except (tf2.LookupException, tf2.ConnectivityException) as e:
            self.get_logger().warn(f"TF issue: {e}")
        except tf2.ExtrapolationException:
            # ignore; next msg will likely be fine
            pass
        except Exception as e:
            self.get_logger().error(f"Unexpected error: {e}")


class PoseGUI:
    def __init__(self, q: queue.Queue):
        self.q = q
        self.root = tk.Tk()
        self.root.title("Week 4 – Pose Transform Viewer")

        # Labels
        f = tk.Frame(self.root, padx=12, pady=12)
        f.pack(fill="both", expand=True)

        self.l1 = tk.Label(f, text="Original (frame ?): (x, y, z) = ")
        self.l2 = tk.Label(f, text="Transformed (-> ?): (x, y, z) = ")
        self.l3 = tk.Label(f, text="Times: t_pose= , t_tf= ")
        self.l4 = tk.Label(f, text="Δ(pose→tf) ms, Δ(pose→now) ms = ")

        for w in (self.l1, self.l2, self.l3, self.l4):
            w.config(font=("Consolas", 12))
            w.pack(anchor="w", pady=2)

        # small live trail canvas (optional)
        self.canvas = tk.Canvas(f, width=300, height=300, bg="white")
        self.canvas.pack(pady=8)
        self.trail = []  # list of transformed points for a tiny 2D top-down
        self.root.after(100, self._poll_queue)

    def _poll_queue(self):
        updated = False
        try:
            while True:
                data = self.q.get_nowait()
                updated = data
        except queue.Empty:
            pass

        if updated:
            ox, oy, oz = updated["orig"]
            tx, ty, tz = updated["xform"]
            self.l1.config(text=f"Original [{updated['orig_frame']}]: (x,y,z)=({ox:+.3f}, {oy:+.3f}, {oz:+.3f})")
            self.l2.config(text=f"Transformed [{updated['target_frame']}]: (x,y,z)=({tx:+.3f}, {ty:+.3f}, {tz:+.3f})")
            self.l3.config(text=f"Times: t_pose={updated['t_pose']:.3f}s, t_tf={updated['t_tf']:.3f}s")
            self.l4.config(text=f"Δ(pose→tf)={updated['d_pose_tf_ms']:+.1f} ms, Δ(pose→now)={updated['d_pose_now_ms']:+.1f} ms")

            # draw trail (xform x,y)
            self.trail.append((tx, ty))
            if len(self.trail) > 200:
                self.trail = self.trail[-200:]

            self.canvas.delete("all")
            # scale to canvas
            # assume radius ~ 1 m; map to 120 px
            def map_xy(x, y):
                s = 120.0
                cx, cy = 150, 150
                return (cx + s*x, cy - s*y)
            # axes
            self.canvas.create_line(0,150,300,150)
            self.canvas.create_line(150,0,150,300)
            # trail
            if len(self.trail) >= 2:
                for i in range(1, len(self.trail)):
                    x1,y1 = map_xy(*self.trail[i-1])
                    x2,y2 = map_xy(*self.trail[i])
                    self.canvas.create_line(x1,y1,x2,y2)

            # current point
            cx, cy = map_xy(tx, ty)
            self.canvas.create_oval(cx-3, cy-3, cx+3, cy+3, fill="black")

        self.root.after(100, self._poll_queue)

    def run(self):
        self.root.mainloop()


def main():
    # Thread-safe queue from ROS node -> GUI
    q = queue.Queue(maxsize=100)

    rclpy.init()
    node = TfPoseListener(q)

    # Spin ROS in background thread so Tk mainloop stays responsive
    def spin():
        try:
            rclpy.spin(node)
        finally:
            node.destroy_node()
            rclpy.shutdown()

    t = threading.Thread(target=spin, daemon=True)
    t.start()

    # Start GUI
    gui = PoseGUI(q)
    try:
        gui.run()
    finally:
        # when GUI exits, stop spinning
        pass


if __name__ == "__main__":
    main()
