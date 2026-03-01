from . import load_data


def get_roadmap() -> dict:
    """Return all epics with completion percentage and target dates."""
    data = load_data()

    result = []
    for epic in data["epics"]:
        total = epic["total_issues"]
        done = epic["completed_issues"]
        pct = round(done / total * 100) if total else 0

        project = next(
            (p for p in data["projects"] if p["id"] == epic["project_id"]), {}
        )

        result.append({
            "epic": epic["title"],
            "project": project.get("name", "Unknown"),
            "status": epic["status"],
            "completion_pct": pct,
            "issues_done": done,
            "issues_total": total,
            "target_date": epic["target_date"],
        })

    result.sort(key=lambda e: e["target_date"])
    return {"epics": result}


def get_team_workload(team: str | None = None, sprint_id: str | None = None) -> dict:
    """Return issue count per assignee, optionally filtered by team or sprint."""
    data = load_data()

    issues = list(data["issues"])

    if sprint_id:
        issues = [i for i in issues if i["sprint_id"] == sprint_id]
    elif not team:
        # Default to active sprint if no filters given
        active_sprint = next((s for s in data["sprints"] if s.get("is_active")), None)
        if active_sprint:
            issues = [i for i in issues if i["sprint_id"] == active_sprint["id"]]

    members = data["team_members"]
    if team:
        members = [m for m in members if m["team"].lower() == team.lower()]
        member_ids = {m["id"] for m in members}
        issues = [i for i in issues if i["assignee_id"] in member_ids]

    member_map = {m["id"]: m for m in data["team_members"]}

    workload: dict[str, dict] = {}
    for issue in issues:
        mid = issue["assignee_id"]
        if mid not in workload:
            member = member_map.get(mid, {})
            workload[mid] = {
                "name": member.get("name", "Unknown"),
                "team": member.get("team", "Unknown"),
                "role": member.get("role", "Unknown"),
                "total": 0,
                "by_status": {"done": 0, "in_progress": 0, "todo": 0},
            }
        workload[mid]["total"] += 1
        status = issue["status"]
        if status in workload[mid]["by_status"]:
            workload[mid]["by_status"][status] += 1

    sorted_workload = sorted(workload.values(), key=lambda w: w["total"], reverse=True)

    return {
        "filter": {"team": team, "sprint_id": sprint_id},
        "team_members": sorted_workload,
    }
