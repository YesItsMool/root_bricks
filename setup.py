from setuptools import setup, find_packages

setup(
    name='root_bricks',
    version='0.1.0',
    description='A versatile tool for setting up full-stack projects with various tech stacks.',
    long_description=open('README.rst').read(),
    long_description_content_type='text/x-rst',
    author='Your Name',
    author_email='your.email@example.com',
    url='https://github.com/yourusername/root_bricks',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    include_package_data=True,  # To include non-Python files specified in MANIFEST.in
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: GNU General Public License v3 (GPLv3)',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
    ],
    install_requires=[
        'jinja2',
        # Add other dependencies your package requires here
    ],
    extras_require={
        'dev': [
            'pytest',
            'tox',
            'ruff',
            # Add other development dependencies here
        ],
    },
    python_requires='>=3.8',
    entry_points={
        'console_scripts': [
            'root-bricks=src.root_bricks.cli:main',  # Adjust based on your CLI entry point
        ],
    },
)
