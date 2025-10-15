"""
Setup configuration for Flight3D - Professional 3D Flight Path Planning Library
==============================================================================

Designed for PyPI publication and GitHub stardom (target: 10,000 stars ⭐)
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
requirements = []
try:
    with open('requirements.txt', 'r', encoding='utf-8') as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
except FileNotFoundError:
    # Fallback requirements
    requirements = [
        'numpy>=1.21.0',
        'plotly>=5.0.0',
        'geopy>=2.2.0',
        'scipy>=1.8.0',
        'dataclasses>=0.6;python_version<"3.7"'
    ]

# Development requirements
dev_requirements = [
    'pytest>=7.0.0',
    'pytest-cov>=4.0.0',
    'black>=22.0.0',
    'flake8>=5.0.0',
    'mypy>=0.991',
    'sphinx>=5.0.0',
    'sphinx-rtd-theme>=1.0.0',
    'twine>=4.0.0'
]

setup(
    name="flight3d",
    version="1.0.0",
    
    # Package metadata
    author="Flight3D Development Team",
    author_email="contact@flight3d.dev",
    description="Professional 3D Flight Path Planning Library with A* Algorithm",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/flight3d",
    download_url="https://github.com/yourusername/flight3d/archive/v1.0.0.tar.gz",
    
    # Package configuration
    packages=find_packages(exclude=['tests*', 'docs*', 'examples*']),
    package_data={
        'flight3d': [
            'data/*.json',
            'templates/*.html',
            'examples/*.py'
        ]
    },
    include_package_data=True,
    
    # Dependencies
    install_requires=requirements,
    extras_require={
        'dev': dev_requirements,
        'docs': [
            'sphinx>=5.0.0',
            'sphinx-rtd-theme>=1.0.0',
            'myst-parser>=0.18.0'
        ],
        'viz': [
            'plotly>=5.0.0',
            'kaleido>=0.2.1'  # For static image export
        ],
        'all': dev_requirements + [
            'plotly>=5.0.0',
            'kaleido>=0.2.1',
            'sphinx>=5.0.0',
            'sphinx-rtd-theme>=1.0.0'
        ]
    },
    
    # Python requirements
    python_requires=">=3.8",
    
    # Entry points
    entry_points={
        'console_scripts': [
            'flight3d-plan=flight3d.cli:main',
            'flight3d-visualize=flight3d.cli:visualize',
        ],
    },
    
    # Classification
    classifiers=[
        # Development status
        "Development Status :: 5 - Production/Stable",
        
        # Intended audience
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Education",
        
        # Topic
        "Topic :: Scientific/Engineering",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Scientific/Engineering :: GIS",
        "Topic :: Scientific/Engineering :: Visualization",
        "Topic :: Software Development :: Libraries :: Python Modules",
        
        # License
        "License :: OSI Approved :: MIT License",
        
        # Programming language
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3 :: Only",
        
        # Operating system
        "Operating System :: OS Independent",
        
        # Environment
        "Environment :: Console",
        "Environment :: Web Environment",
        
        # Natural language
        "Natural Language :: English",
    ],
    
    # Keywords for PyPI search
    keywords=[
        "flight", "pathfinding", "3d", "aviation", "planning", "astar", 
        "visualization", "drone", "uav", "aircraft", "navigation", "gis",
        "geospatial", "optimization", "algorithm", "plotly", "interactive"
    ],
    
    # Project URLs
    project_urls={
        "Bug Reports": "https://github.com/yourusername/flight3d/issues",
        "Source": "https://github.com/yourusername/flight3d",
        "Documentation": "https://flight3d.readthedocs.io/",
        "Examples": "https://github.com/yourusername/flight3d/tree/main/examples",
        "Changelog": "https://github.com/yourusername/flight3d/blob/main/CHANGELOG.md",
        "Funding": "https://github.com/sponsors/yourusername",
    },
    
    # Archive options
    zip_safe=False,
    
    # Platform
    platforms=['any'],
    
    # License file
    license_files=['LICENSE'],
)

# Post-install message
print("""
🚁 Flight3D Installation Complete! 🚁

Thank you for installing Flight3D - the professional 3D flight path planning library!

Quick Start:
-----------
>>> from flight3d import FlightPlanner, Aircraft
>>> aircraft = Aircraft(speed=80, max_range=100000)
>>> planner = FlightPlanner(bounds=(39.8, 40.2, 116.2, 116.8, 0, 1000), aircraft=aircraft)
>>> path, time = planner.plan_path((39.85, 116.25, 200), (40.15, 116.75, 400))

Resources:
---------
📖 Documentation: https://flight3d.readthedocs.io/
🐛 Bug Reports: https://github.com/yourusername/flight3d/issues
⭐ Star us on GitHub: https://github.com/yourusername/flight3d
💬 Discussions: https://github.com/yourusername/flight3d/discussions

Target: 10,000 GitHub Stars ⭐ - Help us reach this milestone!

Happy Flying! ✈️
""")
