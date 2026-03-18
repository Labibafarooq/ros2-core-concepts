cmake_minimum_required(VERSION 3.8)
project(week2_exercise)

# Optional: add compile warnings for safety
if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# --- REQUIRED PACKAGES ---
find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

# --- INTERFACE GENERATION ---
# This command generates Python/C++ code from your BookLookup.srv
rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/BookLookup.srv"
)

# --- EXPORT DEPENDENCIES ---
ament_export_dependencies(rosidl_default_runtime)
# Install Python scripts so `ros2 run week2_exercise book_server.py` works
# Install Python scripts so `ros2 run` works
# --- Install Python executables ---
install(PROGRAMS
  scripts/book_server.py
  scripts/book_client.py
  scripts/book_gui.py
  scripts/book_gui_auto.py
  scripts/book_server_extended.py
  scripts/book_pretty_gui.py        # <— added for Task 5 pretty GUI
  DESTINATION lib/${PROJECT_NAME}
)

# --- Install launch directory ---
install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

# Install launch files
install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
