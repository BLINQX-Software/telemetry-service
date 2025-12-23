# Telemetry Export Tool - Project Summary

## Overview

A comprehensive Python-based telemetry export tool designed to extract development metrics from multiple platforms and AI tools. Built for easy integration into automation scripts with support for unattended execution.

## Project Structure

```
blinqx-telemetry-export/
├── config_builder.py          # Interactive configuration wizard
├── export_telemetry.py         # Main export orchestrator
├── test_setup.py               # Setup verification script
├── utils.py                    # Shared utility functions
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore rules
├── LICENSE                     # MIT License
├── README.md                   # Main documentation
├── QUICK_START.md              # Quick start guide
├── USAGE_GUIDE.md              # Detailed usage guide
├── PROJECT_SUMMARY.md          # This file
├── run_monthly_export.sh       # Linux/Mac automation script
├── run_monthly_export.bat      # Windows automation script
└── exporters/                  # Exporter modules
    ├── __init__.py
    ├── git_commits.py          # Git commits exporter
    ├── pull_requests.py        # Pull requests exporter
    ├── ai_usage.py             # AI tool usage exporter
    └── code_volume.py          # Code volume analyzer
```

## Core Features

### 1. Multi-Platform Git Commits Export
- **GitHub**: REST API integration with pagination
- **GitLab**: Commits API with project support
- **Azure DevOps**: Git Commits API integration
- **Output**: Commit SHA, author, timestamp, message, repository

### 2. Pull Requests Export
- **GitHub**: Search API for merged PRs
- **GitLab**: Merge Requests API
- **Azure DevOps**: Pull Requests API
- **Output**: PR ID, author, dates, title, description, labels

### 3. AI Tool Usage Export
- **GitHub Copilot**: CSV report import
- **Cursor**: CSV export or API integration
- **Generic AI Tools**: Flexible CSV import
- **Output**: User, date, active status, platform-specific metrics

### 4. Code Volume Analysis
- **SLOC Analysis**: Using pygount library
- **Git Diff Analysis**: Lines added/deleted via git log
- **Language Breakdown**: Code, comments, blank lines by language
- **Output**: Total LOC, file count, language statistics

## Technical Architecture

### Configuration System
- **Interactive Builder**: `config_builder.py` for guided setup
- **JSON Config**: `config.json` for unattended execution
- **Environment Variables**: `.env` file support
- **Flexible**: Mix and match configuration methods

### Export Pipeline
1. Load configuration from `config.json`
2. Calculate date range from reporting month
3. Initialize platform-specific exporters
4. Fetch data via APIs or file imports
5. Normalize data to consistent format
6. Export to JSON or CSV

### Data Normalization
All exports use consistent field names across platforms:
- `platform`: Source identifier (github/gitlab/azure_devops)
- `repository`: Repository identifier
- `author`: User identifier
- `timestamp`/`date`: ISO 8601 format
- Platform-specific fields preserved

### Error Handling
- Graceful degradation: Failed exports don't stop other exports
- Detailed logging: Timestamps, info, warnings, errors
- Validation: Configuration and connectivity testing

## Dependencies

### Core Libraries
- `requests`: HTTP client for API calls
- `python-dotenv`: Environment variable management
- `PyGithub`: GitHub API wrapper
- `python-gitlab`: GitLab API wrapper
- `azure-devops`: Azure DevOps API wrapper
- `pygount`: Source code line counter

### Python Version
- Minimum: Python 3.8
- Recommended: Python 3.10+

## Usage Workflows

### First-Time Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Run configuration builder: `python config_builder.py`
3. Test setup: `python test_setup.py`
4. Run first export: `python export_telemetry.py`

### Regular Usage
1. Update reporting month in `config.json`
2. Run export: `python export_telemetry.py`
3. Review output in `exports/` directory

### Automated Execution
- **Linux/Mac**: Cron job with `run_monthly_export.sh`
- **Windows**: Task Scheduler with `run_monthly_export.bat`
- **CI/CD**: GitHub Actions, GitLab CI, Azure Pipelines

## Output Formats

### JSON (Default)
```json
[
  {
    "platform": "github",
    "repository": "owner/repo",
    "commit_sha": "abc123",
    "author": "John Doe",
    "timestamp": "2025-12-15T10:30:00Z",
    "message": "Fix bug"
  }
]
```

### CSV
```csv
platform,repository,commit_sha,author,timestamp,message
github,owner/repo,abc123,John Doe,2025-12-15T10:30:00Z,Fix bug
```

## Security Considerations

### Credential Management
- API tokens stored in `.env` or `config.json`
- Files excluded from version control via `.gitignore`
- No hardcoded credentials in source code

### API Permissions
- **GitHub**: `repo` scope (read access)
- **GitLab**: `read_api` scope
- **Azure DevOps**: `Code (Read)` permission

### Data Privacy
- No data aggregation or pre-processing
- Raw export as provided by platforms
- Local storage only (no cloud transmission)

## Extensibility

### Adding New Platforms
1. Create exporter class in `exporters/`
2. Implement standard export methods
3. Add configuration support in `config_builder.py`
4. Integrate in `export_telemetry.py`

### Adding New AI Tools
1. Extend `GenericAIToolExporter` in `ai_usage.py`
2. Add configuration options
3. Document CSV format requirements

### Custom Export Formats
1. Extend `export_data()` in `utils.py`
2. Add format option to configuration
3. Update documentation

## Testing

### Setup Verification
```bash
python test_setup.py
```

Tests:
- Dependency installation
- Configuration validity
- API connectivity
- Repository access

### Manual Testing
1. Configure single repository
2. Run export for recent month
3. Verify output files
4. Check data completeness

## Maintenance

### Regular Updates
- Update API tokens before expiration
- Review and update dependencies
- Test with new platform API versions

### Monitoring
- Check export logs for errors
- Validate output file sizes
- Monitor API rate limits

### Backup
- Archive exported data regularly
- Keep configuration backups
- Document custom modifications

## Future Enhancements

### Potential Features
- Real-time API for Cursor when available
- Incremental exports (delta updates)
- Data visualization dashboard
- Email notifications on completion
- Cloud storage integration (S3, Azure Blob)
- Database export option (PostgreSQL, MySQL)
- GraphQL API support for GitHub
- Webhook triggers for automation

### Performance Optimizations
- Parallel API requests
- Caching for repeated queries
- Incremental data fetching
- Compression for large exports

## License

MIT License - See LICENSE file for details

## Support

- **Documentation**: README.md, USAGE_GUIDE.md, QUICK_START.md
- **Testing**: test_setup.py for diagnostics
- **Issues**: Check error logs and console output

