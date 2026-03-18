# Week 4 – Task 1: Static Transform (world -> base_link)
Executable: `static_broadcaster`
Params: `x, y, z, roll, pitch, yaw` (defaults `0, 0, 0.2, 0, 0, 0`)
Publishes latched static TF on `/tf_static` using `tf2_ros.StaticTransformBroadcaster`.

## /tf_static vs /tf
- `/tf_static`: static, **latched**; new subscribers instantly get the latest static transforms.
- `/tf`: dynamic, time-varying stream; **not** latched.

## Verify
ros2 run week4_exercise static_broadcaster
ros2 topic echo /tf_static
