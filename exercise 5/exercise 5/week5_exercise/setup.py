# ~/ros2_ws/src/week5_exercise/setup.py
from setuptools import setup
import os
from glob import glob

package_name = 'week5_exercise'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),  glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'),  glob('config/*.yaml')),  # ← add this line
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='student',
    maintainer_email='student@example.com',
    description='Week5 Exercise - TurtleBot3 Sense-Plan-Explain',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'payload_broadcaster = week5_exercise.payload_broadcaster:main',
            'payload_listener   = week5_exercise.payload_listener:main',
            'battery_sim        = week5_exercise.battery_sim:main',
            'telemetry_pub      = week5_exercise.telemetry_pub:main',
            'beacon_markers     = week5_exercise.beacon_markers:main',
            'odom_spoofer       = week5_exercise.odom_spoofer:main',
            'goal_spoofer       = week5_exercise.goal_spoofer:main',
            'waypoint_nav_client= week5_exercise.waypoint_nav_client:main',
        ],
    },
)
