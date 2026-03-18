from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription(
        [
            Node(
                package="week5_exercise",
                executable="payload_broadcaster",
                name="payload_broadcaster",
                output="screen",
            ),
            Node(
                package="week5_exercise",
                executable="payload_listener",
                name="payload_listener",
                output="screen",
            ),
        ]
    )
