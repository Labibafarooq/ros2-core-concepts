from setuptools import setup

package_name = 'week4_exercise'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/week4_exercise']),
        ('share/week4_exercise', ['package.xml', 'README.md']),
        ('share/week4_exercise/launch', [
            'launch/week4_task3.launch.py',
            'launch/week4_task3_gui.launch.py',
            'launch/bringup.launch.py',   # ✅ added correctly
        ]),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='hproc03',
    maintainer_email='',
    description='Week 4 TF tasks',
    license='',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'static_broadcaster = week4_exercise.static_broadcaster:main',
            'dynamic_broadcaster = week4_exercise.dynamic_broadcaster:main',
            'pose_publisher = week4_exercise.pose_publisher:main',
            'pose_listener = week4_exercise.pose_listener:main',
            'pose_gui = week4_exercise.gui_viewer:main',
        ],
    },
)
