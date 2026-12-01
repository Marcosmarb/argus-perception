from setuptools import find_packages, setup

package_name = 'argus_perception'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='marcos',
    maintainer_email='marcosmarb92@gmail.com',
    description='ROS 2 perception pipeline for aerial drone video (VisDrone)',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'video_publisher = argus_perception.video_publisher:main',
            'detector = argus_perception.detector:main'
        ],
    },
)
