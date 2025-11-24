# Architecture Documentation

## Design Principles

This project follows SOLID principles and clean architecture patterns for maintainability and testability.

## Component Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         CLI Layer                            │
│  • Argument parsing                                          │
│  • User interaction                                          │
│  • Error formatting                                          │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                    Configuration Layer                       │
│  • TokenManager: Multi-source token acquisition             │
│  • DistributionConfig: Type-safe configuration              │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                      Service Layer                           │
│  • FileDistributor: Business logic orchestration            │
│  • Repository filtering                                      │
│  • Progress tracking                                         │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                    Data Access Layer                         │
│  • GitHubClient: API wrapper                                │
│  • Repository: Domain model                                 │
│  • Network requests                                          │
└─────────────────────────────────────────────────────────────┘
```

## Module Responsibilities

### 1. cli.py (Presentation Layer)
**Purpose**: Handle user interaction
- Parse command-line arguments
- Display formatted output
- Handle user errors gracefully
- Control program flow

**Dependencies**: config, distributor, github_client

### 2. config.py (Configuration Layer)
**Purpose**: Manage configuration and authentication
- `TokenManager`: Acquire GitHub tokens from multiple sources
- `DistributionConfig`: Type-safe configuration dataclass
- Token validation

**Dependencies**: None (pure Python)

### 3. github_client.py (Data Access Layer)
**Purpose**: Abstract GitHub API interactions
- `GitHubClient`: REST API wrapper
- `Repository`: Domain model for repos
- Handle authentication headers
- Parse API responses

**Dependencies**: requests

### 4. distributor.py (Service Layer)
**Purpose**: Implement business logic
- `FileDistributor`: Orchestrate distribution workflow
- Repository filtering logic
- Progress tracking
- Statistics collection

**Dependencies**: github_client, config

## Data Flow

```
User Input
    │
    ▼
CLI.run()
    │
    ├─► TokenManager.get_token()
    │       └─► Returns: token string
    │
    ├─► DistributionConfig.from_args()
    │       └─► Returns: config object
    │
    ├─► GitHubClient(token)
    │       └─► Creates authenticated client
    │
    └─► FileDistributor(client)
            │
            └─► distribute(config)
                    │
                    ├─► client.get_file_content()
                    ├─► client.list_user_repositories()
                    ├─► Filter repositories
                    └─► For each repo:
                            └─► client.create_or_update_file()
```

## Design Patterns

### 1. Dependency Injection
Classes receive their dependencies through constructors:
```python
distributor = FileDistributor(client)  # Inject client
```

**Benefits**:
- Easy to test with mocks
- Loose coupling between components
- Clear dependencies

### 2. Strategy Pattern (Token Acquisition)
Multiple strategies for obtaining tokens:
```python
token = args.token or env_var or prompt_user()
```

**Benefits**:
- Flexible configuration
- Graceful fallbacks
- User-friendly defaults

### 3. Data Transfer Objects (DTOs)
Using dataclasses for type-safe data transfer:
```python
@dataclass
class DistributionConfig:
    source_owner: str
    source_repo: str
    # ... more fields
```

**Benefits**:
- Type safety
- Immutability
- Clear interfaces

### 4. Facade Pattern (GitHubClient)
Simple interface hiding complex GitHub API:
```python
client.create_or_update_file(owner, repo, path, content, message)
```

**Benefits**:
- Simple API
- Encapsulated complexity
- Easy to replace/mock

### 5. Single Responsibility Principle
Each class has one clear job:
- `TokenManager` → Token acquisition only
- `GitHubClient` → API communication only
- `FileDistributor` → Distribution logic only
- `CLI` → User interface only

## Error Handling Strategy

### 1. Return Tuples for Expected Failures
```python
success, error_msg = client.create_or_update_file(...)
if not success:
    print(f"Failed: {error_msg}")
```

### 2. Raise Exceptions for Unexpected Failures
```python
if not content:
    raise ValueError("Could not fetch source file")
```

### 3. User-Friendly Messages
```python
print("❌ Error: Could not authenticate")
print("✓ Success: File distributed to 5 repositories")
```

## Testing Strategy

### Unit Tests (Example)
```python
def test_repository_filtering():
    repos = [
        Repository("owner", "repo1", ["python", "cli"]),
        Repository("owner", "repo2", ["javascript"]),
    ]
    
    filtered = [r for r in repos if r.matches_topics(["python"])]
    assert len(filtered) == 1
```

### Integration Tests (Example)
```python
def test_file_distribution():
    client = Mock()
    client.get_file_content.return_value = ("content", "main")
    client.list_user_repositories.return_value = [...]
    
    distributor = FileDistributor(client)
    stats = distributor.distribute(config)
    
    assert stats["success"] == 5
```

## Extension Points

The architecture makes it easy to add features:

### 1. Add New CLI Commands
```python
# In cli.py
parser.add_argument("--new-feature", ...)
```

### 2. Add New Filtering Options
```python
# In distributor.py
def _filter_by_language(self, repos, language):
    return [r for r in repos if r.language == language]
```

### 3. Add Different Token Sources
```python
# In config.py
class TokenManager:
    @staticmethod
    def get_token_from_keychain():
        # Implementation
        pass
```

### 4. Support Other Git Platforms
```python
# Create new file: gitlab_client.py
class GitLabClient:
    # Same interface as GitHubClient
    pass
```

## Performance Considerations

### 1. Pagination
Lists all repositories using pagination:
```python
while True:
    response = get(url, params={"page": page, "per_page": 100})
    # Process page
    page += 1
```

### 2. Session Reuse
Uses requests.Session() for connection pooling:
```python
self._session = requests.Session()
```

### 3. Batch Operations
Processes repos sequentially but could be parallelized:
```python
# Future enhancement: Use ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=5) as executor:
    executor.map(update_repo, repos)
```

## Security Considerations

1. **Token Handling**
   - Never logs tokens
   - Uses getpass for hidden input
   - Supports environment variables

2. **Input Validation**
   - Validates repo format (owner/repo)
   - Basic token format validation
   - Tests authentication before proceeding

3. **Safe Defaults**
   - Dry-run mode available
   - Excludes source repo automatically
   - Shows preview before changes

## Future Enhancements

1. **Parallel Processing** - Use threading for faster distribution
2. **Progress Bar** - Visual feedback during distribution
3. **Logging** - Structured logging for debugging
4. **Config File** - YAML/JSON config file support
5. **Rollback** - Ability to revert changes
6. **Templates** - Support for template variables in files
7. **Batch Mode** - Distribute multiple files at once
