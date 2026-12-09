from setuptools import find_packages, setup

package_name = 'posiview_parsers'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
    ],
    package_data={
    },
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Jens Renken',
    maintainer_email='jrenken@marum.de',
    description='custom dataparsers for the QGIS plugin PosiView',
    license='MIT',
    extras_require={
    },
)
