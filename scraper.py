import requests
from typing import List, Dict
from pydantic import BaseModel

class GithubScraperError(Exception):
    """Base exception for all errors in the GitHub scraper."""
    pass

class UserNotFoundError(GithubScraperError):
    """Raised when a GitHub user is not found."""
    pass

class GithubAPIError(GithubScraperError):
    """Raised when there is an error with the GitHub API."""
    pass

class RateLimitExceededError(GithubScraperError): 
    """Raised when the GitHub API rate limit is exceeded."""
    pass

class GitHubRepository(BaseModel):
    name: str
    description: str | None
    url: str

class DeveloperProfile(BaseModel):
    username: str
    profile_url: str
    public_repos_count: int
    followers: int
    following: int
    top_repositories: List['GitHubRepository']





def fetch_developer_profile(github_username: str,
                            token: str | None = None,
                            max_repos: int = 5,
                            timeout: int = 10
                            ) -> DeveloperProfile | None:
    """
    Fetches developer profile data using GitHub API and returns a pydantic model

    Arguments:
        github_username: str - GitHub username of the developer.
        token: str | None - Optional GitHub personal access token for authenticated requests.
        max_repos: int - Maximum number of top repositories to return.
        timeout: int - Timeout for the API request in seconds.

    Returns:
    DeveloperProfile | None - A pydantic model containing the developer's profile data, or None if an error occurred.

    Raises:
        ValueError: If the GitHub username is not provided or is invalid.
        GithubScraperError: If there is an error fetching the developer profile.

    """

    if not github_username or not isinstance(github_username, str) or github_username.strip() == "":
        raise ValueError("A valid, non-empty GitHub username must be provided.")

    cleaned_username = github_username.strip()

    # sorted by most recently updated, non forked, [must be public repo]
    repos_url = f"https://api.github.com/users/{cleaned_username}/repos?type=owner&sort=updated&direction=desc"

    try:
        response = requests.get(repos_url, timeout=timeout)

        # handle different response status codes
        if response.status_code == 404:
            raise UserNotFoundError(f"GitHub user '{cleaned_username}' not found.")
        elif response.status_code == 403:
            rate_limit_remaining = response.headers.get("X-RateLimit-Remaining")
            if rate_limit_remaining == "0":
                raise RateLimitExceededError("GitHub API rate limit reached. Please try again later.")
            raise GithubAPIError(f"Access forbidden (403 error)- {response.text}")
        elif response.status_code != 200:
            raise GithubAPIError(f"Error fetching developer profile for {github_username}: {response.status_code} - {response.reason}")

        repos = response.json()


    except requests.RequestException as e:
        raise GithubScraperError(f"An error occurred while fetching developer profile for {github_username}: {str(e)}")
    return None
    

# run the app lol
if __name__ == "__main__":
    github_username = "jzndry" 
    fetch_developer_profile(github_username)
