#!/usr/bin/env python3
"""
Example: Using GitHub File Distributor programmatically
"""

from github_distributor import (
    GitHubClient,
    FileDistributor,
    DistributionConfig,
    TokenManager
)

def main():
    # Get token (will prompt if not in environment)
    token = TokenManager.get_token()
    
    # Create GitHub client
    client = GitHubClient(token)
    
    # Test authentication
    success, username = client.test_connection()
    if not success:
        print(f"Authentication failed: {username}")
        return
    
    print(f"✓ Authenticated as: {username}\n")
    
    # Example 1: List all repositories with Python topic
    print("=" * 60)
    print("Example 1: Find Python repositories")
    print("=" * 60)
    
    repos = client.list_user_repositories()
    python_repos = [r for r in repos if "python" in r.topics]
    
    print(f"Found {len(python_repos)} Python repositories:")
    for repo in python_repos[:5]:  # Show first 5
        print(f"  • {repo.full_name}")
    
    # Example 2: Distribute a file (dry-run)
    print("\n" + "=" * 60)
    print("Example 2: Distribute .editorconfig (dry-run)")
    print("=" * 60 + "\n")
    
    config = DistributionConfig(
        source_owner="myorg",
        source_repo="config-templates",
        source_file_path=".editorconfig",
        target_file_path=".editorconfig",
        filter_topics=["python"],
        commit_message="Add .editorconfig from central template",
        exclude_repos=["legacy-app"],
        dry_run=True  # Set to False to actually distribute
    )
    
    distributor = FileDistributor(client)
    
    try:
        stats = distributor.distribute(config)
        print(f"\nStats: {stats}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
