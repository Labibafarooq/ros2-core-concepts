from launch import LaunchDescription
from launch.actions import ExecuteProcess

def generate_launch_description():
    return LaunchDescription([
        ExecuteProcess(
            cmd=['ros2', 'interface', 'show', 'week2_exercise/srv/BookLookup'],
            output='screen'
        )
    ])

