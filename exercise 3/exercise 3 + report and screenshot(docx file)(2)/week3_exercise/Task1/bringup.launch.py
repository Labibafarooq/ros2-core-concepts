from launch import LaunchDescription
from launch_ros.actions import Node
import os
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    yaml_path = os.path.join(get_package_share_directory('week3_exercise'),
                             'params', 'actuator.yaml')
    return LaunchDescription([
        Node(
            package='week3_exercise',
            executable='server.py',
            name='slew_server',
            output='screen',
            parameters=[yaml_path]
        )
    ])
