from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # --- Static TF (world -> base_link) args ---
    x_arg     = DeclareLaunchArgument('static_x', default_value='0.0')
    y_arg     = DeclareLaunchArgument('static_y', default_value='0.0')
    z_arg     = DeclareLaunchArgument('static_z', default_value='0.2')
    roll_arg  = DeclareLaunchArgument('static_roll', default_value='0.0')
    pitch_arg = DeclareLaunchArgument('static_pitch', default_value='0.0')
    yaw_arg   = DeclareLaunchArgument('static_yaw', default_value='0.0')

    # --- Dynamic TF (base_link -> sensor_frame) args ---
    z0_arg     = DeclareLaunchArgument('z0', default_value='0.2')
    A_arg      = DeclareLaunchArgument('A',  default_value='0.1')
    f_arg      = DeclareLaunchArgument('f',  default_value='0.5')
    R_arg      = DeclareLaunchArgument('R',  default_value='0.5')
    r_arg      = DeclareLaunchArgument('r',  default_value='0.25')
    rate_arg   = DeclareLaunchArgument('rate_hz', default_value='10.0')

    # --- Pose publisher (/target_pose) args ---
    radius_arg = DeclareLaunchArgument('radius', default_value='1.0')
    omega_arg  = DeclareLaunchArgument('omega',  default_value='0.5')
    pubz_arg   = DeclareLaunchArgument('pub_z',  default_value='0.0')
    frame_arg  = DeclareLaunchArgument('pub_frame', default_value='world')

    # --- Pose listener args ---
    listener_target_arg = DeclareLaunchArgument('listener_target', default_value='sensor_frame')

    static_broadcaster = Node(
        package='week4_exercise',
        executable='static_broadcaster',
        name='static_broadcaster',
        parameters=[{
            'x':     LaunchConfiguration('static_x'),
            'y':     LaunchConfiguration('static_y'),
            'z':     LaunchConfiguration('static_z'),
            'roll':  LaunchConfiguration('static_roll'),
            'pitch': LaunchConfiguration('static_pitch'),
            'yaw':   LaunchConfiguration('static_yaw'),
        }]
    )

    dynamic_broadcaster = Node(
        package='week4_exercise',
        executable='dynamic_broadcaster',
        name='dynamic_broadcaster',
        parameters=[{
            'z0':      LaunchConfiguration('z0'),
            'A':       LaunchConfiguration('A'),
            'f':       LaunchConfiguration('f'),
            'R':       LaunchConfiguration('R'),
            'r':       LaunchConfiguration('r'),
            'rate_hz': LaunchConfiguration('rate_hz'),
        }]
    )

    pose_publisher = Node(
        package='week4_exercise',
        executable='pose_publisher',
        name='pose_publisher',
        parameters=[{
            'radius': LaunchConfiguration('radius'),
            'omega':  LaunchConfiguration('omega'),
            'z':      LaunchConfiguration('pub_z'),
            'frame':  LaunchConfiguration('pub_frame'),
        }]
    )

    pose_listener = Node(
        package='week4_exercise',
        executable='pose_listener',
        name='pose_listener',
        parameters=[{
            'target_frame': LaunchConfiguration('listener_target'),
        }]
    )

    return LaunchDescription([
        # Declare args
        x_arg, y_arg, z_arg, roll_arg, pitch_arg, yaw_arg,
        z0_arg, A_arg, f_arg, R_arg, r_arg, rate_arg,
        radius_arg, omega_arg, pubz_arg, frame_arg,
        listener_target_arg,
        # Nodes
        static_broadcaster,
        dynamic_broadcaster,
        pose_publisher,
        pose_listener,
    ])
