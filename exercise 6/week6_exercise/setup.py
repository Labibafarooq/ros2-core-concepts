from setuptools import find_packages, setup

package_name = 'week6_exercise'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', [
            'launch/tf_pose_broadcaster.launch.py',
        ]),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='you@example.com',
    description='AI4CI Week 6 – Testing with Nodes',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'tf_pose_broadcaster = week6_exercise.tf_pose_broadcaster:main',
            'sine_wave_publisher = week6_exercise.sine_wave_publisher:main',
        ],
    },
)
