from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'hd2102_driver'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob(os.path.join('launch', '*'))),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='manatohirabayashi',
    maintainer_email='manato.hirabayashi@tier4.jp',
    description='ROS2 driver to publish measured illuminance value by Delta OHM inc. HD2102.2',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'hd2102_node = hd2102_driver.hd2102_node:main'
        ],
    },
)
