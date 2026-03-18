from launch import LaunchDescription
from launch.actions import TimerAction
from launch_ros.actions import Node

def generate_launch_description():
    # Start the extended server
    server_ext = Node(
        package='week2_exercise',
        executable='book_server_extended.py',
        name='book_server_extended',
        output='screen'
    )

    # Client automatically asks for “gatsby”
    client = Node(
        package='week2_exercise',
        executable='book_client.py',
        name='book_client',
        output='screen',
    )

    # Delay client by 5 seconds to let server start
    delayed_client = TimerAction(period=5.0, actions=[client])

    return LaunchDescription([
        server_ext,
        delayed_client
    ])
