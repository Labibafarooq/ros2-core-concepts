from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='week4_exercise', executable='static_broadcaster', name='static_broadcaster'),
        Node(package='week4_exercise', executable='dynamic_broadcaster', name='dynamic_broadcaster'),
        Node(package='week4_exercise', executable='pose_publisher', name='pose_publisher'),
        Node(
            package='week4_exercise',
            executable='pose_gui',
            name='pose_gui',
            parameters=[{'target_frame': 'sensor_frame'}, {'source_topic': '/target_pose'}]
        ),
    ])

