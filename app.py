import requests
from typing import List
from pydantic import BaseModel

# Define a Pydantic model for the developer profile
class DeveloperProfile(BaseModel):
    primary_focus: str
    core_languages: List[str]
    frameworks_and_tools: List[str]
    key_strengths: List[str]
    documentation_quality: str

# Rudimentary function to fetch developer profile data from GitHub API
def fetch_developer_profile(github_username: str) -> DeveloperProfile:
    url = f"https://api.github.com/users/{github_username}"
    response = requests.get(url)
    data = response.json()
    print(data)

    return DeveloperProfile(
        primary_focus=data.get("primary_focus", ""),
        core_languages=data.get("core_languages", []),
        frameworks_and_tools=data.get("frameworks_and_tools", []),
        key_strengths=data.get("key_strengths", []),
        documentation_quality=data.get("documentation_quality", "")
    )
if __name__ == "__main__":
    github_username = "jzndry"  # Replace with the desired GitHub username
    fetch_developer_profile(github_username)
