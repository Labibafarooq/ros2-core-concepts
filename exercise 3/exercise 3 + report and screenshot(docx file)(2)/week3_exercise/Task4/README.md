# Task 4 – Parameter Exploration (4 pts)

### 🎯 Objective
Test how parameter changes (`max_velocity` and `tolerance`) influence the actuator’s behavior and performance.

---

### ⚙️ Configurations Tested
| Test | Parameters | Observation |
|------|-------------|--------------|
| **Baseline** | `max_velocity: 0.5`, `tolerance: 0.02` | Smooth movement, total time ≈ 6 s |
| **Fast** | `max_velocity: 1.0`, `tolerance: 0.02` | Reached target faster, total time ≈ 3 s |
| **Loose Tolerance** | `max_velocity: 0.5`, `tolerance: 0.05` | Stopped earlier, total time ≈ 5 s |

---

### 🧩 Summary
When `max_velocity` was increased to **1.0**, the actuator reached the target in about half the time because it moved faster per update.  
When `tolerance` was relaxed to **0.05**, the actuator stopped earlier since a larger error was considered acceptable, reducing the total time slightly but with less precision in the final position.

---

### 📁 Files Included
