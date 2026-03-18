from launch import LaunchDescription
from launch.actions import TimerAction
from launch_ros.actions import Node

def generate_launch_description():
    server_ext = Node(
        package='week2_exercise',
        executable='book_server_extended.py',
        name='book_server_extended',
        output='screen'
    )
    gui = Node(
        package='week2_exercise',
        executable='book_pretty_gui.py',
        name='book_pretty_gui',
        output='screen'
    )
    # Delay GUI to ensure server is up
    delayed_gui = TimerAction(period=1.5, actions=[gui])
    return LaunchDescription([server_ext, delayed_gui])
