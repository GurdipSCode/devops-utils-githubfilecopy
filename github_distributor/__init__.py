"""
GitHub File Distributor
A tool to distribute files from one repository to multiple repositories.
"""

__version__ = "1.0.0"

from .github_client import GitHubClient, Repository
from .distributor import FileDistributor
from .config import TokenManager, DistributionConfig

__all__ = [
    "GitHubClient",
    "Repository",
    "FileDistributor",
    "TokenManager",
    "DistributionConfig",
]
