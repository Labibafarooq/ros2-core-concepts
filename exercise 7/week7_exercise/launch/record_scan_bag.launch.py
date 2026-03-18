from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    bag_path = LaunchConfiguration('bag_path')

    return LaunchDescription([
        DeclareLaunchArgument(
            'bag_path',
            default_value='bags/run_1',
            description='Output folder for ros2 bag record (relative or absolute)'
        ),

        ExecuteProcess(
            cmd=['ros2', 'bag', 'record', '-o', bag_path, '/scan', '/safety/violation'],
            output='screen'
        ),
    ])
