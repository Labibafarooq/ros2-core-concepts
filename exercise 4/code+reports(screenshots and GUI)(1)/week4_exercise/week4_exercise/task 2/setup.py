from setuptools import setup

package_name = 'week4_exercise'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name, ['README.md']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='hproc03',
    maintainer_email='Labibafarooq23@gmail.com',
    description='Week 4 tf2 exercise package',
    license='MIT',
    entry_points={
        'console_scripts': [
            'static_broadcaster = week4_exercise.static_broadcaster:main',
            'dynamic_broadcaster = week4_exercise.dynamic_broadcaster:main',
        ],
    },
)
