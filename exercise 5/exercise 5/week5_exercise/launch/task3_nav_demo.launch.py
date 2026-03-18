from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    dry_run = LaunchConfiguration('dry_run')
    timeout_sec = LaunchConfiguration('timeout_sec')
    yaml_path = LaunchConfiguration('yaml_path')
    frame_id = LaunchConfiguration('frame_id')
    result_csv = LaunchConfiguration('result_csv')

    return LaunchDescription([
        DeclareLaunchArgument('dry_run', default_value='true'),
        DeclareLaunchArgument('timeout_sec', default_value='60.0'),
        DeclareLaunchArgument('frame_id', default_value='map'),
        DeclareLaunchArgument('yaml_path', default_value=''),
        DeclareLaunchArgument('result_csv', default_value=''),

        Node(
            package='week5_exercise',
            executable='waypoint_nav_client',
            name='waypoint_nav_client',
            output='screen',
            parameters=[
                {'dry_run': dry_run},
                {'timeout_sec': timeout_sec},
                # Leave yaml_path empty to use installed default; else override here
                *([{'yaml_path': yaml_path}] if str(yaml_path) != '' else []),
                {'frame_id': frame_id},
                *([{'result_csv': result_csv}] if str(result_csv) != '' else []),
            ],
        ),
    ])
