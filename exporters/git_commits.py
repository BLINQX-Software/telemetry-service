"""Git commits exporter for GitHub, GitLab, and Azure DevOps."""

import requests
from typing import List, Dict, Any
from datetime import datetime
from github import Github, Auth, RateLimitExceededException
import gitlab
from azure.devops.connection import Connection
from msrest.authentication import BasicAuthentication
from utils import log_info, log_error, log_warning


class GitHubCommitsExporter:
    """Export commits from GitHub repositories."""

    def __init__(self, token: str):
        auth = Auth.Token(token)
        self.client = Github(auth=auth)

    def _check_rate_limit(self):
        """Check and log GitHub API rate limit status."""
        try:
            rate_limit = self.client.get_rate_limit()
            core = rate_limit.core

            log_info(f"GitHub API Rate Limits - Core: {core.remaining}/{core.limit}")

            if core.remaining < 100:
                log_warning(f"Low API rate limit: {core.remaining} requests remaining. Resets at {core.reset}")
        except Exception as e:
            log_warning(f"Could not check rate limit: {str(e)}")
        
    def export_commits(self, repos: List[str], since: str, until: str) -> List[Dict[str, Any]]:
        """
        Export commits from GitHub repositories.

        Args:
            repos: List of repository names in 'owner/repo' format
            since: Start date in ISO 8601 format
            until: End date in ISO 8601 format

        Returns:
            List of commit records
        """
        all_commits = []

        # Check rate limit before starting
        self._check_rate_limit()

        for repo_name in repos:
            try:
                log_info(f"Fetching GitHub commits from {repo_name}")
                repo = self.client.get_repo(repo_name)

                # Convert ISO 8601 strings to datetime objects
                since_dt = datetime.fromisoformat(since.replace('Z', '+00:00'))
                until_dt = datetime.fromisoformat(until.replace('Z', '+00:00'))

                commits = repo.get_commits(since=since_dt, until=until_dt)

                commit_count = 0
                for commit in commits:
                    commit_data = {
                        "platform": "github",
                        "repository": repo_name,
                        "commit_sha": commit.sha,
                        "author": commit.commit.author.name if commit.commit.author else "Unknown",
                        "author_email": commit.commit.author.email if commit.commit.author else "",
                        "timestamp": commit.commit.author.date.isoformat() if commit.commit.author else "",
                        "message": commit.commit.message,
                    }
                    all_commits.append(commit_data)
                    commit_count += 1

                log_info(f"Retrieved {commit_count} commits from {repo_name}")

            except RateLimitExceededException as e:
                log_error(f"GitHub API rate limit exceeded for {repo_name}. Please wait and try again later.")
                log_error(f"Rate limit resets at: {e.headers.get('X-RateLimit-Reset', 'unknown')}")
                raise
            except Exception as e:
                log_error(f"Error fetching commits from {repo_name}: {str(e)}")
        
        return all_commits


class GitLabCommitsExporter:
    """Export commits from GitLab projects."""
    
    def __init__(self, token: str, url: str = "https://gitlab.com"):
        self.client = gitlab.Gitlab(url, private_token=token)
        
    def export_commits(self, project_ids: List[str], since: str, until: str) -> List[Dict[str, Any]]:
        """
        Export commits from GitLab projects.
        
        Args:
            project_ids: List of project IDs
            since: Start date in ISO 8601 format
            until: End date in ISO 8601 format
            
        Returns:
            List of commit records
        """
        all_commits = []
        
        for project_id in project_ids:
            try:
                log_info(f"Fetching GitLab commits from project {project_id}")
                project = self.client.projects.get(project_id)
                
                commits = project.commits.list(since=since, until=until, all=True)
                
                for commit in commits:
                    commit_data = {
                        "platform": "gitlab",
                        "repository": project.path_with_namespace,
                        "commit_sha": commit.id,
                        "author": commit.author_name,
                        "author_email": commit.author_email,
                        "timestamp": commit.committed_date,
                        "message": commit.message,
                    }
                    all_commits.append(commit_data)
                
                log_info(f"Retrieved {len(commits)} commits from project {project_id}")
                
            except Exception as e:
                log_error(f"Error fetching commits from project {project_id}: {str(e)}")
        
        return all_commits


class AzureDevOpsCommitsExporter:
    """Export commits from Azure DevOps repositories."""
    
    def __init__(self, token: str, organization: str, project: str):
        credentials = BasicAuthentication('', token)
        self.connection = Connection(base_url=f'https://dev.azure.com/{organization}', creds=credentials)
        self.git_client = self.connection.clients.get_git_client()
        self.organization = organization
        self.project = project
        
    def export_commits(self, repo_ids: List[str], since: str, until: str) -> List[Dict[str, Any]]:
        """
        Export commits from Azure DevOps repositories.
        
        Args:
            repo_ids: List of repository IDs
            since: Start date in ISO 8601 format
            until: End date in ISO 8601 format
            
        Returns:
            List of commit records
        """
        all_commits = []
        
        for repo_id in repo_ids:
            try:
                log_info(f"Fetching Azure DevOps commits from repository {repo_id}")
                
                search_criteria = {
                    'fromDate': since,
                    'toDate': until
                }
                
                commits = self.git_client.get_commits(
                    repository_id=repo_id,
                    search_criteria=search_criteria,
                    project=self.project
                )
                
                for commit in commits:
                    commit_data = {
                        "platform": "azure_devops",
                        "repository": repo_id,
                        "commit_sha": commit.commit_id,
                        "author": commit.author.name if commit.author else "Unknown",
                        "author_email": commit.author.email if commit.author else "",
                        "timestamp": commit.author.date.isoformat() if commit.author else "",
                        "message": commit.comment,
                    }
                    all_commits.append(commit_data)
                
                log_info(f"Retrieved {len(commits)} commits from repository {repo_id}")
                
            except Exception as e:
                log_error(f"Error fetching commits from repository {repo_id}: {str(e)}")
        
        return all_commits

