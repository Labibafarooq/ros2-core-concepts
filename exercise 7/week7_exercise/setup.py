from setuptools import setup

package_name = 'week7_exercise'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', [
            'launch/qos_lidar_playground.launch.py',
            'launch/record_scan_bag.launch.py',
            'launch/play_scan_bag.launch.py',
        ]),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='you@example.com',
    description='AI4CI Week 7 – Perception -> Safety pipeline with Bags & QoS',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'lidar_simulator = week7_exercise.lidar_simulator:main',
            'obstacle_monitor = week7_exercise.obstacle_monitor:main',
            'map_server_sim = week7_exercise.map_server_sim:main',
        ],
    },
)
