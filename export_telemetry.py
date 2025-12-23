#!/usr/bin/env python3
"""
Main telemetry export script.
Runs all configured exporters and generates output files.
"""

import sys
import argparse
import os
from pathlib import Path
from utils import load_config, export_data, get_month_range, log_info, log_error
from exporters.git_commits import GitHubCommitsExporter, GitLabCommitsExporter, AzureDevOpsCommitsExporter
from exporters.pull_requests import GitHubPullRequestsExporter, GitLabPullRequestsExporter, AzureDevOpsPullRequestsExporter
from exporters.ai_usage import CopilotUsageExporter, CursorUsageExporter
from exporters.code_volume import CodeVolumeAnalyzer


def main():
    """Main execution function."""
    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description='Export telemetry data for a specific reporting period',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python export_telemetry.py                    # Use reporting_month from config.json
  python export_telemetry.py --month 2025-11    # Override to November 2025
  python export_telemetry.py --month 2024-12    # Override to December 2024
        """
    )
    parser.add_argument(
        '--month',
        type=str,
        help='Override reporting month (format: YYYY-MM, e.g., 2025-11)'
    )
    args = parser.parse_args()

    print("=" * 60)
    print("Telemetry Export Tool")
    print("=" * 60)
    print()

    # Load configuration
    config_path = "config.json"
    if not Path(config_path).exists():
        log_error(f"Configuration file not found: {config_path}")
        log_error("Please run 'python config_builder.py' first to create configuration.")
        sys.exit(1)

    try:
        config = load_config(config_path)
    except Exception as e:
        log_error(f"Error loading configuration: {str(e)}")
        sys.exit(1)

    # Get reporting period - priority: CLI arg > env var > config file
    reporting_month = None

    if args.month:
        reporting_month = args.month
        log_info(f"Using reporting month from command-line argument: {reporting_month}")
    elif os.environ.get("REPORTING_MONTH"):
        reporting_month = os.environ.get("REPORTING_MONTH")
        log_info(f"Using reporting month from environment variable: {reporting_month}")
    else:
        reporting_month = config.get("reporting_month")
        if reporting_month:
            log_info(f"Using reporting month from config file: {reporting_month}")

    if not reporting_month:
        log_error("reporting_month not specified in configuration, environment, or command-line")
        log_error("Use --month YYYY-MM or set REPORTING_MONTH environment variable")
        sys.exit(1)

    # Validate format (basic check)
    if len(reporting_month) != 7 or reporting_month[4] != '-':
        log_error(f"Invalid reporting month format: {reporting_month}")
        log_error("Expected format: YYYY-MM (e.g., 2025-11)")
        sys.exit(1)
    
    since, until = get_month_range(reporting_month)
    log_info(f"Reporting period: {reporting_month} ({since} to {until})")
    
    export_format = config.get("export_format", "json")
    output_dir = config.get("output_dir", "exports")
    
    # Export Git Commits
    all_commits = []
    
    if "github" in config:
        log_info("Exporting GitHub commits...")
        try:
            exporter = GitHubCommitsExporter(config["github"]["token"])
            commits = exporter.export_commits(config["github"]["repos"], since, until)
            all_commits.extend(commits)
        except Exception as e:
            log_error(f"GitHub commits export failed: {str(e)}")
    
    if "gitlab" in config:
        log_info("Exporting GitLab commits...")
        try:
            exporter = GitLabCommitsExporter(
                config["gitlab"]["token"],
                config["gitlab"].get("url", "https://gitlab.com")
            )
            commits = exporter.export_commits(config["gitlab"]["project_ids"], since, until)
            all_commits.extend(commits)
        except Exception as e:
            log_error(f"GitLab commits export failed: {str(e)}")
    
    if "azure_devops" in config:
        log_info("Exporting Azure DevOps commits...")
        try:
            exporter = AzureDevOpsCommitsExporter(
                config["azure_devops"]["token"],
                config["azure_devops"]["organization"],
                config["azure_devops"]["project"]
            )
            commits = exporter.export_commits(config["azure_devops"]["repo_ids"], since, until)
            all_commits.extend(commits)
        except Exception as e:
            log_error(f"Azure DevOps commits export failed: {str(e)}")
    
    if all_commits:
        export_data(all_commits, f"git_commits_{reporting_month}", export_format, output_dir)
    
    # Export Pull Requests
    all_prs = []
    
    if "github" in config:
        log_info("Exporting GitHub pull requests...")
        try:
            exporter = GitHubPullRequestsExporter(config["github"]["token"])
            prs = exporter.export_pull_requests(config["github"]["repos"], since, until)
            all_prs.extend(prs)
        except Exception as e:
            log_error(f"GitHub pull requests export failed: {str(e)}")
    
    if "gitlab" in config:
        log_info("Exporting GitLab merge requests...")
        try:
            exporter = GitLabPullRequestsExporter(
                config["gitlab"]["token"],
                config["gitlab"].get("url", "https://gitlab.com")
            )
            prs = exporter.export_pull_requests(config["gitlab"]["project_ids"], since, until)
            all_prs.extend(prs)
        except Exception as e:
            log_error(f"GitLab merge requests export failed: {str(e)}")
    
    if "azure_devops" in config:
        log_info("Exporting Azure DevOps pull requests...")
        try:
            exporter = AzureDevOpsPullRequestsExporter(
                config["azure_devops"]["token"],
                config["azure_devops"]["organization"],
                config["azure_devops"]["project"]
            )
            prs = exporter.export_pull_requests(config["azure_devops"]["repo_ids"], since, until)
            all_prs.extend(prs)
        except Exception as e:
            log_error(f"Azure DevOps pull requests export failed: {str(e)}")
    
    if all_prs:
        export_data(all_prs, f"pull_requests_{reporting_month}", export_format, output_dir)
    
    # Export AI Tool Usage
    all_ai_usage = []
    
    if "copilot" in config and config["copilot"].get("report_path"):
        log_info("Exporting GitHub Copilot usage...")
        try:
            exporter = CopilotUsageExporter()
            usage = exporter.export_usage(config["copilot"]["report_path"])
            all_ai_usage.extend(usage)
        except Exception as e:
            log_error(f"Copilot usage export failed: {str(e)}")
    
    if "cursor" in config:
        log_info("Exporting Cursor usage...")
        try:
            exporter = CursorUsageExporter()
            usage = exporter.export_usage(
                report_path=config["cursor"].get("report_path"),
                api_key=config["cursor"].get("api_key"),
                team_id=config["cursor"].get("team_id")
            )
            all_ai_usage.extend(usage)
        except Exception as e:
            log_error(f"Cursor usage export failed: {str(e)}")

    if all_ai_usage:
        export_data(all_ai_usage, f"ai_tool_usage_{reporting_month}", export_format, output_dir)

    # Export Code Volume
    if "code_analysis" in config and config["code_analysis"].get("paths"):
        log_info("Analyzing code volume...")
        try:
            analyzer = CodeVolumeAnalyzer()
            volume_data = analyzer.analyze_paths(
                config["code_analysis"]["paths"],
                reporting_month
            )
            if volume_data:
                export_data(volume_data, f"code_volume_{reporting_month}", export_format, output_dir)
        except Exception as e:
            log_error(f"Code volume analysis failed: {str(e)}")

    print()
    print("=" * 60)
    log_info("Telemetry export completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()

