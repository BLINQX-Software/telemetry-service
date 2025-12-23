# Telemetry Export Tool - Usage Guide

## Table of Contents
1. [Initial Setup](#initial-setup)
2. [Configuration Methods](#configuration-methods)
3. [Running Exports](#running-exports)
4. [Understanding Output](#understanding-output)
5. [Automation Setup](#automation-setup)
6. [Troubleshooting](#troubleshooting)

## Initial Setup

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Obtain API Tokens

#### GitHub Personal Access Token
1. Go to https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scopes: `repo` (Full control of private repositories)
4. Generate and save the token

#### GitLab Personal Access Token
1. Go to https://gitlab.com/-/profile/personal_access_tokens
2. Create token with scope: `read_api`
3. Save the token

#### Azure DevOps Personal Access Token
1. Go to https://dev.azure.com/{organization}/_usersSettings/tokens
2. Create new token with scope: `Code (Read)`
3. Save the token

## Configuration Methods

### Method 1: Interactive Configuration Builder (Recommended for First-Time Setup)

```bash
python config_builder.py
```

Follow the prompts to configure:
- Export format (json or csv)
- Output directory
- Reporting month
- Platform credentials (GitHub, GitLab, Azure DevOps)
- AI tool settings
- Code analysis paths

This creates a `config.json` file for unattended execution.

### Method 2: Manual config.json Creation

Create `config.json` with your settings:

```json
{
  "export_format": "json",
  "output_dir": "exports",
  "reporting_month": "2025-12",
  "github": {
    "token": "ghp_xxxxxxxxxxxxxxxxxxxx",
    "repos": ["myorg/repo1", "myorg/repo2"]
  }
}
```

### Method 3: Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:
```
GITHUB_TOKEN=ghp_xxxxxxxxxxxxxxxxxxxx
GITHUB_REPOS=myorg/repo1,myorg/repo2
EXPORT_FORMAT=json
OUTPUT_DIR=exports
REPORTING_MONTH=2025-12
```

## Running Exports

### Manual Execution

```bash
python export_telemetry.py
```

### Specify Different Config File

```bash
# Modify export_telemetry.py to accept command-line argument
# Or copy config.json to different name and modify the script
```

### Export Specific Month

Edit `config.json` and change `reporting_month`:

```json
{
  "reporting_month": "2025-11"
}
```

## Understanding Output

### Output Directory Structure

```
exports/
├── git_commits_2025-12.json
├── pull_requests_2025-12.json
├── ai_tool_usage_2025-12.json
└── code_volume_2025-12.json
```

### Git Commits Output

**JSON Format:**
```json
[
  {
    "platform": "github",
    "repository": "owner/repo",
    "commit_sha": "abc123...",
    "author": "John Doe",
    "author_email": "john@example.com",
    "timestamp": "2025-12-15T10:30:00Z",
    "message": "Fix bug in authentication"
  }
]
```

**CSV Format:**
```csv
platform,repository,commit_sha,author,author_email,timestamp,message
github,owner/repo,abc123...,John Doe,john@example.com,2025-12-15T10:30:00Z,Fix bug in authentication
```

### Pull Requests Output

```json
[
  {
    "platform": "github",
    "repository": "owner/repo",
    "pr_id": 123,
    "author": "johndoe",
    "created_date": "2025-12-10T09:00:00Z",
    "merged_date": "2025-12-15T14:30:00Z",
    "title": "Add new feature",
    "description": "This PR adds...",
    "labels": ["enhancement", "priority-high"]
  }
]
```

### AI Tool Usage Output

```json
[
  {
    "platform": "github_copilot",
    "user": "johndoe",
    "date": "2025-12-15",
    "active": "true"
  }
]
```

### Code Volume Output

```json
[
  {
    "period": "2025-12",
    "path": "/path/to/repo",
    "total_lines_of_code": 15420,
    "total_files": 87,
    "languages": {
      "Python": {
        "code": 8500,
        "files": 45,
        "comments": 1200,
        "blank": 800
      },
      "JavaScript": {
        "code": 6920,
        "files": 42,
        "comments": 950,
        "blank": 650
      }
    }
  }
]
```

## Automation Setup

### Linux/Mac - Cron Job

Edit crontab:
```bash
crontab -e
```

Add monthly execution (1st day of month at 2 AM):
```
0 2 1 * * cd /path/to/telemetry-export && ./run_monthly_export.sh >> /var/log/telemetry-export.log 2>&1
```

### Windows - Task Scheduler

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Monthly, 1st day, 2:00 AM
4. Action: Start a program
5. Program: `C:\path\to\run_monthly_export.bat`
6. Start in: `C:\path\to\telemetry-export`

### CI/CD - GitHub Actions

Create `.github/workflows/telemetry-export.yml`:

```yaml
name: Monthly Telemetry Export

on:
  schedule:
    - cron: '0 2 1 * *'  # 1st day of month at 2 AM UTC
  workflow_dispatch:  # Manual trigger

jobs:
  export:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run export
        env:
          GITHUB_TOKEN: ${{ secrets.TELEMETRY_GITHUB_TOKEN }}
        run: python export_telemetry.py
      
      - name: Upload artifacts
        uses: actions/upload-artifact@v3
        with:
          name: telemetry-exports
          path: exports/
```

## Troubleshooting

### Issue: "Configuration file not found"
**Solution:** Run `python config_builder.py` first to create config.json

### Issue: "Authentication failed"
**Solution:** Verify your API tokens are valid and have correct permissions

### Issue: "No commits found"
**Solution:** Check the date range - ensure commits exist in the specified month

### Issue: "Rate limit exceeded"
**Solution:** 
- Wait for rate limit to reset
- Use authenticated requests (tokens)
- Reduce number of repositories in single run

### Issue: "Module not found"
**Solution:** Install dependencies: `pip install -r requirements.txt`

### Issue: "Permission denied on .sh script"
**Solution:** Make script executable: `chmod +x run_monthly_export.sh`

## Best Practices

1. **Security**: Never commit `.env` or `config.json` with real tokens to version control
2. **Backup**: Keep exported data in secure storage
3. **Validation**: Review first export manually before automating
4. **Monitoring**: Set up alerts for failed exports in automation
5. **Retention**: Define data retention policy for exported files

