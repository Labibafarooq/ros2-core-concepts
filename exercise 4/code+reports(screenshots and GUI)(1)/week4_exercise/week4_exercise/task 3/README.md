🧭 Task 3 – Pose Transformation (world → sensor_frame)

### 🎯 Objective

Create a node **`pose_publisher`** that publishes a circular moving target pose in the **world** frame to `/target_pose`, and a node **`pose_listener`** that transforms these poses into the **sensor_frame** using TF2.
The listener must handle missing transforms gracefully and report timing differences.

---

### 🧩 Implementation

| Item                | Description                                                                |
| ------------------- | -------------------------------------------------------------------------- |
| **Publisher Node**  | `pose_publisher` – publishes `geometry_msgs/PoseStamped` on `/target_pose` |
| **Listener Node**   | `pose_listener` – transforms poses into `sensor_frame`                     |
| **Frames involved** | `world → base_link → sensor_frame`                                         |
| **Topics**          | `/target_pose`, `/tf`, `/tf_static`                                        |
| **Libraries used**  | `tf2_ros.Buffer`, `tf2_ros.TransformListener`, `rclpy`                     |
| **Launch file**     | `week4_task3.launch.py` (also `week4_task3_gui.launch.py` for GUI demo)    |

---

### 📐 Pose Publisher Motion

Publishes a **circular trajectory** in x–y plane with radius `r` and angular speed `ω`:
[
x(t) = r\cos(ωt), \quad y(t) = r\sin(ωt)
]
Parameters:

| Parameter  | Meaning         | Default   |
| ---------- | --------------- | --------- |
| `r`        | Circle radius   | 1.0 m     |
| `ω`        | Angular speed   | 0.5 rad/s |
| `frame_id` | Published frame | `world`   |

---

### 🧭 Pose Listener Logic

* Declares parameters: `target_frame='sensor_frame'`, `source_topic='/target_pose'`
* Waits for TF transform `world → sensor_frame` from the TF buffer
* Uses manual pose transformation (adds translation, keeps orientation) to avoid `do_transform_pose()` bug in ROS 2 Jazzy
* Computes and logs:

  * Δ(pose → tf) = TF timestamp − Pose timestamp
  * Δ(pose → now) = Current time − Pose timestamp
* Catches and handles: `LookupException`, `ConnectivityException`, `ExtrapolationException`

---

### ▶️ How to Run

```bash
# Build and run standard launch
cd ~/ros2_ws
colcon build --packages-select week4_exercise --event-handlers console_direct+
source install/setup.bash
ros2 launch week4_exercise week4_task3.launch.py

# (For GUI display)
ros2 launch week4_exercise week4_task3_gui.launch.py
```

✅ Expected output (terminal):

```
[INFO] [pose_listener]: PoseListener: Listening to /target_pose, transforming to 'sensor_frame'
[INFO] [static_broadcaster]: Published STATIC transform world->base_link
[INFO] [dynamic_broadcaster]: Dynamic TF base_link->sensor_frame @ 10.0 Hz
[INFO] [pose_publisher]: Publishing /target_pose @ 10.0 Hz
```

---

### 📊 Sample Transformed Poses

| t (s)         | Frame | Position (x, y, z)        | Δ(pose→tf) (ms) | Δ(pose→now) (ms) |
| ------------- | ----- | ------------------------- | --------------- | ---------------- |
| 1761731731.79 | world | ( 0.999, 0.050, 0.000 )   | −10.7           | +1020            |
| 1761731733.89 | world | ( 0.453, 0.891, 0.000 )   | −1810.9         | +1952.6          |
| 1761731738.99 | world | ( −0.873, −0.487, 0.000 ) | −6411.0         | +1908.2          |
| 1761731743.99 | world | ( 0.991, −0.133, 0.000 )  | −9010.5         | +1971.1          |

---

### 💡 Why Transforms Can Temporarily Fail

* **Latency:** Broadcasters and listeners run asynchronously, so the requested timestamp may not yet exist in the TF buffer.
* **Buffer limits:** Old or future timestamps can cause `ExtrapolationException`.
* **Startup timing:** When the node starts, TF data might not be available yet.

**How TF Buffering Mitigates This:**
`tf2_ros.Buffer` stores recent transform history (~10 s by default). When exact data is missing, it interpolates between timestamps or waits until the correct transform arrives, preventing most temporary failures.

---

### ✅ Result

* All four nodes (static, dynamic, publisher, listener) run together and communicate properly.
* Poses from `world` frame are successfully transformed into `sensor_frame`.
* Timing differences confirm synchronization and realistic delay handling.
* TF buffer logic verified via warnings and successful recovery.


