cmake_minimum_required(VERSION 3.5)
project(quadrotor_msgs)

# Default to C++14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(nav_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/AuxCommand.msg"
  "msg/Corrections.msg"
  "msg/Gains.msg"
  "msg/OutputData.msg"
  "msg/PositionCommand.msg"
  "msg/PPROutputData.msg"
  "msg/Serial.msg"
  "msg/SO3Command.msg"
  "msg/StatusData.msg"
  "msg/TRPYCommand.msg"
  "msg/Odometry.msg"
  "msg/PolynomialTrajectory.msg"
  "msg/LQRTrajectory.msg"
  DEPENDENCIES geometry_msgs nav_msgs
)

# If you have C++ code in src/ like decode_msgs.cpp / encode_msgs.cpp
# You must decide if they are libraries or executables and link them
# against rosidl_generated targets.
# For now, I'm assuming we want to compile them as libraries.
# Need to check dependencies (e.g. Eigen3, roscpp/rclcpp).

find_package(Eigen3 REQUIRED)

# add_library(decode_msgs src/decode_msgs.cpp)
# add_library(encode_msgs src/encode_msgs.cpp)
#
# rosidl_target_interfaces(decode_msgs ${PROJECT_NAME} "rosidl_typesupport_cpp")
# rosidl_target_interfaces(encode_msgs ${PROJECT_NAME} "rosidl_typesupport_cpp")
#
# target_include_directories(decode_msgs PUBLIC
#   $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
#   $<INSTALL_INTERFACE:include>
#   ${EIGEN3_INCLUDE_DIR}
# )
# target_include_directories(encode_msgs PUBLIC
#   $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
#   $<INSTALL_INTERFACE:include>
#   ${EIGEN3_INCLUDE_DIR}
# )

ament_export_dependencies(rosidl_default_runtime geometry_msgs nav_msgs)

ament_package()

