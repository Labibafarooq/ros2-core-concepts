# 🧭 Task 1 – Static Transform (world → base_link)

### 🎯 Objective

Create a ROS 2 node named **`static_broadcaster`** that publishes a **latched static transform** from **`world`** to **`base_link`**.
The position and orientation values are read from parameters.

---

### ⚙️ Implementation

| Item                    | Description                                                           |
| ----------------------- | --------------------------------------------------------------------- |
| **Node name**           | `static_broadcaster`                                                  |
| **Parent frame**        | `world`                                                               |
| **Child frame**         | `base_link`                                                           |
| **Topic published**     | `/tf_static`                                                          |
| **Transform type**      | Static (latched)                                                      |
| **Parameters**          | `x, y, z, roll, pitch, yaw` (defaults = 0.0, 0.0, 0.2, 0.0, 0.0, 0.0) |
| **Library used**        | `tf2_ros.StaticTransformBroadcaster`                                  |
| **Broadcast frequency** | One-time (latched, not continuous)                                    |

---

### 🧩 How to Run & Verify

```bash
# 1. Launch node
ros2 run week4_exercise static_broadcaster

# 2. Check the static TF topic
ros2 topic echo /tf_static

# 3. (Optional) Visualize tree
ros2 run tf2_tools view_frames
```

**Expected output**

```
[INFO] [static_broadcaster]: Published STATIC transform world->base_link pos=(0.000,0.000,0.200)
```

and `/tf_static` should show:

```
frame_id: world
child_frame_id: base_link
translation: {x: 0.0, y: 0.0, z: 0.2}
rotation: {x: 0.0, y: 0.0, z: 0.0, w: 1.0}
```

---

### 🧠 Explanation – `/tf_static` vs `/tf`

| Feature             | `/tf_static`                                                               | `/tf`                                              |
| ------------------- | -------------------------------------------------------------------------- | -------------------------------------------------- |
| **Type**            | Static (does not change with time)                                         | Dynamic (continuously updated)                     |
| **QoS**             | Latched / `transient_local` – new subscribers immediately get last message | Volatile – new subscribers only get future updates |
| **Purpose**         | Fixed mount positions (e.g., sensor placement)                             | Moving joints or mobile robot poses                |
| **Publishing rate** | One-time (latent in buffer)                                                | Continuous (at defined rate)                       |

---

### ✅ Result

* Static transform **world → base_link** published successfully.
* Verified on `/tf_static`.
* Correct parameters, naming, and output confirmed via `ros2 topic echo`.


