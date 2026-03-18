cmake_minimum_required(VERSION 3.8)
project(week3_exercise)

find_package(ament_cmake REQUIRED)
find_package(rclpy REQUIRED)
find_package(std_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# Generate the action interface
rosidl_generate_interfaces(${PROJECT_NAME}
  "action/SlewToSetpoint.action"
  DEPENDENCIES builtin_interfaces
)

# Install Python scripts
install(PROGRAMS
  scripts/server.py
  scripts/gui_client.py
  scripts/client.py
  DESTINATION lib/${PROJECT_NAME}
)

# Install launch and params
install(DIRECTORY launch params
  DESTINATION share/${PROJECT_NAME}
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
