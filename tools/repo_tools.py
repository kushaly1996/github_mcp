from clients.github_client import github_get

def list_repositories(username: str):
    """List GitHub repositories for a user"""

    endpoint = f"/users/{username}/repos"
    data = github_get(endpoint)

    repos = []

    for repo in data:
        repos.append({
            "name": repo["name"],
            "private": repo["private"],
            "url": repo["html_url"]
        })

    return {"repositories": repos}