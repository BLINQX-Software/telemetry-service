# Quick Start Guide

Get up and running with the Telemetry Export Tool in 5 minutes.

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- API tokens for your platforms (GitHub, GitLab, or Azure DevOps)

## Installation

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Test your setup (optional but recommended)
python test_setup.py
```

## First-Time Setup

### Option A: Interactive Setup (Easiest)

```bash
python config_builder.py
```

Follow the prompts to configure your platforms and settings.

### Option B: Manual Setup

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` with your credentials:
```
GITHUB_TOKEN=your_token_here
GITHUB_REPOS=owner/repo1,owner/repo2
EXPORT_FORMAT=json
OUTPUT_DIR=exports
REPORTING_MONTH=2025-12
```

## Run Your First Export

```bash
python export_telemetry.py
```

Your data will be exported to the `exports/` directory.

## What Gets Exported?

The tool is **fully modular** - you only configure and export from the services you need:

1. **Git Commits** - All commits from the specified month
   - ✓ GitHub (optional)
   - ✓ GitLab (optional)
   - ✓ Azure DevOps (optional)

2. **Pull Requests** - All merged PRs from the specified month
   - ✓ GitHub (optional)
   - ✓ GitLab (optional)
   - ✓ Azure DevOps (optional)

3. **AI Tool Usage** - Daily usage data (all optional)
   - ✓ GitHub Copilot (optional)
   - ✓ Cursor (optional)
   - ✓ Other AI tools (optional)

4. **Code Volume** - Lines of code analysis (optional)

**You can use any combination!** For example:
- GitHub only
- GitHub + Copilot only
- GitLab + Azure DevOps
- All services
- Any mix you need

## Output Files

After running, you'll find files like:

```
exports/
├── git_commits_2025-12.json
├── pull_requests_2025-12.json
├── ai_tool_usage_2025-12.json
└── code_volume_2025-12.json
```

## Common Commands

```bash
# Create/update configuration
python config_builder.py

# Test your setup
python test_setup.py

# Run export
python export_telemetry.py

# Automated monthly export (Linux/Mac)
./run_monthly_export.sh

# Automated monthly export (Windows)
run_monthly_export.bat
```

## Getting API Tokens

### GitHub
1. Go to https://github.com/settings/tokens
2. Generate new token (classic)
3. Select scope: `repo`
4. Copy the token

### GitLab
1. Go to https://gitlab.com/-/profile/personal_access_tokens
2. Create token with scope: `read_api`
3. Copy the token

### Azure DevOps
1. Go to https://dev.azure.com/{org}/_usersSettings/tokens
2. Create token with scope: `Code (Read)`
3. Copy the token

## Troubleshooting

**Problem:** "Module not found" error  
**Solution:** Run `pip install -r requirements.txt`

**Problem:** "Configuration file not found"  
**Solution:** Run `python config_builder.py` first

**Problem:** "Authentication failed"  
**Solution:** Check your API tokens are valid and have correct permissions

**Problem:** No data exported  
**Solution:** Verify the reporting month has activity and date range is correct

## Next Steps

- Read [USAGE_GUIDE.md](USAGE_GUIDE.md) for detailed documentation
- Set up automation with cron or Task Scheduler
- Integrate with your CI/CD pipeline

## Support

For issues or questions:
1. Check [USAGE_GUIDE.md](USAGE_GUIDE.md) for detailed help
2. Run `python test_setup.py` to diagnose issues
3. Review error messages in console output

## Security Note

⚠️ **Never commit `.env` or `config.json` files with real tokens to version control!**

Add them to `.gitignore` (already configured in this project).

