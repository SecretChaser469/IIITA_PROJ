cmake_minimum_required(VERSION 3.5)
project(plan_env)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(visualization_msgs REQUIRED)
find_package(cv_bridge REQUIRED)
find_package(message_filters REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(Eigen3 REQUIRED)
find_package(PCL REQUIRED)
find_package(OpenCV REQUIRED)

include_directories(
  include
  ${Eigen3_INCLUDE_DIRS}
  ${PCL_INCLUDE_DIRS}
  ${OpenCV_INCLUDE_DIRS}
)

add_library(plan_env
  src/grid_map.cpp
  src/raycast.cpp
)

ament_target_dependencies(plan_env
  rclcpp
  std_msgs
  visualization_msgs
  cv_bridge
  message_filters
  sensor_msgs
  OpenCV
)

target_link_libraries(plan_env
  ${PCL_LIBRARIES}
)

ament_export_include_directories(include)
ament_export_libraries(plan_env)
ament_export_dependencies(
  rclcpp
  std_msgs
  visualization_msgs
  cv_bridge
  message_filters
  sensor_msgs
  PCL
  Eigen3
  OpenCV
)

ament_package()  
