# Week 3 – Task 1  
## Launch Action Server with YAML (8 points)

### 🎯 Objective
Implement and run a **ROS 2 Action Server** that moves a virtual 1-D actuator toward a numeric target using parameters from a YAML file.

---

### 📁 Files in Task 1
| File | Purpose |
|------|---------|
| **SlewToSetpoint.action** | Custom Action definition (Goal, Result, Feedback). |
| **server.py** | Action Server node – updates actuator position, publishes `/position`, and sends feedback (`current`, `error`). |
| **actuator.yaml** | YAML parameters: `rate_hz`, `max_velocity`, `tolerance`, `initial_position`. |
| **bringup.launch.py** | Launch file that loads the YAML and starts the Action Server. |
| **CMakeLists.txt / package.xml** | Build configuration and interface generation. |

---

### ⚙️ Parameters (from `params/actuator.yaml`)
```yaml
week3_exercise:
  ros__parameters:
    rate_hz: 10.0
    max_velocity: 0.5
    tolerance: 0.02
    initial_position: 0.0
```

**Meaning**
- `rate_hz`: actuator update frequency (Hz)  
- `max_velocity`: max position change per second  
- `tolerance`: stop threshold for |target - current|  
- `initial_position`: starting position

---

### 🧩 Build & Run
1) Build:
```bash
cd ~/ros2_ws
colcon build --packages-select week3_exercise
source install/setup.bash
```

2) Launch server (loads YAML automatically):
```bash
ros2 launch week3_exercise bringup.launch.py
```
You should see: `✅ SlewToSetpoint Action Server ready.`

3) (Optional) Observe position:
```bash
source ~/ros2_ws/install/setup.bash
ros2 topic echo /position
```

---

### 📄 Action Interface Structure
```
# Goal
float64 target
---
# Result
bool success
float64 total_time
string message
---
# Feedback
float64 current
float64 error
```

---

### ✅ Verification Checklist
- Custom action defined  
- Server declares parameters  
- Server updates 1-D position toward goal  
- `/position` topic publishes current position  
- Feedback publishes `current` and `error`  
- Launch file loads YAML parameters

**Outcome:** Task 1 completed (8/8).
