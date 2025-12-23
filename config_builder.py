#!/usr/bin/env python3
"""
Interactive configuration builder for telemetry export tool.
Run this script to create a config.json file for unattended execution.
"""

import json
import os
from datetime import datetime
from pathlib import Path


def get_input(prompt, default=None, required=True):
    """Get user input with optional default value."""
    if default:
        prompt = f"{prompt} [{default}]"
    prompt += ": "
    
    value = input(prompt).strip()
    if not value and default:
        return default
    if not value and required:
        print("This field is required.")
        return get_input(prompt.replace(": ", "").replace(f" [{default}]", ""), default, required)
    return value


def get_list_input(prompt, required=False):
    """Get comma-separated list input."""
    value = input(f"{prompt} (comma-separated): ").strip()
    if not value:
        return [] if not required else get_list_input(prompt, required)
    return [item.strip() for item in value.split(",") if item.strip()]


def build_config():
    """Interactive configuration builder."""
    print("=" * 60)
    print("Telemetry Export Tool - Configuration Builder")
    print("=" * 60)
    print()
    
    config = {}
    
    # Export settings
    print("--- Export Settings ---")
    config["export_format"] = get_input("Export format (json/csv)", default="json")
    config["output_dir"] = get_input("Output directory", default="exports")
    
    # Reporting period
    print("\n--- Reporting Period ---")
    current_month = datetime.now().strftime("%Y-%m")
    config["reporting_month"] = get_input("Reporting month (YYYY-MM)", default=current_month)
    
    # GitHub
    print("\n--- GitHub Configuration ---")
    if get_input("Configure GitHub? (y/n)", default="n").lower() == "y":
        config["github"] = {
            "token": get_input("GitHub Personal Access Token"),
            "repos": get_list_input("GitHub repositories (owner/repo format)", required=True)
        }
    
    # GitLab
    print("\n--- GitLab Configuration ---")
    if get_input("Configure GitLab? (y/n)", default="n").lower() == "y":
        config["gitlab"] = {
            "token": get_input("GitLab Personal Access Token"),
            "url": get_input("GitLab URL", default="https://gitlab.com"),
            "project_ids": get_list_input("GitLab project IDs", required=True)
        }
    
    # Azure DevOps
    print("\n--- Azure DevOps Configuration ---")
    if get_input("Configure Azure DevOps? (y/n)", default="n").lower() == "y":
        config["azure_devops"] = {
            "token": get_input("Azure DevOps Personal Access Token"),
            "organization": get_input("Azure DevOps Organization"),
            "project": get_input("Azure DevOps Project"),
            "repo_ids": get_list_input("Repository IDs", required=True)
        }
    
    # AI Tools
    print("\n--- AI Tool Usage Configuration ---")
    if get_input("Configure GitHub Copilot? (y/n)", default="n").lower() == "y":
        config["copilot"] = {
            "report_path": get_input("Path to Copilot activity report CSV", required=False)
        }
    
    if get_input("Configure Cursor? (y/n)", default="n").lower() == "y":
        config["cursor"] = {
            "api_key": get_input("Cursor API key", required=False),
            "team_id": get_input("Cursor Team ID", required=False),
            "report_path": get_input("Path to Cursor usage export CSV", required=False)
        }
    
    # Code Volume
    print("\n--- Code Volume Analysis ---")
    if get_input("Configure code volume analysis? (y/n)", default="n").lower() == "y":
        config["code_analysis"] = {
            "paths": get_list_input("Paths to analyze", required=True)
        }
    
    # Save configuration
    config_path = Path("config.json")
    with open(config_path, "w") as f:
        json.dump(config, f, indent=2)
    
    print(f"\n✓ Configuration saved to {config_path}")
    print("\nYou can now run: python export_telemetry.py")
    
    # Create .env file option
    if get_input("\nCreate .env file from this config? (y/n)", default="n").lower() == "y":
        create_env_file(config)


def create_env_file(config):
    """Create .env file from config."""
    env_lines = []
    
    if "github" in config:
        env_lines.append(f"GITHUB_TOKEN={config['github']['token']}")
        env_lines.append(f"GITHUB_REPOS={','.join(config['github']['repos'])}")
    
    if "gitlab" in config:
        env_lines.append(f"GITLAB_TOKEN={config['gitlab']['token']}")
        env_lines.append(f"GITLAB_URL={config['gitlab']['url']}")
        env_lines.append(f"GITLAB_PROJECT_IDS={','.join(config['gitlab']['project_ids'])}")
    
    if "azure_devops" in config:
        env_lines.append(f"AZURE_DEVOPS_TOKEN={config['azure_devops']['token']}")
        env_lines.append(f"AZURE_DEVOPS_ORG={config['azure_devops']['organization']}")
        env_lines.append(f"AZURE_DEVOPS_PROJECT={config['azure_devops']['project']}")
        env_lines.append(f"AZURE_DEVOPS_REPO_IDS={','.join(config['azure_devops']['repo_ids'])}")
    
    env_lines.append(f"EXPORT_FORMAT={config['export_format']}")
    env_lines.append(f"OUTPUT_DIR={config['output_dir']}")
    env_lines.append(f"REPORTING_MONTH={config['reporting_month']}")
    
    with open(".env", "w") as f:
        f.write("\n".join(env_lines))
    
    print("✓ .env file created")


if __name__ == "__main__":
    build_config()

