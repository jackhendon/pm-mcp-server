from datetime import date
from . import load_data


def get_current_sprint() -> dict:
    """Return the active sprint with issue breakdown, completion %, blockers, and days remaining."""
    data = load_data()

    sprint = next((s for s in data["sprints"] if s.get("is_active")), None)
    if not sprint:
        return {"error": "No active sprint found"}

    sprint_issues = [i for i in data["issues"] if i["sprint_id"] == sprint["id"]]
    done = [i for i in sprint_issues if i["status"] == "done"]
    in_progress = [i for i in sprint_issues if i["status"] == "in_progress"]
    todo = [i for i in sprint_issues if i["status"] == "todo"]
    blockers = [i for i in sprint_issues if i["blocked"]]

    total = len(sprint_issues)
    completion_pct = round(len(done) / total * 100) if total else 0

    end = date.fromisoformat(sprint["end_date"])
    days_remaining = (end - date.today()).days

    member_map = {m["id"]: m["name"] for m in data["team_members"]}

    return {
        "sprint": {
            "id": sprint["id"],
            "name": sprint["name"],
            "start_date": sprint["start_date"],
            "end_date": sprint["end_date"],
            "days_remaining": max(days_remaining, 0),
        },
        "summary": {
            "total_issues": total,
            "done": len(done),
            "in_progress": len(in_progress),
            "todo": len(todo),
            "completion_pct": completion_pct,
            "blocker_count": len(blockers),
        },
        "in_progress": [
            {"id": i["id"], "title": i["title"], "assignee": member_map.get(i["assignee_id"], "Unassigned")}
            for i in in_progress
        ],
        "blockers": [
            {
                "id": i["id"],
                "title": i["title"],
                "assignee": member_map.get(i["assignee_id"], "Unassigned"),
                "blocking_reason": i["blocking_reason"],
            }
            for i in blockers
        ],
    }


def get_velocity() -> dict:
    """Return sprint-over-sprint completion rate for all completed sprints."""
    data = load_data()

    completed = [s for s in data["sprints"] if s["completed"]]
    completed.sort(key=lambda s: s["start_date"])

    sprints_data = []
    for s in completed:
        planned = s["planned_points"]
        done = s["completed_points"]
        completion_rate = round(done / planned * 100) if planned else 0
        sprints_data.append({
            "sprint": s["name"],
            "planned_points": planned,
            "completed_points": done,
            "completion_rate_pct": completion_rate,
        })

    if sprints_data:
        avg_velocity = round(
            sum(s["completed_points"] for s in sprints_data) / len(sprints_data), 1
        )
        avg_completion_rate = round(
            sum(s["completion_rate_pct"] for s in sprints_data) / len(sprints_data), 1
        )
    else:
        avg_velocity = 0
        avg_completion_rate = 0

    return {
        "sprints": sprints_data,
        "averages": {
            "avg_velocity_points": avg_velocity,
            "avg_completion_rate_pct": avg_completion_rate,
        },
    }
