from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    bag_path = LaunchConfiguration('bag_path')
    threshold = LaunchConfiguration('threshold')

    return LaunchDescription([
        DeclareLaunchArgument(
            'bag_path',
            default_value='bags/run_1',
            description='Bag directory to replay (must contain /scan)'
        ),
        DeclareLaunchArgument(
            'threshold',
            default_value='0.5',
            description='Safety threshold distance in meters'
        ),

        # Play back the bag (publishes /scan, /safety/violation, etc.)
        ExecuteProcess(
            cmd=['ros2', 'bag', 'play', bag_path],
            output='screen'
        ),

        # Run obstacle_monitor again to consume /scan from the bag
        Node(
            package='week7_exercise',
            executable='obstacle_monitor',
            name='obstacle_monitor_from_bag',
            output='screen',
            parameters=[{
                'threshold': threshold,
            }]
        ),
    ])
