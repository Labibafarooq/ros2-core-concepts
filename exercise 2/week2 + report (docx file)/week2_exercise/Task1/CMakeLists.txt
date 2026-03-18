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

ament_package()
