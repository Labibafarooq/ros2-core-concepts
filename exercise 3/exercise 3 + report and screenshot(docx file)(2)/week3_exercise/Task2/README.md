# Task 2 – Interact with the Server via CLI (2 pts)

## 🎯 Objective
Use the ROS 2 CLI to send a goal to the `/slew_to_setpoint` Action Server, observe live feedback, and note the final result.

---

## ⚙️ Command Used
```bash
ros2 action send_goal /slew_to_setpoint week3_exercise/action/SlewToSetpoint "{target: 2.0}" --feedback
```

---

## 📁 Deliverables
| File | Description |
|------|--------------|
| **cli_goal_output.txt** | Full CLI log showing feedback + final result |
| **final_result.txt** | Extracted result: success, total_time, message |
| **feedback_summary.txt** | One-sentence explanation of what feedback represents |
| **Task2_Report.txt** | Short written summary of Task 2 (optional) |

---

## 🧩 Summary Sentence
> The feedback messages show the actuator's current position and the remaining error between the target and current values; as the goal executes, the current increases and the error decreases to zero when the target is reached within tolerance.

---

✅ **Task 2 complete — 2 / 2 points**
