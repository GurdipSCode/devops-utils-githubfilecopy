"""Command line interface for GitHub File Distributor."""

import sys
import argparse
from typing import Optional
from .config import TokenManager, DistributionConfig
from .github_client import GitHubClient
from .distributor import FileDistributor


class CLI:
    """Command line interface handler."""
    
    def __init__(self):
        self.parser = self._create_parser()
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """Create and configure argument parser."""
        parser = argparse.ArgumentParser(
            description="Distribute files from one GitHub repo to multiple repos",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Basic usage (will prompt for token)
  %(prog)s --source-repo owner/repo --source-file .editorconfig

  # Filter by topics
  %(prog)s --source-repo owner/repo --source-file config.json --topics python

  # Dry run to preview changes
  %(prog)s --source-repo owner/repo --source-file .github/workflows/ci.yml --dry-run

  # With custom commit message
  %(prog)s --source-repo owner/repo --source-file .prettierrc --message "Update Prettier config"
            """
        )
        
        # Required arguments
        parser.add_argument(
            "--source-repo",
            required=True,
            metavar="OWNER/REPO",
            help="source repository (format: owner/repo)"
        )
        
        parser.add_argument(
            "--source-file",
            required=True,
            metavar="PATH",
            help="path to source file in repository"
        )
        
        # Optional arguments
        parser.add_argument(
            "--token",
            metavar="TOKEN",
            help="GitHub personal access token (will prompt if not provided)"
        )
        
        parser.add_argument(
            "--target-file",
            metavar="PATH",
            help="target file path (defaults to same as source-file)"
        )
        
        parser.add_argument(
            "--topics",
            nargs="+",
            metavar="TOPIC",
            help="filter repos by topics (all must match)"
        )
        
        parser.add_argument(
            "--exclude",
            nargs="+",
            metavar="REPO",
            help="repository names to exclude"
        )
        
        parser.add_argument(
            "--message",
            default="Add/update file from central config",
            metavar="MSG",
            help="commit message (default: %(default)s)"
        )
        
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="preview changes without making them"
        )
        
        return parser
    
    def run(self, args: Optional[list] = None) -> int:
        """
        Run the CLI application.
        Returns exit code (0 for success, 1 for error).
        """
        try:
            # Parse arguments
            parsed_args = self.parser.parse_args(args)
            
            # Validate source repo format
            if "/" not in parsed_args.source_repo:
                print("Error: --source-repo must be in format 'owner/repo'")
                return 1
            
            # Get GitHub token
            try:
                token = TokenManager.get_token(parsed_args.token)
            except ValueError as e:
                print(f"\nError: {e}")
                return 1
            
            # Validate token format
            if not TokenManager.validate_token_format(token):
                print("\n⚠ Warning: Token format looks unusual. Continuing anyway...\n")
            
            # Create GitHub client
            client = GitHubClient(token)
            
            # Test connection
            print("🔐 Authenticating with GitHub...")
            success, user_or_error = client.test_connection()
            if not success:
                print(f"   ✗ {user_or_error}\n")
                return 1
            
            print(f"   ✓ Authenticated as: {user_or_error}\n")
            
            # Create configuration
            config = DistributionConfig.from_args(parsed_args)
            
            # Create distributor and run
            distributor = FileDistributor(client)
            stats = distributor.distribute(config)
            
            # Return success if no failures
            return 0 if stats["failed"] == 0 else 1
            
        except KeyboardInterrupt:
            print("\n\n⚠ Interrupted by user")
            return 130
        
        except Exception as e:
            print(f"\n❌ Error: {e}")
            if "--debug" in (args or sys.argv):
                raise
            return 1


def main():
    """Entry point for the application."""
    cli = CLI()
    sys.exit(cli.run())


if __name__ == "__main__":
    main()
