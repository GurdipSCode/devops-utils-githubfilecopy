"""Service for distributing files across repositories."""

from typing import List, Dict
from .github_client import GitHubClient, Repository
from .config import DistributionConfig


class FileDistributor:
    """Handles the distribution of files across repositories."""
    
    def __init__(self, client: GitHubClient):
        self.client = client
        self.stats = {
            "success": 0,
            "failed": 0,
            "skipped": 0
        }
    
    def distribute(self, config: DistributionConfig) -> Dict[str, int]:
        """
        Main method to distribute file according to configuration.
        Returns statistics dictionary.
        """
        self._reset_stats()
        
        # Step 1: Fetch source file
        print(f"📥 Fetching file from {config.source_owner}/{config.source_repo}...")
        content, _ = self.client.get_file_content(
            config.source_owner,
            config.source_repo,
            config.source_file_path
        )
        
        if not content:
            raise ValueError(f"Could not fetch source file: {config.source_file_path}")
        
        print(f"   ✓ Retrieved {len(content)} bytes\n")
        
        # Step 2: Get target repositories
        print("🔍 Finding target repositories...")
        target_repos = self._get_target_repositories(config)
        
        if not target_repos:
            print("   ⚠ No target repositories found matching criteria\n")
            return self.stats
        
        print(f"   ✓ Found {len(target_repos)} target repositories\n")
        
        # Step 3: Display targets
        self._display_targets(target_repos, config)
        
        # Step 4: Distribute (or dry-run)
        if config.dry_run:
            print("\n🔍 DRY RUN - No changes will be made\n")
            self.stats["skipped"] = len(target_repos)
        else:
            print(f"\n🚀 Distributing file to {len(target_repos)} repositories...\n")
            self._distribute_to_repositories(target_repos, content, config)
        
        # Step 5: Summary
        self._print_summary()
        
        return self.stats
    
    def _get_target_repositories(self, config: DistributionConfig) -> List[Repository]:
        """Get and filter target repositories."""
        all_repos = self.client.list_user_repositories()
        
        # Filter by topics
        filtered_repos = [
            repo for repo in all_repos
            if repo.matches_topics(config.filter_topics)
        ]
        
        # Exclude source repo and specified repos
        source_full_name = f"{config.source_owner}/{config.source_repo}"
        target_repos = [
            repo for repo in filtered_repos
            if repo.full_name != source_full_name
            and repo.name not in config.exclude_repos
        ]
        
        return target_repos
    
    def _display_targets(self, repos: List[Repository], config: DistributionConfig):
        """Display target repositories with their topics."""
        print("Target repositories:")
        for repo in repos:
            topics_str = ", ".join(repo.topics) if repo.topics else "no topics"
            print(f"   • {repo.full_name} ({topics_str})")
        
        if config.filter_topics:
            print(f"\nFiltered by topics: {', '.join(config.filter_topics)}")
        if config.exclude_repos:
            print(f"Excluded repos: {', '.join(config.exclude_repos)}")
    
    def _distribute_to_repositories(
        self,
        repos: List[Repository],
        content: str,
        config: DistributionConfig
    ):
        """Distribute file to all target repositories."""
        for i, repo in enumerate(repos, 1):
            print(f"   [{i}/{len(repos)}] {repo.full_name}...", end=" ", flush=True)
            
            success, error = self.client.create_or_update_file(
                repo.owner,
                repo.name,
                config.target_file_path,
                content,
                config.commit_message,
                repo.default_branch
            )
            
            if success:
                print("✓")
                self.stats["success"] += 1
            else:
                print(f"✗ ({error})")
                self.stats["failed"] += 1
    
    def _print_summary(self):
        """Print distribution summary."""
        print("\n" + "="*70)
        print("Distribution Summary")
        print("="*70)
        print(f"   ✓ Success: {self.stats['success']}")
        print(f"   ✗ Failed:  {self.stats['failed']}")
        print(f"   ○ Skipped: {self.stats['skipped']}")
        print("="*70 + "\n")
    
    def _reset_stats(self):
        """Reset statistics counters."""
        self.stats = {"success": 0, "failed": 0, "skipped": 0}
