# Week 5 – Exercise: TF2 Frames and Pose Broadcasting

## 🎯 Objective
Implement two ROS 2 nodes:
- **payload_broadcaster.py** → broadcasts transforms `world → base_link` (static) and `base_link → payload` (dynamic)
- **payload_listener.py** → listens to the TF transform and publishes the payload pose (`geometry_msgs/PoseStamped`) on topic `/tb3/payload_pose`.

If the transform lookup fails for more than 2 seconds, a diagnostic message is published on `/tb3/diagnostics`.

---

## 🧱 Package Information
**Package name:** `week5_exercise`  
**ROS 2 distro:** Jazzy Jalisco  
**Dependencies:**  
`rclpy`, `geometry_msgs`, `std_msgs`, `tf2_ros`, `tf2_geometry_msgs`, `diagnostic_msgs`

---

## 🧩 Package Structure
```

week5_exercise/
├── launch/
│   └── task1_bringup.launch.py
├── resource/
│   └── week5_exercise
├── week5_exercise/
│   ├── **init**.py
│   ├── payload_broadcaster.py
│   └── payload_listener.py
├── package.xml
├── setup.py
├── setup.cfg
└── README.md

````

---

## 🚀 How to Build

From your workspace root:
```bash
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select week5_exercise
source install/setup.bash
````

---

## ▶️ How to Run

### **Terminal 1 – Launch Both Nodes**

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 launch week5_exercise task1_bringup.launch.py
```

You should see:

```
[payload_broadcaster]: Broadcasting TF: world→base_link (static), base_link→payload (dynamic)
[payload_listener]: Listening TF base_link <- payload
```

---

### **Terminal 2 – Verify TF and Pose**

#### ✅ Check the TF Transform

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash
ros2 run tf2_ros tf2_echo base_link payload
```

You should see a steady transform around `(x=0.25, y=0.0, z=0.10)`.

#### ✅ Check the Pose Topic

```bash
ros2 topic echo /tb3/payload_pose --once
```

Expected output:

```
pose:
  position:
    x: 0.25
    y: 0.0
    z: 0.1
  orientation:
    x: 0.0
    y: 0.0
    z: 0.0
    w: 1.0
```

#### ✅ Check Publish Rate

```bash
ros2 topic hz /tb3/payload_pose
```

Expected: ~20 Hz (configurable via `rate_hz` parameter).

---

## 🧠 Diagnostics Test

In a new terminal:

```bash
ros2 topic echo /tb3/diagnostics
```

Then, **stop the broadcaster** to simulate TF loss:

```bash
pkill -f payload_broadcaster
```

You should see warning messages published after ~2 seconds.

To restart:

```bash
ros2 launch week5_exercise task1_bringup.launch.py
```

---

## 🧭 Visualization in RViz2

```bash
rviz2
```

1. Set **Fixed Frame** → `base_link`
2. Add Displays:

   * **TF** → shows coordinate frames
   * **Pose** → topic `/tb3/payload_pose`, style = *Arrow*
3. Optional: Add Grid and save the config.

---

## ⚙️ Parameter Example

You can adjust offsets and update rate:

```bash
ros2 launch week5_exercise task1_bringup.launch.py payload_x:=0.35 payload_z:=0.20 rate_hz:=10.0
```

---

## Verification Summary

| Test        | Command                                         | Expected Result                |
| ----------- | ----------------------------------------------- | ------------------------------ |
| Build       | `colcon build --packages-select week5_exercise` | Build success                  |
| TF Echo     | `ros2 run tf2_ros tf2_echo base_link payload`   | Stable transform               |
| Pose Echo   | `ros2 topic echo /tb3/payload_pose --once`      | Pose printed                   |
| Pose Rate   | `ros2 topic hz /tb3/payload_pose`               | ~20 Hz                         |
| Diagnostics | `ros2 topic echo /tb3/diagnostics`              | Error if TF missing            |
| RViz        | `rviz2`                                         | Shows TF frames and pose arrow |

---



### 🧾 README – Week 5 Exercise (Task 2: Publishers & Subscribers)

**Package:** `week5_exercise`
**Goal:** Simulate telemetry, battery, and visualization nodes working together in one launch.

---

### 🧩 Nodes

* `battery_sim.py` → publishes `/battery_state`
* `telemetry_pub.py` → subscribes `/odom`, `/battery_state`, publishes `/tb3/status`
* `beacon_markers.py` → publishes `/tb3/markers`
* `payload_broadcaster.py` / `payload_listener.py` → manage TF between `world → base_link → payload`
* `odom_spoofer.py` → simulates `/odom` motion
* `goal_spoofer.py` → publishes goal once on `/tb3/goal`

---

### ⚙️ Build

```bash
cd ~/ros2_ws
source /opt/ros/jazzy/setup.bash
rm -rf build install log
colcon build --packages-select week5_exercise
source install/setup.bash
```

---

### 🚀 Run (single command)

```bash
ros2 launch week5_exercise task2_bringup.launch.py
```

✅ Starts all 7 nodes automatically (no manual topic publishing needed).

---

### 🔍 Verify (in new terminal)

```bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_ws/install/setup.bash

ros2 topic list | grep tb3
ros2 topic echo /tb3/status --once
ros2 run tf2_ros tf2_echo base_link payload
```

**Expected:**

* `/tb3/status` → `Speed: 0.200 m/s | Battery: XX% @ 11.XX V`
* TF shows translation `[0.25, 0.0, 0.1]`
* RViz shows payload + goal markers under fixed frame `world`.

---

### ✅ Result

All nodes launch and communicate automatically.
No manual setup required — professor only needs to run one command.

---


