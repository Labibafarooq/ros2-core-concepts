from launch import LaunchDescription
from launch.actions import TimerAction
from launch_ros.actions import Node

def generate_launch_description():
    server = Node(
        package='week2_exercise',
        executable='book_server.py',
        name='book_server',
        output='screen'
    )
    gui = Node(
        package='week2_exercise',
        executable='book_gui.py',
        name='book_gui',
        output='screen'
    )
    # Give server a moment, then open GUI
    delayed_gui = TimerAction(period=1.5, actions=[gui])

    return LaunchDescription([server, delayed_gui])
