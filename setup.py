from setuptools import setup, find_packages
from pathlib import Path

# Read the long description from README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text()

setup(
    name="messages-analyzer",
    version="0.1.0",
    
    # Author info
    author="Dominic Seton",
    author_email="your.email@example.com",  # Update this!
    
    # Description
    description="Analyze your Mac Messages history and generate beautiful HTML reports",
    long_description=long_description,
    long_description_content_type="text/markdown",
    
    # URLs
    url="https://github.com/yourusername/messages-analyzer",  # Update this!
    project_urls={
        "Bug Reports": "https://github.com/yourusername/messages-analyzer/issues",
        "Source": "https://github.com/yourusername/messages-analyzer",
        "Documentation": "https://github.com/yourusername/messages-analyzer#readme",
    },
    
    # Package info
    packages=find_packages(),
    include_package_data=True,
    
    # Dependencies
    install_requires=[
        "pandas>=2.0.0",
        "click>=8.1.0",
        "plotly>=5.14.0",
        "jinja2>=3.1.0",
        "python-dateutil>=2.8.0",
    ],
    
    # CLI entry point
    entry_points={
        "console_scripts": [
            "messages-analyze=messages_analyzer.cli:main",
        ],
    },
    
    # Requirements
    python_requires=">=3.8",
    
    # Classifiers (helps users find your package)
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Communications :: Chat",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: MacOS :: MacOS X",
    ],
    
    # Keywords for PyPI search
    keywords="messages, imessage, mac, analysis, analytics, chat, statistics",
    
    # License
    license="MIT",
)

