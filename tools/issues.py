from . import load_data

PRIORITY_ORDER = {"high": 0, "medium": 1, "low": 2}


def get_my_issues(assignee_name: str) -> dict:
    """Return all issues assigned to a given user, sorted by priority."""
    data = load_data()

    member = next(
        (m for m in data["team_members"] if m["name"].lower() == assignee_name.lower()),
        None,
    )
    if not member:
        names = [m["name"] for m in data["team_members"]]
        return {"error": f"Team member '{assignee_name}' not found. Known members: {names}"}

    issues = [i for i in data["issues"] if i["assignee_id"] == member["id"]]
    issues.sort(key=lambda i: (PRIORITY_ORDER.get(i["priority"], 9), i["id"]))

    return {
        "assignee": member["name"],
        "role": member["role"],
        "total": len(issues),
        "issues": [
            {
                "id": i["id"],
                "title": i["title"],
                "status": i["status"],
                "priority": i["priority"],
                "project": next(
                    (p["name"] for p in data["projects"] if p["id"] == i["project_id"]), "Unknown"
                ),
                "blocked": i["blocked"],
                "blocking_reason": i["blocking_reason"] if i["blocked"] else None,
            }
            for i in issues
        ],
    }


def get_blockers() -> dict:
    """Return all issues currently flagged as blocked, with blocking reasons."""
    data = load_data()

    blockers = [i for i in data["issues"] if i["blocked"]]
    member_map = {m["id"]: m["name"] for m in data["team_members"]}
    project_map = {p["id"]: p["name"] for p in data["projects"]}

    return {
        "total_blockers": len(blockers),
        "blockers": [
            {
                "id": i["id"],
                "title": i["title"],
                "priority": i["priority"],
                "status": i["status"],
                "assignee": member_map.get(i["assignee_id"], "Unassigned"),
                "project": project_map.get(i["project_id"], "Unknown"),
                "blocking_reason": i["blocking_reason"],
            }
            for i in blockers
        ],
    }


def search_issues(query: str) -> dict:
    """Search issues by keyword across title and description."""
    data = load_data()

    q = query.lower()
    matches = [
        i for i in data["issues"]
        if q in i["title"].lower() or q in i["description"].lower()
    ]

    member_map = {m["id"]: m["name"] for m in data["team_members"]}
    project_map = {p["id"]: p["name"] for p in data["projects"]}

    return {
        "query": query,
        "total_matches": len(matches),
        "issues": [
            {
                "id": i["id"],
                "title": i["title"],
                "status": i["status"],
                "priority": i["priority"],
                "assignee": member_map.get(i["assignee_id"], "Unassigned"),
                "project": project_map.get(i["project_id"], "Unknown"),
                "labels": i["labels"],
            }
            for i in matches
        ],
    }
