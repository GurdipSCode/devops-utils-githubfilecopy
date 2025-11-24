"""GitHub API client for file operations."""

import base64
from typing import List, Optional, Tuple
import requests
from dataclasses import dataclass


@dataclass
class Repository:
    """Represents a GitHub repository."""
    owner: str
    name: str
    topics: List[str]
    default_branch: str = "main"
    
    @property
    def full_name(self) -> str:
        """Return full repository name."""
        return f"{self.owner}/{self.name}"
    
    def matches_topics(self, required_topics: List[str]) -> bool:
        """Check if repository has all required topics."""
        if not required_topics:
            return True
        return all(topic in self.topics for topic in required_topics)


class GitHubClient:
    """Client for interacting with GitHub API."""
    
    def __init__(self, token: str):
        self.token = token
        self.base_url = "https://api.github.com"
        self.headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github.v3+json"
        }
        self._session = requests.Session()
        self._session.headers.update(self.headers)
    
    def get_file_content(self, owner: str, repo: str, file_path: str) -> Tuple[Optional[str], str]:
        """
        Get file content from repository.
        Returns: (content, branch_name)
        """
        for branch in ["main", "master"]:
            url = f"{self.base_url}/repos/{owner}/{repo}/contents/{file_path}"
            params = {"ref": branch}
            
            response = self._session.get(url, params=params)
            
            if response.status_code == 200:
                content_encoded = response.json()["content"]
                content = base64.b64decode(content_encoded).decode("utf-8")
                return content, branch
        
        return None, ""
    
    def list_user_repositories(self, username: Optional[str] = None) -> List[Repository]:
        """Get all repositories for authenticated user or specified username."""
        repos = []
        page = 1
        
        url = f"{self.base_url}/users/{username}/repos" if username else f"{self.base_url}/user/repos"
        
        while True:
            params = {"page": page, "per_page": 100, "sort": "updated"}
            response = self._session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            if not data:
                break
            
            for repo_data in data:
                repos.append(Repository(
                    owner=repo_data["owner"]["login"],
                    name=repo_data["name"],
                    topics=repo_data.get("topics", []),
                    default_branch=repo_data.get("default_branch", "main")
                ))
            
            page += 1
        
        return repos
    
    def create_or_update_file(
        self,
        owner: str,
        repo: str,
        file_path: str,
        content: str,
        message: str,
        branch: Optional[str] = None
    ) -> Tuple[bool, str]:
        """
        Create or update a file in repository.
        Returns: (success, error_message)
        """
        if not branch:
            # Detect default branch
            _, branch = self.get_file_content(owner, repo, "README.md")
            if not branch:
                branch = "main"
        
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{file_path}"
        
        # Check if file exists
        response = self._session.get(url, params={"ref": branch})
        
        # Prepare payload
        content_encoded = base64.b64encode(content.encode("utf-8")).decode("utf-8")
        payload = {
            "message": message,
            "content": content_encoded,
            "branch": branch
        }
        
        # If file exists, include SHA for update
        if response.status_code == 200:
            payload["sha"] = response.json()["sha"]
        
        # Create or update
        response = self._session.put(url, json=payload)
        
        if response.status_code in [200, 201]:
            return True, ""
        else:
            return False, f"HTTP {response.status_code}: {response.text}"
    
    def test_connection(self) -> Tuple[bool, str]:
        """Test if the token is valid and get user info."""
        response = self._session.get(f"{self.base_url}/user")
        
        if response.status_code == 200:
            user = response.json()
            return True, user.get("login", "unknown")
        else:
            return False, f"Authentication failed: {response.status_code}"
