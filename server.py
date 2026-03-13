from mcp.server.fastmcp import FastMCP
from tools.workflow_logs import get_failed_job_logs
from tools.repo_tools import list_repositories
from tools.workflow_tools import get_workflow_runs
from tools.failed_workflow import get_failed_workflows
from tools.workflow_logs import get_hourly_workflow_report

mcp = FastMCP("GitHub MCP Server")

mcp.tool()(list_repositories)
mcp.tool()(get_workflow_runs)
mcp.tool()(get_failed_workflows)
mcp.tool()(get_failed_job_logs)
mcp.tool()(get_hourly_workflow_report)
if __name__ == "__main__":
    mcp.run()