# GitHub File Distributor

A well-structured Python tool to distribute files from one GitHub repository to multiple repositories, with filtering based on repository topics.

## ✨ Features

- 🎯 **Topic-based filtering** - Target only repos with specific GitHub topics
- 🔄 **Smart updates** - Creates new files or updates existing ones
- 🌿 **Branch detection** - Automatically handles `main` and `master` branches
- 🔍 **Dry-run mode** - Preview changes before applying
- 🛡️ **Safe defaults** - Interactive token prompt, excludes source repo
- 📦 **Clean architecture** - Modular, testable, and maintainable code

## 🏗️ Project Structure

```
github-file-distributor/
├── github_distributor/          # Main package
│   ├── __init__.py             # Package exports
│   ├── cli.py                  # Command-line interface
│   ├── config.py               # Configuration & token management
│   ├── github_client.py        # GitHub API client
│   └── distributor.py          # File distribution logic
├── main.py                      # Entry point
├── setup.py                     # Package installation
├── requirements.txt             # Dependencies
└── README.md                    # Documentation
```

## 📋 Prerequisites

- Python 3.7 or higher
- GitHub Personal Access Token with `repo` scope

## 🚀 Installation

### Option 1: Direct Use (Recommended)

```bash
# Clone or download the project
cd github-file-distributor

# Install dependencies
pip install -r requirements.txt

# Run directly
python main.py --source-repo owner/repo --source-file config.json
```

### Option 2: Install as Package

```bash
# Install in development mode
pip install -e .

# Now you can use the command anywhere
github-distribute --source-repo owner/repo --source-file config.json
```

### Option 3: Install from Source

```bash
pip install .

# Use the installed command
github-distribute --source-repo owner/repo --source-file config.json
```

## 🔧 Usage

### Quick Start

The tool will prompt for your GitHub token if not provided:

```bash
python main.py \
  --source-repo owner/config-repo \
  --source-file .editorconfig \
  --topics python
```

### Command Options

```bash
python main.py \
  --source-repo OWNER/REPO      # Source repository (required)
  --source-file PATH            # Source file path (required)
  --token TOKEN                 # GitHub token (or will prompt)
  --target-file PATH            # Target path (defaults to source-file)
  --topics TOPIC [TOPIC ...]    # Filter by topics (all must match)
  --exclude REPO [REPO ...]     # Exclude specific repo names
  --message "MESSAGE"           # Commit message
  --dry-run                     # Preview without making changes
```

## 📚 Examples

### Distribute GitHub Actions Workflow

```bash
python main.py \
  --source-repo myorg/templates \
  --source-file .github/workflows/ci.yml \
  --topics python \
  --message "Add standardized CI workflow" \
  --dry-run
```

### Update Config Across JavaScript Projects

```bash
python main.py \
  --source-repo myorg/config-repo \
  --source-file configs/.prettierrc \
  --target-file .prettierrc \
  --topics javascript typescript \
  --message "Update Prettier configuration"
```

### Distribute to All Repos (No Filter)

```bash
python main.py \
  --source-repo myorg/templates \
  --source-file .editorconfig \
  --exclude legacy-repo archived-project
```

### Using Environment Variable for Token

```bash
export GITHUB_TOKEN=ghp_your_token_here

python main.py \
  --source-repo owner/repo \
  --source-file LICENSE
```

## 🎯 How It Works

1. **Authentication** - Gets token (prompt/env/arg) and validates with GitHub
2. **Fetch Source** - Retrieves the specified file from source repository
3. **Find Targets** - Lists all your repos and filters by topics
4. **Preview** - Shows which repos will be updated
5. **Distribute** - Creates/updates files in each target repo (unless dry-run)
6. **Report** - Displays success/failure statistics

## 🔐 Creating a GitHub Token

1. Go to [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
2. Click "Generate new token (classic)"
3. Give it a descriptive name (e.g., "File Distributor")
4. Select the **`repo`** scope (full control of private repositories)
5. Click "Generate token" and copy it immediately

The token will look like: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

## 🐍 Programmatic Usage

You can also use this as a library in your Python code:

```python
from github_distributor import GitHubClient, FileDistributor, DistributionConfig

# Create client
client = GitHubClient(token="your_token")

# Create configuration
config = DistributionConfig(
    source_owner="myorg",
    source_repo="templates",
    source_file_path=".editorconfig",
    target_file_path=".editorconfig",
    filter_topics=["python"],
    commit_message="Add editor config",
    exclude_repos=["legacy-app"],
    dry_run=False
)

# Distribute
distributor = FileDistributor(client)
stats = distributor.distribute(config)

print(f"Success: {stats['success']}, Failed: {stats['failed']}")
```

## 🏛️ Architecture Patterns Used

### 1. **Separation of Concerns**
- `cli.py` - User interface layer
- `github_client.py` - External API communication
- `distributor.py` - Business logic
- `config.py` - Configuration management

### 2. **Dependency Injection**
- Classes receive dependencies through constructors
- Makes testing easier and components reusable

### 3. **Data Classes**
- `Repository` and `DistributionConfig` use dataclasses
- Type-safe, immutable configuration objects

### 4. **Single Responsibility Principle**
- Each class has one clear purpose
- `TokenManager` only handles token acquisition
- `GitHubClient` only handles API calls
- `FileDistributor` only handles distribution logic

### 5. **Strategy Pattern**
- Token acquisition tries multiple strategies in order
- Graceful fallback from args → env → prompt

### 6. **Error Handling**
- Returns tuples `(success, error_message)` for operations
- Exceptions for unrecoverable errors
- User-friendly error messages

## 🧪 Testing

The modular structure makes testing straightforward:

```python
# Example: Mock the GitHub client for testing
from unittest.mock import Mock
from github_distributor import FileDistributor, Repository

client = Mock()
client.list_user_repositories.return_value = [
    Repository("owner", "repo1", ["python"], "main"),
    Repository("owner", "repo2", ["javascript"], "main"),
]

distributor = FileDistributor(client)
# Test distribution logic without hitting GitHub API
```

## ⚠️ Notes

- The tool operates on repositories you have write access to
- Source repository is automatically excluded from targets
- File paths are case-sensitive
- Topics in GitHub are also called "tags" in the UI
- Branch protection rules may prevent direct commits

## 📝 License

MIT License - feel free to use and modify as needed.

## 🤝 Contributing

Contributions are welcome! The modular architecture makes it easy to:
- Add new CLI commands
- Implement additional filtering options
- Add support for other Git platforms
- Improve error handling and logging

## 🐛 Troubleshooting

### "Authentication failed"
- Check your token is valid and has `repo` scope
- Verify token hasn't expired

### "Could not fetch source file"
- Verify file path is correct (case-sensitive)
- Check file exists in the default branch

### "Permission denied"
- Ensure you have write access to target repos
- Check for branch protection rules
