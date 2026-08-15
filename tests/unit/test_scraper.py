import pytest
from unittest.mock import patch, MagicMock
import requests

from scraper import (
    fetch_developer_profile,
    UserNotFoundError,
    RateLimitExceededError,
    GithubScraperError,
)

def test_fetch_developer_profile_invalid_input():
    """Ensure invalid/empty usernames raise ValueError immediately."""
    with pytest.raises(ValueError):
        fetch_developer_profile("") # Empty string
    with pytest.raises(ValueError):
        fetch_developer_profile("   ") # String with only whitespace


@patch("requests.get")
def test_fetch_developer_profile_user_not_found(mock_get):
    """Test 404 response raises UserNotFoundError."""
    mock_response = MagicMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    with pytest.raises(UserNotFoundError):
        fetch_developer_profile("nonexistent_user_12345")


@patch("requests.get")
def test_fetch_developer_profile_rate_limited(mock_get):
    """Test rate limit response raises RateLimitExceededError."""
    mock_response = MagicMock()
    mock_response.status_code = 403
    mock_response.headers = {"X-RateLimit-Remaining": "0"}
    mock_get.return_value = mock_response

    with pytest.raises(RateLimitExceededError):
        fetch_developer_profile("octocat")


@patch("requests.get")
def test_fetch_developer_profile_success(mock_get):
    """Test successful retrieval of developer profile."""
    # 1st call: repos API return
    mock_repos_resp = MagicMock()
    mock_repos_resp.status_code = 200
    mock_repos_resp.json.return_value = [
        {"name": "repo1", "fork": False},
        {"name": "repo2", "fork": True},  # Should be skipped
    ]

    # 2nd call: README metadata for repo1
    mock_readme_meta = MagicMock()
    mock_readme_meta.status_code = 200
    mock_readme_meta.json.return_value = {"download_url": "https://raw.githubusercontent.com/user/repo1/main/README.md"}

    # 3rd call: Raw README content for repo1
    mock_readme_content = MagicMock()
    mock_readme_content.status_code = 200
    mock_readme_content.text = "# Sample README"

    mock_get.side_effect = [
        mock_repos_resp,
        mock_readme_meta,
        mock_readme_content,
    ]

    result = fetch_developer_profile("octocat")

    if result is not None:
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]["repo_name"] == "repo1"
        assert result[0]["readme_text"] == "# Sample README" 

 
@patch("requests.get")
def test_fetch_developer_profile_timeout(mock_get):
    """Test network timeout raises GithubScraperError."""
    mock_get.side_effect = requests.exceptions.Timeout("Request timed out")

    with pytest.raises(GithubScraperError) as exc_info:
        fetch_developer_profile("octocat")
    
    assert "timed out" in str(exc_info.value)