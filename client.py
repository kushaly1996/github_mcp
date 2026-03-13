import subprocess
import json

proc = subprocess.Popen(
    ["python", "server.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)

def send(msg):
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    return proc.stdout.readline()

# correct initialize request
initialize_request = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {
            "name": "python-mcp-client",
            "version": "1.0"
        }
    }
}

print(send(initialize_request))

tools_list = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/list",
    "params": {}
}

# print(send(tools_list))

tool_call = {
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
        "name": "list_repositories",
        "arguments": {
            "username": "kushaly1996"
        }
    }
}

# print(send(tool_call))
# printing the response from the tool call
response = json.loads(send(tool_call))

content = response["result"]["content"][0]["text"]

repos = json.loads(content)

for repo in repos["repositories"]:
    print(repo["name"], repo["url"])

failed_workflows_call = {
    "jsonrpc": "2.0",
    "id": 4,
    "method": "tools/call",
    "params": {
        "name": "get_failed_workflows",
        "arguments": {
            "repo": "test_workflows"
        }
    }
}

response_failed = json.loads(send(failed_workflows_call))

content = response_failed["result"]["content"][0]["text"]

try:
    workflows_failed = json.loads(content)
except json.JSONDecodeError:
    print("Tool returned error:")
    print(content)
    exit()

# workflows_failed = json.loads(content)

for workflow in workflows_failed["failed_workflows"]:
    print(workflow["name"], workflow["url"])

failed_runs = workflows_failed.get("failed_workflows", [])

if not failed_runs:
    print("\nNo failed workflows found.")
    exit()

run_id = failed_runs[0]["id"]

print("\nUsing run_id:", run_id)

failed_logs_call = {
    "jsonrpc": "2.0",
    "id": 5,
    "method": "tools/call",
    "params": {
        "name": "get_failed_job_logs",
        "arguments": {
            "repo": "test_workflows",
            "run_id": run_id
        }
    }
}
response = json.loads(send(failed_logs_call))

print("RAW RESPONSE:", response)

content = response["result"]["content"][0]["text"]

print("RAW CONTENT:", content)

logs_data = json.loads(content)

#hourly_report_call

# ... (all your existing imports and initialize/list logic) ...

# 1. Call the Hourly Report
hourly_report_call = {
    "jsonrpc": "2.0",
    "id": 6,
    "method": "tools/call",
    "params": {
        "name": "get_hourly_workflow_report",
        "arguments": {
            "repo": "test_workflows",
            "hours": 1
        }
    }
}

raw_response = send(hourly_report_call)
if not raw_response:
    print("Error: Server returned no data.")
    exit()

response = json.loads(raw_response)

if "error" in response:
    print(f"Server Error: {response['error']}")
    exit()

content_str = response["result"]["content"][0]["text"]

try:
    report_data = json.loads(content_str)
except json.JSONDecodeError:
    print("Error parsing tool content. Raw content was:")
    print(content_str)
    exit()

print(f"\n=== REPORT FOR {report_data.get('repository')} ({report_data.get('window')}) ===")
print(f"Total Runs Found: {report_data.get('runs_analyzed', 0)}\n")

for run in report_data.get("data", []):
    status_icon = "❌" if run["status"] == "failure" else "✅"
    print(f"{status_icon} Workflow: {run['workflow_name']} (ID: {run['run_id']})")
    
    if run["failures"]:
        for f in run["failures"]:
            print(f"   - Failed Job: {f['job']}")
            print(f"   - Failed Step: {f['step']}")
            print(f"   - Error Snippet: {f['errors']}")
    print("-" * 50)