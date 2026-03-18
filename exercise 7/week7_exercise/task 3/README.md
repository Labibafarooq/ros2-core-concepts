# week7_exercise
 Overview

This package implements a small perception → safety pipeline consisting of:

* A simulated LiDAR sensor (`lidar_simulator`)
* A safety monitoring node (`obstacle_monitor`)
* A map server that uses **TRANSIENT_LOCAL** durability (`map_server_sim`)

The goal is to explore **Quality of Service (QoS)** trade-offs, record & replay bag files, and test latency behaviour.


# Task 1 – Nodes Implementation

# 1. `lidar_simulator.py`

Publishes a **sensor_msgs/LaserScan** on `/scan` at a configurable frequency.

Features:

* Field-of-view: [-1.57, 1.57] radians
* Default **30 Hz** publishing
* Gaussian noise added to ranges
* Two QoS modes:

  * **sensor_data preset** (BestEffort, volatile, depth=10)
  * **custom QoS**: reliability, history, depth, deadline, liveliness
* Correct **header.stamp** timestamps (set to publish time)

# 2. `obstacle_monitor.py`

Subscribes to `/scan` and performs:

* Compute **minimum range** from the scan
* Determine safety violation (min_range < threshold)
* Publish **std_msgs/Bool** on `/safety/violation`
* Log latency:
  `latency = now() – msg.header.stamp`

Default QoS: `qos_profile_sensor_data`.

# 3. `map_server_sim.py`

Publishes a **nav_msgs/OccupancyGrid** on `/map` using:

* **RELIABLE**
* **TRANSIENT_LOCAL**

This allows **late subscribers** (e.g., RViz) to still receive the map.

Testing (example):

```bash
ros2 run week7_exercise map_server_sim
ros2 topic echo /map
```

Even if `/map` is echoed **after** publishing, the message appears due to QoS durability.

---

# Task 2 – QoS Exploration

Three experiments were conducted by running:

#Terminal 1 — Lidar Simulator

#Terminal 2 — Obstacle Monitor

Below are the exact commands and observations.

---

# Experiment 1 – Baseline Sensor QoS (Best Effort)
Command

```bash
ros2 run week7_exercise lidar_simulator \
  --ros-args -p mode:=sensor_data
```

#Monitor

```bash
ros2 run week7_exercise obstacle_monitor
```

#Observations

* `obstacle_monitor` used `qos_profile_sensor_data`.
* `min_range` stayed between **0.88–0.97 m**.
* No safety violations triggered.
* Latency stable around **1.7–2.3 ms**.
* Best-Effort behaved smoothly, no visible message drops.

#Conclusion

This QoS is ideal for fast sensors:
✔️ low latency
✔️ high rate
⚠️ message loss possible (but none noticed in this simple scenario)


# Experiment 2 – RELIABLE + KEEP_LAST + depth=1**
Command

```bash
ros2 run week7_exercise lidar_simulator \
  --ros-args \
    -p mode:=custom \
    -p reliability:=reliable \
    -p history:=keep_last \
    -p depth:=1
```

#Observations

* Only the latest message is stored.
* `min_range` remained stable (~0.88–0.96 m).
* Latency: **~1.8–2.2 ms**, similar to experiment 1.
* No safety violations.

#Conclusion

This QoS keeps memory small and ensures fresh data.
If the subscriber were slower, this mode would drop older messages.
Here, both nodes were fast, so behaviour looked identical to Experiment 1.


# Experiment 3 – RELIABLE + KEEP_ALL at 100 Hz

#Command

```bash
ros2 run week7_exercise lidar_simulator \
  --ros-args \
    -p mode:=custom \
    -p reliability:=reliable \
    -p history:=keep_all \
    -p depth:=10 \
    -p publish_hz:=100.0
```

#Observations

* Publish rate increased to **100 Hz**.
* `min_range` continued in the normal range (~0.85–0.99 m).
* Latency stayed low: **1.3–1.8 ms**.
* No safety violations.
* Even at 100 Hz, subscriber kept up without falling behind.

#Conclusion

`KEEP_ALL` theoretically risks building a large queue → increased memory & latency.
In this simple configuration, CPU easily handled 100 Hz, so no degradation occurred.

---

## ⚖️ QoS Trade-off Summary

| QoS Setting                   | Benefits                          | Drawbacks                    | Best Use         |
| ----------------------------- | --------------------------------- | ---------------------------- | ---------------- |
| **Best Effort (sensor_data)** | Lowest latency, ideal for sensors | Message loss possible        | Lidars, cameras  |
| **RELIABLE + KEEP_LAST(1)**   | Always latest data, reliable      | May drop intermediate frames | Control loops    |
| **RELIABLE + KEEP_ALL**       | No message loss                   | Potential backlog & latency  | Logging, mapping |

---
