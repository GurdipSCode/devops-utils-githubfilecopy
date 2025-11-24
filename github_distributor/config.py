"""Configuration management for GitHub File Distributor."""

import os
import getpass
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class DistributionConfig:
    """Configuration for file distribution."""
    source_owner: str
    source_repo: str
    source_file_path: str
    target_file_path: str
    filter_topics: List[str]
    commit_message: str
    exclude_repos: List[str]
    dry_run: bool
    
    @classmethod
    def from_args(cls, args):
        """Create config from parsed command line arguments."""
        source_owner, source_repo = args.source_repo.split("/")
        target_file = args.target_file or args.source_file
        
        return cls(
            source_owner=source_owner,
            source_repo=source_repo,
            source_file_path=args.source_file,
            target_file_path=target_file,
            filter_topics=args.topics or [],
            commit_message=args.message,
            exclude_repos=args.exclude or [],
            dry_run=args.dry_run
        )


class TokenManager:
    """Manages GitHub authentication token."""
    
    @staticmethod
    def get_token(provided_token: Optional[str] = None) -> str:
        """
        Get GitHub token from multiple sources in order of priority:
        1. Provided token argument
        2. GITHUB_TOKEN environment variable
        3. Interactive prompt
        """
        # Try provided token
        if provided_token:
            return provided_token.strip()
        
        # Try environment variable
        env_token = os.environ.get("GITHUB_TOKEN")
        if env_token:
            return env_token.strip()
        
        # Interactive prompt
        return TokenManager._prompt_for_token()
    
    @staticmethod
    def _prompt_for_token() -> str:
        """Prompt user for GitHub token with helpful instructions."""
        print("\n" + "="*70)
        print("GitHub Personal Access Token Required")
        print("="*70)
        print("\nTo create a token:")
        print("  1. Go to: https://github.com/settings/tokens")
        print("  2. Click 'Generate new token (classic)'")
        print("  3. Select the 'repo' scope (full control of private repositories)")
        print("  4. Click 'Generate token' and copy it")
        print("\nThe token will look like: ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n")
        
        token = getpass.getpass("Enter your GitHub token (input hidden): ").strip()
        
        if not token:
            raise ValueError("No token provided")
        
        print("\n✓ Token received\n")
        return token
    
    @staticmethod
    def validate_token_format(token: str) -> bool:
        """Basic validation of token format."""
        return token.startswith(("ghp_", "github_pat_")) and len(token) > 20
