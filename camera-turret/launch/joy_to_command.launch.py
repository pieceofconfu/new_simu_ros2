from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import LogInfo, DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    urdf_file_path = '/home/erim/ros2_ws/src/camera-turret/urdf/camera_turret.urdf'
    gazebo_world_file = '/home/erim/ros2_ws/src/camera-turret/worlds/new_simu.world'  # Gazebo dünyası

    # Gazebo'nun başlangıç dosyasını al
    gazebo_ros_pkg = get_package_share_directory('gazebo_ros')
    gazebo_launch_file = os.path.join(gazebo_ros_pkg, 'launch', 'gazebo.launch.py')

    return LaunchDescription([
        # Gazebo'yu başlatan ve dünya dosyasını entegre eden kısmı ekle
        DeclareLaunchArgument('world', default_value=gazebo_world_file, description='Gazebo world file'),
        IncludeLaunchDescription(gazebo_launch_file, launch_arguments={'world_name': gazebo_world_file}.items()),

        # Kamera Node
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

        # Crosshair Overlay Python scriptini çalıştır (ROS2 node olarak)
        Node(
            package='camera-turret',  # Python scriptinin bulunduğu paket
            executable='camera_overlay.py',  # Python scriptinin çalıştırılacak executable ismi
            name='camera_overlay_node',
            output='screen'
        ),
        
        # hareket Python scriptini çalıştır (ROS2 node olarak)
        Node(
            package='camera-turret',  # Python scriptinin bulunduğu paket
            executable='joy_to_command_ros2.py',  # Python scriptinin çalıştırılacak executable ismi
            name='joy_to_command_ros2_node',
            output='screen'
        ),
    ])
