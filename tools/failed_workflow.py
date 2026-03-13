from clients.github_client import github_get
from config import GITHUB_OWNER


def get_failed_workflows(repo: str):
    """Get failed GitHub workflow runs"""

    repo = repo.strip()

    endpoint = f"/repos/{GITHUB_OWNER}/{repo}/actions/runs"
    data = github_get(endpoint)

    failed_runs = []

    for run in data["workflow_runs"][:20]:
        if run["conclusion"] == "failure":
            failed_runs.append({
                "id": run["id"],
                "name": run["name"],
                "branch": run["head_branch"],
                "status": run["status"],
                "conclusion": run["conclusion"],
                "url": run["html_url"]
            })

    return {
        "repository": repo,
        "failed_workflows": failed_runs
    }