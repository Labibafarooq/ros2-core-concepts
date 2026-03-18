# Task 3 — Bag Workflow (Record & Play)

# Folder Setup

Before recording, a bag directory was created:

```bash
cd ~/ros2_ws
mkdir -p bags
source install/setup.bash
```




# Experiment 1 — sensor_data preset (run_1)

#Terminal A — lidar_simulator

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run week7_exercise lidar_simulator \
  --ros-args -p mode:=sensor_data
```

#Terminal B — obstacle_monitor

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run week7_exercise obstacle_monitor
```

#Terminal C — Record bag run_1

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 bag record -o bags/run_1 /scan /safety/violation
```

Record for ~10–20 seconds, then stop Terminal C with Ctrl+C, and stop A/B after recording.

#Bag Verification

```bash
ros2 bag info bags/run_1
```

# screenshot:
![Experiment 1A](images/experiment1a.png)
![Experiment 1B](images/experiment1b.png)





# Experiment 2 — Reliable, Keep Last, Depth=1 (run_2)

#Terminal A — lidar_simulator

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run week7_exercise lidar_simulator \
  --ros-args \
    -p mode:=custom \
    -p reliability:=reliable \
    -p history:=keep_last \
    -p depth:=1
```

#Terminal B — obstacle_monitor

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run week7_exercise obstacle_monitor
```

#Terminal C — Record bag run_2

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 bag record -o bags/run_2 /scan /safety/violation
```

Stop Terminal C after recording.

#Bag Verification

```bash
ros2 bag info bags/run_2
```

# screenshot:
![Experiment 2](images/experiment2.png)






#Experiment 3 — Reliable, Keep All, Depth=10, 100 Hz (run_3)

#Terminal A — lidar_simulator

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run week7_exercise lidar_simulator \
  --ros-args \
    -p mode:=custom \
    -p reliability:=reliable \
    -p history:=keep_all \
    -p depth:=10 \
    -p publish_hz:=100.0
```

#Terminal B — obstacle_monitor

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run week7_exercise obstacle_monitor
```

#Terminal C — Record bag run_3

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 bag record -o bags/run_3 /scan /safety/violation
```

Stop Terminal C when enough data is collected.

# Bag Verification

```bash
ros2 bag info bags/run_3
```
# screenshot:
![Experiment 3A](images/experiment3a.png)






# Playback Test (example with run_3)

To verify that the recorded bags replay correctly and that `obstacle_monitor` processes historical scans:

#Terminal A — obstacle_monitor

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run week7_exercise obstacle_monitor
```

#Terminal B — play the bag

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 bag play bags/run_3
```

During playback, the monitor logs lines like:

```
[obstacle_monitor]: min_range=0.93 m, violation=False, latency=0.0019 s
```

# screenshot:
![Experiment 3B](images/experiment3b.png)





# Task 3 Summary

* All 3 experiments were recorded separately into `run_1`, `run_2`, and `run_3` directories.
* `ros2 bag info` confirmed that `/scan` and `/safety/violation` messages were stored correctly.
* Playback of each bag successfully triggered obstacle monitoring, proving correct end-to-end behavior.

