import os
from glob import glob
from setuptools import setup

package_name = 'week1_exercise'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        # package index + package.xml
        (os.path.join('share', 'ament_index', 'resource_index', 'packages'),
         [os.path.join('resource', package_name)]),
        (os.path.join('share', package_name), ['package.xml']),
        # <<< INSTALL ALL LAUNCH FILES >>>
        (os.path.join('share', package_name, 'launch'),
         glob(os.path.join('launch', '*launch.py'))),
        # resource marker
        (os.path.join('share', package_name, 'resource'),
         [os.path.join('resource', package_name)]),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='hproc03',
    maintainer_email='Labibafarooq23@gmail.com',
    description='Week 1 ROS 2 exercise',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'temperature_sensor = week1_exercise.temperature_sensor:main',
            'temperature_monitor = week1_exercise.temperature_monitor:main',
            'temperature_monitor_counter = week1_exercise.temperature_monitor_counter:main',
            'temperature_dashboard = week1_exercise.temperature_dashboard:main',
            'temperature_dashboard_counter = week1_exercise.temperature_dashboard_counter:main',


        ],
    },
)

