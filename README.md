# Telemetry Export Tool

A Python-based tool for exporting telemetry data from various development platforms and AI tools. Designed for easy integration into automation scripts with support for unattended execution.

## 📚 Documentation

- **[Quick Start Guide](docs/QUICK_START.md)** - Get started in 5 minutes
- **[Configuration Examples](docs/CONFIGURATION_EXAMPLES.md)** - Real-world setup examples
- **[Usage Guide](docs/USAGE_GUIDE.md)** - Comprehensive usage documentation
- **[Rate Limits Guide](docs/RATE_LIMITS.md)** - API rate limits and optimization
- **[Project Summary](docs/PROJECT_SUMMARY.md)** - Architecture and development guide
- **[Changelog](CHANGELOG.md)** - Version history and release notes

## Features

- **Git Commits Export**: GitHub, GitLab, Azure DevOps (use any combination)
- **Pull Requests Export**: GitHub, GitLab, Azure DevOps (use any combination)
- **AI Tool Usage Export**: GitHub Copilot, Cursor, and other AI tools (all optional)
- **Code Volume Analysis**: SLOC analysis using pygount (optional)
- **Fully Modular**: Configure only the services you need
- **Multiple Export Formats**: JSON and CSV
- **Unattended Execution**: Configuration-based automation
- **Secure Credentials**: Environment variables and config files
- **Command-line Month Override**: Easy historical data exports

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Interactive Configuration

Run the configuration builder to create your config file:

```bash
python config_builder.py
```

This will guide you through setting up:
- Export format (JSON/CSV)
- Reporting period
- GitHub, GitLab, and/or Azure DevOps credentials
- AI tool configurations
- Code analysis paths

### 2. Run Export

Once configured, run the export:

```bash
# Use reporting month from config.json
python export_telemetry.py

# Override reporting month (useful for historical exports)
python export_telemetry.py --month 2025-11
python export_telemetry.py --month 2024-12
```

**Using automation scripts:**

```bash
# Windows
run_monthly_export.bat
run_monthly_export.bat --month=2025-11

# Linux/Mac
./run_monthly_export.sh
./run_monthly_export.sh --month 2025-11
```

**Priority order for reporting month:**
1. Command-line argument (`--month`)
2. Environment variable (`REPORTING_MONTH`)
3. Config file (`reporting_month` in config.json)

All data will be exported to the `exports/` directory (or your configured output directory).

## Configuration

**The tool is fully modular** - you only need to configure the services you want to use. Skip any services you don't need!

📖 **See [docs/CONFIGURATION_EXAMPLES.md](docs/CONFIGURATION_EXAMPLES.md) for detailed examples of common setups.**

### Option 1: Interactive Builder (Recommended)

```bash
python config_builder.py
```

The builder will ask about each service. Just say "n" to skip services you don't need:
- Want GitHub only? Say "y" to GitHub, "n" to everything else
- Want GitHub + Copilot? Say "y" to those two, "n" to the rest
- Want all services? Say "y" to everything

### Option 2: Manual config.json

Create a `config.json` file with only the services you need:

**Example 1: GitHub Only**
```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "github": {
    "token": "ghp_your_token_here",
    "repos": ["owner/repo1", "owner/repo2"]
  }
}
```

**Example 2: GitHub + Copilot**
```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "github": {
    "token": "ghp_your_token_here",
    "repos": ["owner/repo1"]
  },
  "copilot": {
    "report_path": "path/to/copilot_report.csv"
  }
}
```

**Example 3: All Services**
```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "github": {
    "token": "ghp_your_token_here",
    "repos": ["owner/repo1", "owner/repo2"]
  },
  "gitlab": {
    "token": "glpat-your_token_here",
    "url": "https://gitlab.com",
    "project_ids": ["12345", "67890"]
  },
  "azure_devops": {
    "token": "your_pat_here",
    "organization": "your_org",
    "project": "your_project",
    "repo_ids": ["repo-id-1", "repo-id-2"]
  },
  "copilot": {
    "report_path": "path/to/copilot_report.csv"
  },
  "cursor": {
    "report_path": "path/to/cursor_export.csv"
  },
  "code_analysis": {
    "paths": ["path/to/repo1", "path/to/repo2"]
  }
}
```

### Option 3: Environment Variables

Create a `.env` file (see `.env.example`):

```bash
cp .env.example .env
# Edit .env with your credentials
```

## Authentication

### GitHub
Create a Personal Access Token with `repo` scope:
- Go to Settings → Developer settings → Personal access tokens
- Generate new token with `repo` access

### GitLab
Create a Personal Access Token with `read_api` scope:
- Go to Preferences → Access Tokens
- Create token with `read_api` access

### Azure DevOps
Create a Personal Access Token with `Code (Read)` scope:
- Go to User Settings → Personal Access Tokens
- Create token with Code (Read) permission

## Output Format

All exports use consistent field names across platforms:

### Git Commits
- `platform`: Source platform (github/gitlab/azure_devops)
- `repository`: Repository identifier
- `commit_sha`: Commit hash
- `author`: Commit author name
- `author_email`: Author email
- `timestamp`: Commit timestamp (ISO 8601)
- `message`: Commit message

### Pull Requests
- `platform`: Source platform
- `repository`: Repository identifier
- `pr_id`: Pull request number/ID
- `author`: PR author
- `created_date`: Creation timestamp
- `merged_date`: Merge timestamp
- `title`: PR title
- `description`: PR description
- `labels`: Array of labels

### AI Tool Usage
- `platform`: Tool name (github_copilot/cursor)
- `user`: User identifier
- `date`: Usage date
- `active`: Active usage indicator
- Additional fields from vendor reports

### Code Volume
- `period`: Reporting month
- `path`: Analyzed path
- `total_lines_of_code`: Total SLOC
- `total_files`: Number of files
- `languages`: Breakdown by language

## Automation

For unattended execution in CI/CD or scheduled tasks:

1. Create `config.json` once using the builder
2. Add to your automation script:

```bash
#!/bin/bash
cd /path/to/telemetry-export
python export_telemetry.py
```

Or use environment variables in CI/CD:

```yaml
# Example GitHub Actions
- name: Export Telemetry
  env:
    GITHUB_TOKEN: ${{ secrets.GH_TOKEN }}
  run: python export_telemetry.py
```

## Troubleshooting

### Missing Dependencies
```bash
pip install -r requirements.txt
```

### API Rate Limits
- GitHub: 5000 requests/hour with authentication
- GitLab: 2000 requests/hour
- Azure DevOps: Varies by organization

**📖 See [RATE_LIMITS.md](RATE_LIMITS.md) for detailed guidance on handling rate limits.**

The tool now includes:
- ✅ Rate limit checking and logging
- ✅ Optimized API queries (especially for pull requests)
- ✅ Clear error messages when limits are hit
- ✅ Progress tracking

### Large Repositories
For repos with many commits/PRs, the export may take several minutes. Progress is logged to console.

## License

MIT License - See LICENSE file for details

