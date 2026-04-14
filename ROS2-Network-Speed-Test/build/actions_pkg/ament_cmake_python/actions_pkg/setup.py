from setuptools import find_packages
from setuptools import setup

setup(
    name='actions_pkg',
    version='0.0.0',
    packages=find_packages(
        include=('actions_pkg', 'actions_pkg.*')),
)
