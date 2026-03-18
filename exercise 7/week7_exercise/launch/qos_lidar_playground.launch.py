from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # LaunchConfigs for parameters
    mode = LaunchConfiguration('mode')
    reliability = LaunchConfiguration('reliability')
    history = LaunchConfiguration('history')
    depth = LaunchConfiguration('depth')
    publish_hz = LaunchConfiguration('publish_hz')
    threshold = LaunchConfiguration('threshold')

    return LaunchDescription([
        # --- Arguments ---
        DeclareLaunchArgument(
            'mode',
            default_value='sensor_data',
            description="QoS mode for lidar_simulator: 'sensor_data' or 'custom'"
        ),
        DeclareLaunchArgument(
            'reliability',
            default_value='best_effort',
            description="Reliability for custom mode: 'reliable' or 'best_effort'"
        ),
        DeclareLaunchArgument(
            'history',
            default_value='keep_last',
            description="History for custom mode: 'keep_last' or 'keep_all'"
        ),
        DeclareLaunchArgument(
            'depth',
            default_value='10',
            description='Queue depth for lidar_simulator in custom mode'
        ),
        DeclareLaunchArgument(
            'publish_hz',
            default_value='30.0',
            description='Publishing rate for lidar_simulator (Hz)'
        ),
        DeclareLaunchArgument(
            'threshold',
            default_value='0.5',
            description='Safety threshold distance in meters'
        ),

        # --- Nodes ---
        Node(
            package='week7_exercise',
            executable='lidar_simulator',
            name='lidar_simulator',
            output='screen',
            parameters=[{
                'mode': mode,
                'reliability': reliability,
                'history': history,
                'depth': depth,
                'publish_hz': publish_hz,
            }]
        ),

        Node(
            package='week7_exercise',
            executable='obstacle_monitor',
            name='obstacle_monitor',
            output='screen',
            parameters=[{
                'threshold': threshold,
            }]
        ),
    ])
