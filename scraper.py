import requests
from typing import List
from pydantic import BaseModel

# define a pydantic model for the developer profile
class DeveloperProfile(BaseModel):
    primary_focus: str
    core_languages: List[str]
    frameworks_and_tools: List[str]
    key_strengths: List[str]
    documentation_quality: str


def fetch_developer_profile(github_username: str) -> DeveloperProfile | None:
    """rudimentary function to fetch dev profile data from gitHub api, returns pydantic model or none if error."""

    # sorted by most recently updated, non forked, [must be public repo]
    url = f"https://api.github.com/users/{github_username}/repos?type=owner&sort=updated&direction=desc"

    try:
        response = requests.get(url).json()
        response.raise_for_status()  # raise an exception for HTTP errors

        # extract relevant data from the response
        repos = response.json()
        

    except requests.RequestException as e:
        print(f"Error fetching developer profile for {github_username}: {e}")
        return None
    
    return None
    

# run the app lol
if __name__ == "__main__":
    github_username = "jzndry" 
    fetch_developer_profile(github_username)
