README.md (for week4_exercise) 

# Week 4 – TF Integration and Configuration 
 
### 📄 Task 5 – Unified Launch and Configuration 
 
This exercise defines a unified launch setup that starts all TF nodes for the project: 
- `static_broadcaster` 
- `dynamic_broadcaster` 
- `pose_publisher` 
- `pose_listener` 
 
--- 
 
## 🧩 Launch Arguments 
 
| Name | Default | Description | 
|------|----------|-------------| 
| `x, y, z` | 0.0, 0.0, 0.2 | Position of `base_link` relative to `world` | 
| `roll, pitch, yaw` | 0.0 | Orientation (in radians) of static transform | 
| `z0` | 0.2 | Dynamic base height offset | 
| `A` | 0.1 | Amplitude of oscillation | 
| `f` | 0.5 | Frequency of z(t) | 
| `R` | 0.5 | Yaw amplitude | 
| `r` | 0.25 | Yaw frequency | 
| `rate_hz` | 10.0 | Rate for broadcaster & publisher | 
| `radius` | 1.0 | Circular path radius | 
| `omega` | 0.5 | Angular speed | 
| `z_pose` | 0.0 | Height of circular trajectory | 
 
--- 
 
## 🚀 How to Run 
 
### Default configuration 
```bash 
ros2 launch week4_exercise bringup.launch.py 
  

With custom parameters 

ros2 launch week4_exercise bringup.launch.py \ 
  A:=0.25 f:=1.0 R:=0.4 rate_hz:=5.0 radius:=1.5 omega:=0.8 z:=0.3 
  

Expected Output 

[static_broadcaster] Published STATIC transform world->base_link 
[dynamic_broadcaster] Dynamic TF base_link->sensor_frame @10Hz ... 
[pose_publisher] Publishing /target_pose @10Hz ... 
[pose_listener] Transforming poses into 'sensor_frame' 
  

 

🧠 Notes 

    All parameters declared in the launch file can be changed at runtime. 

    Launch-level defaults override internal code defaults. 

    The system is modular and can be extended with GUI or RViz visualization. 

    Use ros2 topic echo /tf or ros2 run tf2_tools view_frames to inspect the TF tree. 

 

Result: 

 ✅ All nodes run under a single configurable launch file. 

 ✅ Launch arguments control all parameters dynamically. 

 ✅ Meets Task 5 requirements for unified configuration and parameter documentation. 

 
