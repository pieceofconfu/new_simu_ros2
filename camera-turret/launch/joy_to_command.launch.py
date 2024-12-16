from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import LogInfo
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    urdf_file_path = '/home/erim/ros2_ws/src/camera-turret/urdf/camera_turret.urdf'
    gazebo_world_file = '/home/erim/ros2_ws/src/worlds/new_simu.world'  # Gazebo dünyası

    return LaunchDescription([
        # Gazebo'yu başlat
        # Node(
        #     package='gazebo_ros',
        #     executable='gzserver',
        #     name='gazebo_server',
        #     output='screen',
        #     arguments=[gazebo_world_file]
        # ),
        
        # Camera Node
        Node(
            package='camera-turret',
            executable='camera_node',
            name='camera_node',
            output='screen'
        ),
        
        # URDF dosyasını robot_state_publisher ile yükle
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{'robot_description': open(urdf_file_path, 'r').read()}]
        ),

        # Gazebo'yu başlatan ve URDF modelini entegre eden plugin'i yükle
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_camera_turret',
            output='screen',
            arguments=['-file', urdf_file_path, '-entity', 'camera_turret']
        ),
    ])
