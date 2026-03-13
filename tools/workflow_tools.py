from clients.github_client import github_get
from config import GITHUB_OWNER

def get_workflow_runs(repo: str):
    """Get recent GitHub workflow runs"""

    repo = repo.strip()

    endpoint = f"/repos/{GITHUB_OWNER}/{repo}/actions/runs"
    data = github_get(endpoint)

    runs = []

    for run in data["workflow_runs"][:5]:
        runs.append({
            "id": run["id"],
            "name": run["name"],
            "status": run["status"],
            "conclusion": run["conclusion"],
            "branch": run["head_branch"]
        })

    return runs