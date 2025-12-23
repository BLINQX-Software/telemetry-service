# Changelog

All notable changes to the Telemetry Export Tool will be documented in this file.

## [1.0.2] - 2025-12-23

### Fixed
- **Major performance improvement**: Optimized GitHub pull requests fetching to use Search API
  - Previously: Fetched ALL closed PRs and checked each one (very slow, many API calls)
  - Now: Uses targeted search query to fetch only merged PRs in date range (much faster)
- Added rate limit checking and logging
- Better error handling for rate limit exceptions
- Fixed issue where script would hang when hitting rate limits
- **Fixed code volume analyzer**: Multiple critical fixes
  - Fixed warning: "stat: path should be string, bytes, os.PathLike or integer, not PathData"
  - Now properly extracts string path from PathData objects
  - Fixed: "type object 'SourceAnalysis' has no attribute 'State'"
  - Fixed: State comparison now handles both string and enum types (SourceState.analyzed vs 'analyzed')
  - Fixed: "SourceScanner.__init__() got an unexpected keyword argument 'name_to_skip_regexes'"
  - Implemented manual directory filtering (compatible with all pygount versions)
  - Fixed: Files were being analyzed but not counted due to enum vs string comparison
- **Fixed GitHub commits date handling**
  - Fixed error: "Error fetching commits from repo: 2025-12-01T00:00:00Z"
  - GitHub API requires datetime objects, not ISO 8601 strings
  - Now properly converts ISO 8601 strings to datetime objects

### Added
- **Command-line month override**: Easy reporting month override via CLI
  - `python export_telemetry.py --month 2025-11` to override reporting month
  - `run_monthly_export.bat --month=2025-11` (Windows)
  - `./run_monthly_export.sh --month 2025-11` (Linux/Mac)
  - Priority: CLI argument > environment variable > config file
  - Validates month format (YYYY-MM)
- **Security check script**: `check_secrets.py` to detect potential secrets before committing
  - Scans all source files for common secret patterns (API keys, tokens, passwords)
  - Validates .gitignore configuration
  - Ignores safe placeholders in example files
  - Run before `git add` to ensure no secrets are accidentally committed
- **Documentation organization**: Moved detailed docs to `docs/` folder
  - Created `docs/` folder with README
  - Organized documentation: Quick Start, Configuration Examples, Usage Guide, Rate Limits, Project Summary
  - Updated main README with documentation links
  - Keeps README.md and CHANGELOG.md in root for visibility
- Rate limit status logging before exports start
- Warning messages when rate limits are low
- Detailed error messages showing when rate limits reset
- `RATE_LIMITS.md` - Comprehensive guide on handling API rate limits
- Progress counters for commits and PRs
- **Code volume exclusions**: Smart directory filtering (FIXED v2)
  - Automatically skips: `node_modules`, `.git`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.tox`, `htmlcov`
  - Only checks **relative path** from analysis directory (not absolute path)
  - Won't skip files just because parent folders have certain names
  - Significantly faster analysis and more accurate results
  - Manual filtering (compatible with all pygount versions)
- **Better code volume logging with debug info**
  - Shows detailed analysis summary (files analyzed, skipped, with code, etc.)
  - Shows sample files analyzed and skipped
  - Shows top 3 languages with line counts
  - Warns when no source files are found
  - Helps diagnose issues with file detection

### Changed
- Pull requests now use `search_issues()` API with date-filtered queries
- Improved logging to show actual counts instead of consuming iterators
- Better exception handling with specific rate limit error messages

## [1.0.1] - 2025-12-23

### Fixed
- Updated GitHub authentication to use the new `Auth.Token()` API instead of deprecated `login_or_token` parameter
- Fixed deprecation warnings in PyGithub library usage
- Updated files:
  - `exporters/git_commits.py`
  - `exporters/pull_requests.py`
  - `test_setup.py`

### Changed
- Now using `from github import Github, Auth` and `auth = Auth.Token(token)` pattern
- Maintains backward compatibility with existing configurations

## [1.0.0] - 2025-12-23

### Added
- Initial release of Telemetry Export Tool
- Support for GitHub, GitLab, and Azure DevOps
- Git commits export functionality
- Pull requests export functionality
- AI tool usage export (GitHub Copilot, Cursor)
- Code volume analysis using pygount
- Interactive configuration builder
- Setup verification script
- JSON and CSV export formats
- Automation scripts for Linux/Mac and Windows
- Comprehensive documentation
- Modular architecture - use any combination of services

