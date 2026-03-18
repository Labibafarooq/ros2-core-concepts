⚙️ Task 2 – Dynamic Transform (base_link → sensor_frame)

### 🎯 Objective

Implement a node named **`dynamic_broadcaster`** that publishes a **time-varying transform** from **`base_link`** to **`sensor_frame`** using `tf2_ros.TransformBroadcaster`.
The transform simulates a moving sensor whose **z-position** and **yaw orientation** oscillate over time.

---

### 🧩 Implementation

| Item                | Description                    |
| ------------------- | ------------------------------ |
| **Node name**       | `dynamic_broadcaster`          |
| **Parent frame**    | `base_link`                    |
| **Child frame**     | `sensor_frame`                 |
| **Topic published** | `/tf`                          |
| **Transform type**  | Dynamic (non-latched)          |
| **Library used**    | `tf2_ros.TransformBroadcaster` |
| **Publishing rate** | 10 Hz (`rclpy.Timer`)          |

**Equations used:**
[
z(t)=z_0+A\sin(2\pi f t)
\quad\text{and}\quad
yaw(t)=R\sin(2\pi r t)
]

| Parameter | Meaning                           | Default |
| --------- | --------------------------------- | ------- |
| `z0`      | Base Z offset                     | 0.2 m   |
| `A`       | Amplitude of vertical oscillation | 0.1 m   |
| `f`       | Frequency of Z oscillation        | 0.5 Hz  |
| `R`       | Maximum yaw rotation              | 0.5 rad |
| `r`       | Frequency of yaw oscillation      | 0.25 Hz |

---

### ▶️ How to Run & Verify

```bash
# 1. Run the node
ros2 run week4_exercise dynamic_broadcaster

# 2. Observe the stream of transforms
ros2 topic echo /tf
```

✅ Example console output:

```
[INFO] [dynamic_broadcaster]:
Dynamic TF base_link->sensor_frame @ 10.0 Hz |
z(t)=0.2+0.1*sin(2π*0.5*t), yaw(t)=0.5*sin(2π*0.25*t)
```

✅ Sample topic output:

```
frame_id: base_link
child_frame_id: sensor_frame
transform:
  translation:
    z: 0.26
  rotation:
    z: 0.08
    w: 0.99
```

---

### 💡 Discussion – Broadcast Rate & Availability

* `/tf` contains **dynamic transforms** that change over time.
* Unlike `/tf_static`, messages here are **not latched** — subscribers only receive **future updates**.
* The **broadcast rate** determines how frequently transforms are refreshed:

  * **Too slow** → robot motion appears jerky or delayed.
  * **Too fast** → higher CPU load without noticeable benefit.
* **10 Hz** provides smooth, efficient motion for visualization tools like `rviz` and TF listeners.

---

### ✅ Result

* Continuous transform successfully published on `/tf`.
* Correct sinusoidal motion in **z(t)** and **yaw(t)** confirmed.
* TF hierarchy `base_link → sensor_frame` maintained.
* Verified smooth interpolation and listener synchronization.


