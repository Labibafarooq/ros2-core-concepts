from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='week1_exercise', executable='temperature_sensor',
             name='temperature_sensor', output='screen'),
        Node(package='week1_exercise', executable='temperature_monitor',
             name='temperature_monitor', output='screen'),
        Node(package='week1_exercise', executable='temperature_dashboard',
             name='temperature_dashboard', output='screen'),
    ])
