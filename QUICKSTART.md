# Quick Start Guide

## Installation

```bash
cd github-file-distributor
pip install -r requirements.txt
```

## Basic Usage

```bash
# The tool will prompt for your GitHub token
python main.py \
  --source-repo owner/config-repo \
  --source-file .editorconfig \
  --topics python \
  --dry-run
```

## Common Commands

### Preview changes (dry-run)
```bash
python main.py \
  --source-repo myorg/templates \
  --source-file .github/workflows/ci.yml \
  --topics python \
  --dry-run
```

### Actually distribute the file
```bash
python main.py \
  --source-repo myorg/templates \
  --source-file .github/workflows/ci.yml \
  --topics python
```

### Use environment variable for token
```bash
export GITHUB_TOKEN=ghp_your_token_here
python main.py --source-repo owner/repo --source-file .editorconfig
```

### Install as system command
```bash
pip install -e .
github-distribute --source-repo owner/repo --source-file config.json
```

## File Structure

```
github_distributor/
├── cli.py              # Command-line interface
├── config.py           # Token & config management
├── github_client.py    # GitHub API wrapper
└── distributor.py      # Distribution logic
```

## Programmatic Usage

```python
from github_distributor import GitHubClient, FileDistributor, DistributionConfig

client = GitHubClient(token="your_token")
config = DistributionConfig(
    source_owner="owner",
    source_repo="repo",
    source_file_path=".editorconfig",
    target_file_path=".editorconfig",
    filter_topics=["python"],
    commit_message="Add config",
    exclude_repos=[],
    dry_run=False
)

distributor = FileDistributor(client)
stats = distributor.distribute(config)
```

See `example.py` for more examples!
