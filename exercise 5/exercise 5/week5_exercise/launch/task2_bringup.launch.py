from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='week5_exercise', executable='payload_broadcaster', name='payload_broadcaster', output='screen'),
        Node(package='week5_exercise', executable='payload_listener',   name='payload_listener',   output='screen'),
        Node(package='week5_exercise', executable='battery_sim',        name='battery_sim',        output='screen'),
        Node(package='week5_exercise', executable='telemetry_pub',      name='telemetry_pub',      output='screen'),
        Node(package='week5_exercise', executable='beacon_markers',     name='beacon_markers',     output='screen'),

        # Auto odometry (so speed appears without manual publishing)
        Node(package='week5_exercise', executable='odom_spoofer', name='odom_spoofer', output='screen',
             parameters=[{'rate_hz': 10.0, 'vx': 0.20}]),

        # One-shot latched goal for markers
        Node(package='week5_exercise', executable='goal_spoofer', name='goal_spoofer', output='screen',
             parameters=[{'x': 1.0, 'y': 0.5, 'z': 0.0}]),
    ])
