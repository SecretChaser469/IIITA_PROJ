from setuptools import setup
import os
from glob import glob

package_name = 'ego_planner_py'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('lib', package_name, 'templates'), glob('ego_planner_py/templates/*.html')),
    ],
    install_requires=['setuptools', 'flask'],
    zip_safe=True,
    maintainer='user',
    maintainer_email='user@todo.todo',
    description='Python version of ego_planner for Swarm-Formation',
    license='GPLv3',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'ego_replan_fsm = ego_planner_py.ego_replan_fsm:main',
            'traj_server = ego_planner_py.traj_server:main',
            'dashboard = ego_planner_py.dashboard:main',
        ],
    },
)
