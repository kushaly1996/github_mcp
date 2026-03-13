
import requests
import zipfile
import io
import re

from clients.github_client import github_get, headers
from config import GITHUB_OWNER


from datetime import datetime, timedelta, timezone
import re
import requests

def get_hourly_workflow_report(repo: str, hours: int = 1):
    # 1. Generate ISO 8601 timestamp for 1 hour ago
    time_threshold = (datetime.now(timezone.utc) - timedelta(hours=hours)).isoformat().replace("+00:00", "Z")
    
    # 2. Fetch all runs created after that timestamp
    endpoint = f"/repos/{GITHUB_OWNER}/{repo}/actions/runs?created=>{time_threshold}"
    data = github_get(endpoint)
    
    report = []

    for run in data.get("workflow_runs", []):
        run_summary = {
            "run_id": run["id"],
            "workflow_name": run["name"],
            "status": run["conclusion"] or run["status"],
            "url": run["html_url"],
            "failures": []
        }

        # 3. If the run failed, automatically fetch the specific job errors
        if run["conclusion"] == "failure":
            # Call your log extraction logic
            run_summary["failures"] = get_failed_job_logs(repo, run["id"])
            
        report.append(run_summary)

    return {
        "repository": repo,
        "window": f"Last {hours} hour(s)",
        "runs_analyzed": len(report),
        "data": report
    }

# Helper used by the report above
def get_failed_job_logs(repo: str, run_id: int):
    endpoint = f"/repos/{GITHUB_OWNER}/{repo}/actions/runs/{run_id}/jobs"
    data = github_get(endpoint)
    job_failures = []

    for job in data.get("jobs", []):
        if job["conclusion"] != "failure":
            continue

        log_url = f"https://api.github.com/repos/{GITHUB_OWNER}/{repo}/actions/jobs/{job['id']}/logs"
        response = requests.get(log_url, headers=headers, allow_redirects=True, timeout=10)

        clean_errors = []
        if response.status_code == 200:
            for line in response.text.splitlines():
                if any(x in line.lower() for x in ["error", "failed", "command not found", "exit code"]):
                    # Strip timestamps and internal temp paths
                    line = re.sub(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z\s*', '', line)
                    line = re.sub(r'/home/runner/work/_temp/[\w-]+\.sh: line \d+: ', '', line)
                    clean_errors.append(line.strip())

        job_failures.append({
            "job": job["name"],
            "step": next((s["name"] for s in job["steps"] if s["conclusion"] == "failure"), "Unknown"),
            "errors": clean_errors[-3:] # Last 3 relevant lines
        })
    return job_failures