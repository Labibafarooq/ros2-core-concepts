from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    parent_frame = DeclareLaunchArgument('parent_frame', default_value='world')
    base_frame   = DeclareLaunchArgument('base_frame',   default_value='base_link')
    sensor_frame = DeclareLaunchArgument('sensor_frame', default_value='sensor_frame')

    # Dynamic TF params
    z0   = DeclareLaunchArgument('z0',   default_value='0.2')
    A    = DeclareLaunchArgument('A',    default_value='0.1')
    f    = DeclareLaunchArgument('f',    default_value='0.5')   # Hz
    R    = DeclareLaunchArgument('R',    default_value='0.5')   # yaw amplitude (rad)
    ryaw = DeclareLaunchArgument('ryaw', default_value='0.25')  # Hz
    rate = DeclareLaunchArgument('rate', default_value='10.0')  # Hz

    # Pose publisher params
    r    = DeclareLaunchArgument('r',    default_value='1.0')   # meters
    omega= DeclareLaunchArgument('omega',default_value='0.5')   # rad/s

    ld = LaunchDescription([
        parent_frame, base_frame, sensor_frame,
        z0, A, f, R, ryaw, rate,
        r, omega
    ])

    # 1) Static TF: world -> base_link
    static = Node(
        package='week4_exercise',
        executable='static_broadcaster',
        name='static_broadcaster',
        output='screen',
        parameters=[{
            'x': 0.0, 'y': 0.0, 'z': 0.2,
            'roll': 0.0, 'pitch': 0.0, 'yaw': 0.0,
            # if your node supports frame ids, pass them here (optional):
            # 'parent_frame': LaunchConfiguration('parent_frame'),
            # 'child_frame':  LaunchConfiguration('base_frame'),
        }]
    )

    # 2) Dynamic TF: base_link -> sensor_frame
    dynamic = Node(
        package='week4_exercise',
        executable='dynamic_broadcaster',
        name='dynamic_broadcaster',
        output='screen',
        parameters=[{
            'parent_frame': LaunchConfiguration('base_frame'),
            'child_frame':  LaunchConfiguration('sensor_frame'),
            'z0':   LaunchConfiguration('z0'),
            'A':    LaunchConfiguration('A'),
            'f':    LaunchConfiguration('f'),
            'R':    LaunchConfiguration('R'),
            'r':    LaunchConfiguration('ryaw'),
            'rate': LaunchConfiguration('rate'),
        }]
    )

    # 3) Pose publisher in parent frame (default world)
    pose_pub = Node(
        package='week4_exercise',
        executable='pose_publisher',
        name='pose_publisher',
        output='screen',
        parameters=[{
            'frame_id': LaunchConfiguration('parent_frame'),
            'r':       LaunchConfiguration('r'),
            'omega':   LaunchConfiguration('omega'),
        }]
    )

    # 4) Pose listener: transform to sensor_frame
    pose_listener = Node(
        package='week4_exercise',
        executable='pose_listener',
        name='pose_listener',
        output='screen',
        parameters=[{
            'target_frame': LaunchConfiguration('sensor_frame'),
            'source_topic': '/target_pose'
        }]
    )

    for n in (static, dynamic, pose_pub, pose_listener):
        ld.add_action(n)

    return ld
