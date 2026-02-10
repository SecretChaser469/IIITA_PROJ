from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from ament_index_python.packages import get_package_share_directory
import os

def generate_launch_description():
    drone_id = LaunchConfiguration('drone_id', default='0')
    map_size_x = LaunchConfiguration('map_size_x', default='40.0')
    map_size_y = LaunchConfiguration('map_size_y', default='40.0')
    map_size_z = LaunchConfiguration('map_size_z', default='5.0')
    target_x = LaunchConfiguration('target_x', default='15.0')
    target_y = LaunchConfiguration('target_y', default='15.0')
    target_z = LaunchConfiguration('target_z', default='1.0')

    return LaunchDescription([
        DeclareLaunchArgument('drone_id', default_value='0'),
        DeclareLaunchArgument('map_size_x', default_value='40.0'),
        DeclareLaunchArgument('map_size_y', default_value='40.0'),
        DeclareLaunchArgument('map_size_z', default_value='5.0'),
        DeclareLaunchArgument('target_x', default_value='15.0'),
        DeclareLaunchArgument('target_y', default_value='15.0'),
        DeclareLaunchArgument('target_z', default_value='1.0'),
        
        # Main Planner Node
        Node(
            package='ego_planner_py',
            executable='ego_replan_fsm',
            name=[ 'drone_', drone_id, '_ego_planner_node'],
            output='screen',
            parameters=[{
                'drone_id': drone_id,
                'map_size_x': map_size_x,
                'map_size_y': map_size_y,
                'map_size_z': map_size_z,
                'fsm/flight_type': 3, # Manual target
                # Add other parameters as needed
            }],
            remappings=[
                # Remap topics to match C++ version behavior if needed
                ('odom_world', ['drone_', drone_id, '_visual_slam/odom']),
                ('planning/trajectory', ['drone_', drone_id, '_planning/trajectory']),
                ('planning/data_display', ['drone_', drone_id, '_planning/data_display']),
                # etc
            ]
        ),
        
        # Trajectory Server
        Node(
            package='ego_planner_py',
            executable='traj_server',
            name=['drone_', drone_id, '_traj_server'],
            output='screen',
            parameters=[{'drone_id': drone_id}]
        ),
        
        # Dashboard (web server)
        # We can run this as a separate process or node
        Node(
            package='ego_planner_py',
            executable='dashboard',
            name='dashboard',
            output='screen'
        )
    ])
