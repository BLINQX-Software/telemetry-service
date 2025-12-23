#!/usr/bin/env python3
"""
Test script to verify setup and connectivity.
Run this before your first export to ensure everything is configured correctly.
"""

import sys
from pathlib import Path


def test_dependencies():
    """Test if all required dependencies are installed."""
    print("Testing dependencies...")
    
    required_modules = [
        ('requests', 'requests'),
        ('dotenv', 'python-dotenv'),
        ('github', 'PyGithub'),
        ('gitlab', 'python-gitlab'),
        ('azure.devops', 'azure-devops'),
        ('pygount', 'pygount'),
    ]
    
    missing = []
    for module_name, package_name in required_modules:
        try:
            __import__(module_name)
            print(f"  ✓ {package_name}")
        except ImportError:
            print(f"  ✗ {package_name} - MISSING")
            missing.append(package_name)
    
    if missing:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    
    print("✓ All dependencies installed\n")
    return True


def test_config():
    """Test if configuration file exists and is valid."""
    print("Testing configuration...")
    
    config_path = Path("config.json")
    if not config_path.exists():
        print("  ✗ config.json not found")
        print("  Run 'python config_builder.py' to create configuration")
        return False
    
    try:
        import json
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        print(f"  ✓ config.json found and valid")
        
        # Check required fields
        if "reporting_month" not in config:
            print("  ⚠ Warning: reporting_month not set")
        else:
            print(f"  ✓ Reporting month: {config['reporting_month']}")
        
        if "export_format" not in config:
            print("  ⚠ Warning: export_format not set (will default to json)")
        else:
            print(f"  ✓ Export format: {config['export_format']}")
        
        # Check platforms
        platforms = []
        if "github" in config:
            platforms.append("GitHub")
        if "gitlab" in config:
            platforms.append("GitLab")
        if "azure_devops" in config:
            platforms.append("Azure DevOps")
        
        if platforms:
            print(f"  ✓ Configured platforms: {', '.join(platforms)}")
        else:
            print("  ⚠ Warning: No platforms configured")
        
        print()
        return True
        
    except json.JSONDecodeError as e:
        print(f"  ✗ Invalid JSON in config.json: {str(e)}")
        return False
    except Exception as e:
        print(f"  ✗ Error reading config.json: {str(e)}")
        return False


def test_github_connection(config):
    """Test GitHub API connection."""
    if "github" not in config:
        return True

    print("Testing GitHub connection...")

    try:
        from github import Github, Auth

        token = config["github"]["token"]
        repos = config["github"]["repos"]

        auth = Auth.Token(token)
        client = Github(auth=auth)
        user = client.get_user()
        print(f"  ✓ Connected as: {user.login}")
        
        # Test first repo access
        if repos:
            repo_name = repos[0]
            try:
                repo = client.get_repo(repo_name)
                print(f"  ✓ Can access repository: {repo_name}")
            except Exception as e:
                print(f"  ✗ Cannot access repository {repo_name}: {str(e)}")
                return False
        
        print()
        return True
        
    except Exception as e:
        print(f"  ✗ GitHub connection failed: {str(e)}")
        print()
        return False


def test_gitlab_connection(config):
    """Test GitLab API connection."""
    if "gitlab" not in config:
        return True
    
    print("Testing GitLab connection...")
    
    try:
        import gitlab
        
        token = config["gitlab"]["token"]
        url = config["gitlab"].get("url", "https://gitlab.com")
        project_ids = config["gitlab"]["project_ids"]
        
        client = gitlab.Gitlab(url, private_token=token)
        client.auth()
        user = client.user
        print(f"  ✓ Connected as: {user.username}")
        
        # Test first project access
        if project_ids:
            project_id = project_ids[0]
            try:
                project = client.projects.get(project_id)
                print(f"  ✓ Can access project: {project.path_with_namespace}")
            except Exception as e:
                print(f"  ✗ Cannot access project {project_id}: {str(e)}")
                return False
        
        print()
        return True
        
    except Exception as e:
        print(f"  ✗ GitLab connection failed: {str(e)}")
        print()
        return False


def test_azure_connection(config):
    """Test Azure DevOps API connection."""
    if "azure_devops" not in config:
        return True
    
    print("Testing Azure DevOps connection...")
    
    try:
        from azure.devops.connection import Connection
        from msrest.authentication import BasicAuthentication
        
        token = config["azure_devops"]["token"]
        org = config["azure_devops"]["organization"]
        project = config["azure_devops"]["project"]
        
        credentials = BasicAuthentication('', token)
        connection = Connection(base_url=f'https://dev.azure.com/{org}', creds=credentials)
        
        core_client = connection.clients.get_core_client()
        projects = core_client.get_projects()
        
        print(f"  ✓ Connected to organization: {org}")
        print(f"  ✓ Can access project: {project}")
        print()
        return True
        
    except Exception as e:
        print(f"  ✗ Azure DevOps connection failed: {str(e)}")
        print()
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("Telemetry Export Tool - Setup Test")
    print("=" * 60)
    print()
    
    results = []
    
    # Test dependencies
    results.append(("Dependencies", test_dependencies()))
    
    # Test configuration
    config_ok = test_config()
    results.append(("Configuration", config_ok))
    
    if config_ok:
        import json
        with open("config.json", 'r') as f:
            config = json.load(f)
        
        # Test platform connections
        results.append(("GitHub", test_github_connection(config)))
        results.append(("GitLab", test_gitlab_connection(config)))
        results.append(("Azure DevOps", test_azure_connection(config)))
    
    # Summary
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:20} {status}")
    
    print()
    
    if all(result[1] for result in results):
        print("✓ All tests passed! You're ready to run exports.")
        print("Run: python export_telemetry.py")
        return 0
    else:
        print("✗ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

