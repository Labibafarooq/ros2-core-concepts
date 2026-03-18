# Task 3 – Implement and Run the Client Node (6 pts)

## 🎯 Objective
Implement a **ROS 2 Python Action Client** that connects to the `/slew_to_setpoint` Action Server, sends a goal based on a configurable parameter, displays continuous feedback, and prints the final result once the target is reached.

---

## 🧩 Implementation Details
**Client Node:** `scripts/client.py`

- Declares parameter **`goal_target`** (default = 2.5)
- Connects to the Action Server **`/slew_to_setpoint`**
- Sends a goal request using the parameter value
- Prints feedback messages of the form:  
  `Feedback → current: <value>, error: <value>`
- Logs the final result:  
  `Result → success=True, total_time=<seconds>, message="Reached target (|err|=0.0000)"`

Example parameter declaration in code:
```python
self.declare_parameter('goal_target', 2.5)
```

---

## ⚙️ How to Run

### 1️⃣ Start the Action Server
```bash
ros2 launch week3_exercise bringup.launch.py
```
Wait until you see:  
`✅ SlewToSetpoint Action Server ready.`

### 2️⃣ Run the Action Client (default goal = 2.5)
```bash
ros2 run week3_exercise client.py
```

### 3️⃣ Override the goal parameter (example 3.0)
```bash
ros2 run week3_exercise client.py --ros-args -p goal_target:=3.0
```

---

## 🧩 Results Observed
### ➤ Default run (goal = 2.5)
```
Feedback → current: 2.050, error: 0.450
...
Result → success=True, total_time=1.007s, message="Reached target (|err|=0.0000)"
```

### ➤ Parameter override (goal = 3.0)
```
Feedback → current: 2.550, error: 0.450
...
Result → success=True, total_time=1.007s, message="Reached target (|err|=0.0000)"
```

The feedback values gradually approach the goal, and the error decreases to 0 as the actuator reaches the target.

---

## 📁 Files Included
| File | Description |
|------|--------------|
| **client.py** | Action Client node source code |
| **client_run_default.txt** | Console log for default goal (2.5) |
| **client_run_goal3.txt** | Console log for goal 3.0 |
| **final_result_default.txt** | Extracted one-line final result (optional) |
| **final_result_goal3.txt** | Extracted one-line final result (optional) |

---

## 🧾 Summary
The client node correctly connects to the `/slew_to_setpoint` Action Server, sends a parameterized goal, displays continuous feedback of the actuator position and remaining error, and logs a successful final result.

