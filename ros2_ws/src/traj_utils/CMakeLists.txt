cmake_minimum_required(VERSION 3.5)
project(traj_utils)

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(visualization_msgs REQUIRED)
find_package(rosidl_default_generators REQUIRED)

find_package(Eigen3 REQUIRED)

# Generate messages
rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/DataDisp.msg"
  "msg/PolyTraj.msg"
  "msg/Assignment.msg"
  DEPENDENCIES std_msgs geometry_msgs
)


add_library(traj_utils
  src/planning_visualization.cpp
)
target_include_directories(traj_utils PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>
  ${EIGEN3_INCLUDE_DIR}
)
ament_target_dependencies(traj_utils
  rclcpp
  std_msgs
  geometry_msgs
  visualization_msgs
)
# Make sure library can find generated message headers
rosidl_target_interfaces(traj_utils ${PROJECT_NAME} "rosidl_typesupport_cpp")

# Export dependencies
ament_export_dependencies(rclcpp std_msgs geometry_msgs visualization_msgs rosidl_default_runtime)
ament_export_include_directories(include)
ament_export_libraries(traj_utils)

ament_package()  
