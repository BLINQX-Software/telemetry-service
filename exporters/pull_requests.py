"""Pull requests exporter for GitHub, GitLab, and Azure DevOps."""

from typing import List, Dict, Any
from github import Github, Auth, RateLimitExceededException
import gitlab
from azure.devops.connection import Connection
from msrest.authentication import BasicAuthentication
from utils import log_info, log_error, log_warning


class GitHubPullRequestsExporter:
    """Export pull requests from GitHub repositories."""

    def __init__(self, token: str):
        auth = Auth.Token(token)
        self.client = Github(auth=auth)

    def _check_rate_limit(self):
        """Check and log GitHub API rate limit status."""
        try:
            rate_limit = self.client.get_rate_limit()
            core = rate_limit.core
            search = rate_limit.search

            log_info(f"GitHub API Rate Limits - Core: {core.remaining}/{core.limit}, Search: {search.remaining}/{search.limit}")

            if core.remaining < 100:
                log_warning(f"Low API rate limit: {core.remaining} requests remaining. Resets at {core.reset}")
            if search.remaining < 10:
                log_warning(f"Low search API rate limit: {search.remaining} requests remaining. Resets at {search.reset}")
        except Exception as e:
            log_warning(f"Could not check rate limit: {str(e)}")
        
    def export_pull_requests(self, repos: List[str], since: str, until: str) -> List[Dict[str, Any]]:
        """
        Export merged pull requests from GitHub repositories.

        Args:
            repos: List of repository names in 'owner/repo' format
            since: Start date in ISO 8601 format
            until: End date in ISO 8601 format

        Returns:
            List of pull request records
        """
        all_prs = []

        # Check rate limit before starting
        self._check_rate_limit()

        for repo_name in repos:
            try:
                log_info(f"Fetching GitHub pull requests from {repo_name}")

                # Convert ISO 8601 to date format for GitHub search (YYYY-MM-DD)
                since_date = since.split('T')[0]
                until_date = until.split('T')[0]

                # Use search API for efficient filtering
                # Search for merged PRs in the date range
                query = f"repo:{repo_name} is:pr is:merged merged:{since_date}..{until_date}"

                log_info(f"Search query: {query}")
                issues = self.client.search_issues(query=query)

                pr_count = 0
                for issue in issues:
                    # Get the full PR object to access all fields
                    repo = self.client.get_repo(repo_name)
                    pr = repo.get_pull(issue.number)

                    pr_data = {
                        "platform": "github",
                        "repository": repo_name,
                        "pr_id": pr.number,
                        "author": pr.user.login if pr.user else "Unknown",
                        "created_date": pr.created_at.isoformat(),
                        "merged_date": pr.merged_at.isoformat() if pr.merged_at else "",
                        "title": pr.title,
                        "description": pr.body or "",
                        "labels": [label.name for label in pr.labels],
                    }
                    all_prs.append(pr_data)
                    pr_count += 1

                log_info(f"Retrieved {pr_count} merged PRs from {repo_name}")

            except RateLimitExceededException as e:
                log_error(f"GitHub API rate limit exceeded for {repo_name}. Please wait and try again later.")
                log_error(f"Rate limit resets at: {e.headers.get('X-RateLimit-Reset', 'unknown')}")
                raise
            except Exception as e:
                log_error(f"Error fetching pull requests from {repo_name}: {str(e)}")

        return all_prs


class GitLabPullRequestsExporter:
    """Export merge requests from GitLab projects."""
    
    def __init__(self, token: str, url: str = "https://gitlab.com"):
        self.client = gitlab.Gitlab(url, private_token=token)
        
    def export_pull_requests(self, project_ids: List[str], since: str, until: str) -> List[Dict[str, Any]]:
        """
        Export merged merge requests from GitLab projects.
        
        Args:
            project_ids: List of project IDs
            since: Start date in ISO 8601 format
            until: End date in ISO 8601 format
            
        Returns:
            List of merge request records
        """
        all_mrs = []
        
        for project_id in project_ids:
            try:
                log_info(f"Fetching GitLab merge requests from project {project_id}")
                project = self.client.projects.get(project_id)
                
                # Get merged MRs
                mrs = project.mergerequests.list(
                    state='merged',
                    updated_after=since,
                    updated_before=until,
                    all=True
                )
                
                for mr in mrs:
                    mr_data = {
                        "platform": "gitlab",
                        "repository": project.path_with_namespace,
                        "pr_id": mr.iid,
                        "author": mr.author['username'] if 'author' in dir(mr) and mr.author else "Unknown",
                        "created_date": mr.created_at,
                        "merged_date": mr.merged_at if hasattr(mr, 'merged_at') else "",
                        "title": mr.title,
                        "description": mr.description or "",
                        "labels": mr.labels if hasattr(mr, 'labels') else [],
                    }
                    all_mrs.append(mr_data)
                
                log_info(f"Retrieved {len(mrs)} merged MRs from project {project_id}")
                
            except Exception as e:
                log_error(f"Error fetching merge requests from project {project_id}: {str(e)}")
        
        return all_mrs


class AzureDevOpsPullRequestsExporter:
    """Export pull requests from Azure DevOps repositories."""
    
    def __init__(self, token: str, organization: str, project: str):
        credentials = BasicAuthentication('', token)
        self.connection = Connection(base_url=f'https://dev.azure.com/{organization}', creds=credentials)
        self.git_client = self.connection.clients.get_git_client()
        self.organization = organization
        self.project = project
        
    def export_pull_requests(self, repo_ids: List[str], since: str, until: str) -> List[Dict[str, Any]]:
        """
        Export completed pull requests from Azure DevOps repositories.
        
        Args:
            repo_ids: List of repository IDs
            since: Start date in ISO 8601 format
            until: End date in ISO 8601 format
            
        Returns:
            List of pull request records
        """
        all_prs = []
        
        for repo_id in repo_ids:
            try:
                log_info(f"Fetching Azure DevOps pull requests from repository {repo_id}")
                
                search_criteria = {
                    'status': 'completed',
                    'minTime': since,
                    'maxTime': until
                }
                
                prs = self.git_client.get_pull_requests(
                    repository_id=repo_id,
                    search_criteria=search_criteria,
                    project=self.project
                )
                
                for pr in prs:
                    pr_data = {
                        "platform": "azure_devops",
                        "repository": repo_id,
                        "pr_id": pr.pull_request_id,
                        "author": pr.created_by.display_name if pr.created_by else "Unknown",
                        "created_date": pr.creation_date.isoformat() if pr.creation_date else "",
                        "merged_date": pr.closed_date.isoformat() if pr.closed_date else "",
                        "title": pr.title,
                        "description": pr.description or "",
                        "labels": [label.name for label in pr.labels] if hasattr(pr, 'labels') and pr.labels else [],
                    }
                    all_prs.append(pr_data)
                
                log_info(f"Retrieved {len(prs)} completed PRs from repository {repo_id}")
                
            except Exception as e:
                log_error(f"Error fetching pull requests from repository {repo_id}: {str(e)}")
        
        return all_prs

