from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='week6_exercise',
            executable='tf_pose_broadcaster',
            name='tf_pose_broadcaster',
            output='screen',
            parameters=[
                {'radius': 1.0},
                {'omega': 0.5},
                {'publish_hz': 20.0},
            ]
        )
    ])
