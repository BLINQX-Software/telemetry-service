# Configuration Examples

The Telemetry Export Tool is **fully modular**. You can configure any combination of services you need.

## How It Works

Each service is **completely optional**. The tool only exports data from services you configure:

- ✅ **Include a service**: Add its configuration block to `config.json`
- ❌ **Skip a service**: Simply don't include it in `config.json`

## Common Configurations

### 1. GitHub Only (Most Common)

Perfect if you only use GitHub for version control.

```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "github": {
    "token": "ghp_your_github_token",
    "repos": [
      "myorg/backend",
      "myorg/frontend",
      "myorg/mobile-app"
    ]
  }
}
```

**Exports:**
- ✓ GitHub commits
- ✓ GitHub pull requests
- ✗ No GitLab data
- ✗ No Azure DevOps data
- ✗ No AI usage data

---

### 2. GitHub + AI Tools

Track both code changes and AI tool adoption.

```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "github": {
    "token": "ghp_your_github_token",
    "repos": ["myorg/repo1", "myorg/repo2"]
  },
  "copilot": {
    "report_path": "downloads/copilot_activity_2025-12.csv"
  },
  "cursor": {
    "report_path": "downloads/cursor_usage_2025-12.csv"
  }
}
```

**Exports:**
- ✓ GitHub commits
- ✓ GitHub pull requests
- ✓ Copilot usage
- ✓ Cursor usage
- ✗ No GitLab/Azure DevOps

---

### 3. Multi-Platform (GitHub + GitLab)

For organizations using multiple version control platforms.

```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "github": {
    "token": "ghp_your_github_token",
    "repos": ["myorg/repo1"]
  },
  "gitlab": {
    "token": "glpat-your_gitlab_token",
    "url": "https://gitlab.com",
    "project_ids": ["12345", "67890"]
  }
}
```

**Exports:**
- ✓ GitHub commits & PRs
- ✓ GitLab commits & merge requests
- ✗ No Azure DevOps
- ✗ No AI usage

---

### 4. Azure DevOps Only

For teams exclusively on Azure DevOps.

```json
{
  "export_format": "csv",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "azure_devops": {
    "token": "your_azure_pat",
    "organization": "mycompany",
    "project": "MainProject",
    "repo_ids": ["repo-guid-1", "repo-guid-2"]
  }
}
```

**Exports:**
- ✓ Azure DevOps commits
- ✓ Azure DevOps pull requests
- ✗ No GitHub/GitLab
- ✗ No AI usage

---

### 5. Code Analysis Only

Just analyze local code volume without any platform exports.

```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "code_analysis": {
    "paths": [
      "C:/Projects/repo1",
      "C:/Projects/repo2",
      "/home/user/projects/repo3"
    ]
  }
}
```

**Exports:**
- ✓ Code volume analysis (SLOC)
- ✗ No platform data
- ✗ No AI usage

---

### 6. Everything (Full Telemetry)

Maximum visibility across all platforms and tools.

```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "github": {
    "token": "ghp_token",
    "repos": ["org/repo1", "org/repo2"]
  },
  "gitlab": {
    "token": "glpat-token",
    "url": "https://gitlab.com",
    "project_ids": ["12345"]
  },
  "azure_devops": {
    "token": "azure_pat",
    "organization": "myorg",
    "project": "MyProject",
    "repo_ids": ["repo-id"]
  },
  "copilot": {
    "report_path": "copilot_report.csv"
  },
  "cursor": {
    "report_path": "cursor_export.csv"
  },
  "code_analysis": {
    "paths": ["C:/Projects/main-repo"]
  }
}
```

**Exports:**
- ✓ All GitHub data
- ✓ All GitLab data
- ✓ All Azure DevOps data
- ✓ All AI tool usage
- ✓ Code volume analysis

---

## Interactive Configuration

The easiest way to create your config is using the interactive builder:

```bash
python config_builder.py
```

**Example session:**

```
--- GitHub Configuration ---
Configure GitHub? (y/n) [n]: y
GitHub Personal Access Token: ghp_xxxxx
GitHub repositories (owner/repo format, comma-separated): myorg/repo1,myorg/repo2

--- GitLab Configuration ---
Configure GitLab? (y/n) [n]: n    ← Skip GitLab

--- Azure DevOps Configuration ---
Configure Azure DevOps? (y/n) [n]: n    ← Skip Azure

--- AI Tool Usage Configuration ---
Configure GitHub Copilot? (y/n) [n]: y
Path to Copilot activity report CSV: downloads/copilot.csv

Configure Cursor? (y/n) [n]: n    ← Skip Cursor

--- Code Volume Analysis ---
Configure code volume analysis? (y/n) [n]: n    ← Skip code analysis

✓ Configuration saved to config.json
```

**Result:** GitHub + Copilot only!

---

## Changing Configuration

You can change your configuration anytime:

1. **Re-run the builder**: `python config_builder.py`
2. **Edit config.json manually**: Add/remove service blocks
3. **Use different configs**: Create `config-github-only.json`, `config-full.json`, etc.

---

## Tips

- **Start small**: Begin with just one service (e.g., GitHub only)
- **Add incrementally**: Add more services as needed
- **Test first**: Use `python test_setup.py` to verify connectivity
- **Multiple configs**: Keep different configs for different use cases

