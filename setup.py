"""Setup configuration for GitHub File Distributor."""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="github-file-distributor",
    version="1.0.0",
    author="Your Name",
    description="Distribute files from one GitHub repo to multiple repos",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/github-file-distributor",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.7",
    install_requires=[
        "requests>=2.31.0",
    ],
    entry_points={
        "console_scripts": [
            "github-distribute=github_distributor.cli:main",
        ],
    },
)
