"""
PM Context MCP Server
Exposes PM workflow tools to Claude via the Model Context Protocol.
Uses synthetic fixture data by default — no API keys required.
"""

import sys
from pathlib import Path

# Ensure the project root is on sys.path regardless of where the process
# was launched from (Claude Desktop doesn't reliably set the CWD).
sys.path.insert(0, str(Path(__file__).parent))

from mcp.server.fastmcp import FastMCP
from tools.sprints import get_current_sprint, get_velocity
from tools.issues import get_my_issues, get_blockers, search_issues
from tools.roadmap import get_roadmap, get_team_workload

mcp = FastMCP("pm-context")


@mcp.tool()
def get_current_sprint_tool() -> dict:
    """
    Get the active sprint: issues breakdown, completion percentage,
    in-progress work, blockers, and days remaining.
    """
    return get_current_sprint()


@mcp.tool()
def get_my_issues_tool(assignee_name: str) -> dict:
    """
    Get all issues assigned to a team member, sorted by priority.
    Use the person's full name (e.g. 'Priya Sharma').
    """
    return get_my_issues(assignee_name)


@mcp.tool()
def get_blockers_tool() -> dict:
    """
    Get all issues currently flagged as blocked, including the blocking reason
    and the assignee responsible for resolving them.
    """
    return get_blockers()


@mcp.tool()
def search_issues_tool(query: str) -> dict:
    """
    Search for issues by keyword. Matches against issue title and description.
    Returns matching issues with status, priority, and assignee.
    """
    return search_issues(query)


@mcp.tool()
def get_roadmap_tool() -> dict:
    """
    Get the product roadmap: all epics with completion percentage,
    issue counts, status, and target dates.
    """
    return get_roadmap()


@mcp.tool()
def get_team_workload_tool(team: str = "", sprint_id: str = "") -> dict:
    """
    Get issue count per team member, with breakdown by status.
    Optionally filter by team name (e.g. 'Growth', 'Core') or sprint ID.
    Defaults to the active sprint if no filters are provided.
    """
    return get_team_workload(
        team=team if team else None,
        sprint_id=sprint_id if sprint_id else None,
    )


@mcp.tool()
def get_velocity_tool() -> dict:
    """
    Get sprint-over-sprint velocity: planned vs completed story points
    for all past sprints, plus average completion rate.
    """
    return get_velocity()


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
