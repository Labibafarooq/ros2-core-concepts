from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='week1_exercise', executable='temperature_sensor',
             name='temperature_sensor', output='screen'),
        Node(package='week1_exercise', executable='temperature_monitor_counter',
             name='temperature_monitor_counter', output='screen'),
        Node(package='week1_exercise', executable='temperature_dashboard_counter',
             name='temperature_dashboard_counter', output='screen'),
    ])
