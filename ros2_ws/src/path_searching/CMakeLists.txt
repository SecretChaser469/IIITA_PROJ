cmake_minimum_required(VERSION 3.5)
project(path_searching)

set(CMAKE_CXX_STANDARD 14)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(visualization_msgs REQUIRED)
find_package(cv_bridge REQUIRED)
find_package(plan_env REQUIRED)
find_package(Eigen3 REQUIRED)
find_package(PCL REQUIRED)

include_directories(
    include
    ${Eigen3_INCLUDE_DIRS}
    ${PCL_INCLUDE_DIRS}
)

add_library(path_searching
    src/dyn_a_star.cpp
)

ament_target_dependencies(path_searching
    rclcpp
    std_msgs
    visualization_msgs
    cv_bridge
    plan_env
    Eigen3
    PCL
)

ament_export_include_directories(include)
ament_export_libraries(path_searching)
ament_export_dependencies(
    rclcpp
    std_msgs
    visualization_msgs
    cv_bridge
    plan_env
    Eigen3
    PCL
)

ament_package()  
