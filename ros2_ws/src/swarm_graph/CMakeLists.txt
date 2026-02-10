cmake_minimum_required(VERSION 3.5)
project(swarm_graph)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(tf2 REQUIRED)
find_package(tf2_ros REQUIRED)
find_package(tf2_eigen REQUIRED)
find_package(Eigen3 REQUIRED)

include_directories(
  include
  ${Eigen3_INCLUDE_DIRS}
)

add_library(swarm_graph
  src/swarm_graph.cpp
)

ament_target_dependencies(swarm_graph
  rclcpp
  std_msgs
  tf2
  tf2_ros
  tf2_eigen
  Eigen3
)

ament_export_include_directories(include)
ament_export_libraries(swarm_graph)
ament_export_dependencies(
  rclcpp
  std_msgs
  tf2
  tf2_ros
  tf2_eigen
  Eigen3
)

ament_package()






