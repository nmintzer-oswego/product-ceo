#!/usr/bin/env python3
"""
Goal Tracker — Read, Validate, Display, Calibrate

Read-only dashboard and validator for product-ceo goal state.
Claude writes all JSON files directly. This script only reads them,
validates structure, and renders formatted output.

Usage:
    python goal_tracker.py --state-dir state/ --action init
    python goal_tracker.py --state-dir state/ --action validate
    python goal_tracker.py --state-dir state/ --action list
    python goal_tracker.py --state-dir state/ --action show --goal goal-001
    python goal_tracker.py --state-dir state/ --action calibrate
"""

import json
import sys
import os
import argparse
from datetime import datetime
from typing import Dict, List, Tuple


VALID_GOAL_STATUSES = {"draft", "active", "paused", "completed", "abandoned"}
VALID_TASK_STATUSES = {"pending", "active", "completed", "blocked", "cut"}
VALID_PRIORITY_TIERS = {"P0", "P1", "P2", "P3"}
VALID_PROFIT_TYPES = {
    "direct_revenue", "user_acquisition", "retention",
    "cost_reduction", "strategic_positioning", "compliance"
}


def load_json(path: str) -> Tuple[dict, str]:
    """Load a JSON file. Returns (data, error_message)."""
    if not os.path.exists(path):
        return None, f"File not found: {path}"
    try:
        with open(path, "r") as f:
            return json.load(f), ""
    except json.JSONDecodeError as e:
        return None, f"Invalid JSON in {path}: {e}"


def validate_goal(goal: dict, index: int) -> List[str]:
    """Validate a single goal object. Returns list of errors."""
    errors = []
    gid = goal.get("id", f"index {index}")

    required = ["id", "title", "status", "priority_tier", "profit_signal"]
    for field in required:
        if field not in goal:
            errors.append(f"Goal '{gid}': missing required field '{field}'")

    if goal.get("status") and goal["status"] not in VALID_GOAL_STATUSES:
        errors.append(f"Goal '{gid}': invalid status '{goal['status']}'. "
                       f"Must be one of: {', '.join(sorted(VALID_GOAL_STATUSES))}")

    if goal.get("priority_tier") and goal["priority_tier"] not in VALID_PRIORITY_TIERS:
        errors.append(f"Goal '{gid}': invalid priority_tier '{goal['priority_tier']}'. "
                       f"Must be one of: {', '.join(sorted(VALID_PRIORITY_TIERS))}")

    ps = goal.get("profit_signal")
    if isinstance(ps, dict):
        if ps.get("type") and ps["type"] not in VALID_PROFIT_TYPES:
            errors.append(f"Goal '{gid}': invalid profit_signal.type '{ps['type']}'")
        conf = ps.get("confidence")
        if conf is not None and (not isinstance(conf, (int, float)) or conf < 0 or conf > 1):
            errors.append(f"Goal '{gid}': profit_signal.confidence must be 0.0-1.0")
    elif ps is not None:
        errors.append(f"Goal '{gid}': profit_signal must be an object")

    return errors


def validate_task(task: dict, index: int, goal_id: str) -> List[str]:
    """Validate a single task object. Returns list of errors."""
    errors = []
    tid = task.get("id", f"index {index}")

    required = ["id", "title", "status"]
    for field in required:
        if field not in task:
            errors.append(f"Task '{tid}' in {goal_id}: missing required field '{field}'")

    if task.get("status") and task["status"] not in VALID_TASK_STATUSES:
        errors.append(f"Task '{tid}' in {goal_id}: invalid status '{task['status']}'. "
                       f"Must be one of: {', '.join(sorted(VALID_TASK_STATUSES))}")

    ew = task.get("effort_weeks")
    if ew is not None and not isinstance(ew, (int, float)):
        errors.append(f"Task '{tid}' in {goal_id}: effort_weeks must be a number")

    return errors


def action_init(state_dir: str) -> None:
    """Create state directory structure and empty files."""
    dirs = [state_dir, os.path.join(state_dir, "goals"), os.path.join(state_dir, "reflections")]
    for d in dirs:
        os.makedirs(d, exist_ok=True)

    goals_path = os.path.join(state_dir, "goals.json")
    if not os.path.exists(goals_path):
        with open(goals_path, "w") as f:
            json.dump({
                "schema_version": "1.0",
                "project_name": "",
                "last_updated": datetime.now().isoformat(),
                "goals": []
            }, f, indent=2)
        print(f"Created {goals_path}")
    else:
        print(f"Already exists: {goals_path}")

    cal_path = os.path.join(state_dir, "calibration.json")
    if not os.path.exists(cal_path):
        with open(cal_path, "w") as f:
            json.dump({
                "schema_version": "1.0",
                "completed_goals_count": 0,
                "effort_bias": 1.0,
                "confidence_bias": 1.0,
                "notes": "No completed reflections yet. Biases default to 1.0 (no adjustment).",
                "history": []
            }, f, indent=2)
        print(f"Created {cal_path}")
    else:
        print(f"Already exists: {cal_path}")

    print(f"\nState initialized at {state_dir}/")
    print("Directories: goals/, reflections/")
    print("Files: goals.json, calibration.json")


def action_validate(state_dir: str) -> None:
    """Validate all state files and report errors."""
    all_errors = []

    goals_path = os.path.join(state_dir, "goals.json")
    data, err = load_json(goals_path)
    if err:
        all_errors.append(err)
        print(f"FAIL: {len(all_errors)} error(s) found.")
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    if data.get("schema_version") != "1.0":
        all_errors.append(f"goals.json: unexpected schema_version '{data.get('schema_version')}'")

    goals = data.get("goals", [])
    for i, goal in enumerate(goals):
        all_errors.extend(validate_goal(goal, i))

        tasks_file = goal.get("tasks_file")
        if tasks_file:
            tasks_path = os.path.join(state_dir, tasks_file)
            tdata, terr = load_json(tasks_path)
            if terr:
                all_errors.append(terr)
            elif tdata:
                for j, task in enumerate(tdata.get("subtasks", [])):
                    all_errors.extend(validate_task(task, j, goal.get("id", f"goal-{i}")))

    if all_errors:
        print(f"FAIL: {len(all_errors)} error(s) found.\n")
        for e in all_errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)
    else:
        print(f"OK: {len(goals)} goal(s) validated, no errors.")


def action_list(state_dir: str) -> None:
    """Display goal dashboard grouped by status."""
    goals_path = os.path.join(state_dir, "goals.json")
    data, err = load_json(goals_path)
    if err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)

    project = data.get("project_name", "Project")
    goals = data.get("goals", [])

    if not goals:
        print(f"# {project} — Goal Dashboard\n")
        print("No goals yet. Create one by writing to goals.json.")
        return

    # Count tasks per goal
    goal_stats = []
    for goal in goals:
        tasks_file = goal.get("tasks_file")
        total_tasks = 0
        done_tasks = 0
        if tasks_file:
            tpath = os.path.join(state_dir, tasks_file)
            tdata, _ = load_json(tpath)
            if tdata:
                subtasks = tdata.get("subtasks", [])
                total_tasks = len(subtasks)
                done_tasks = sum(1 for t in subtasks if t.get("status") in ("completed", "cut"))
        goal_stats.append((goal, total_tasks, done_tasks))

    # Group by status
    by_status = {}
    for goal, total, done in goal_stats:
        status = goal.get("status", "draft")
        by_status.setdefault(status, []).append((goal, total, done))

    print(f"# {project} — Goal Dashboard")
    print(f"*Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*\n")

    status_order = ["active", "paused", "draft", "completed", "abandoned"]
    status_icons = {"active": ">>", "paused": "||", "draft": "..", "completed": "OK", "abandoned": "XX"}

    for status in status_order:
        if status not in by_status:
            continue
        items = by_status[status]
        print(f"## {status.upper()} ({len(items)})\n")
        print(f"| ID | Title | Tier | Tasks | Target |")
        print(f"|----|-------|------|-------|--------|")
        for goal, total, done in items:
            gid = goal.get("id", "?")
            title = goal.get("title", "Untitled")
            tier = goal.get("priority_tier", "?")
            target = goal.get("target_date", "-") or "-"
            progress = f"{done}/{total}" if total > 0 else "-"
            print(f"| {gid} | {title} | {tier} | {progress} | {target} |")
        print()

    # Summary line
    active_count = len(by_status.get("active", []))
    total_count = len(goals)
    print(f"**{active_count} active / {total_count} total goals**")


def action_show(state_dir: str, goal_id: str) -> None:
    """Show detail view for a single goal."""
    goals_path = os.path.join(state_dir, "goals.json")
    data, err = load_json(goals_path)
    if err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)

    goal = None
    for g in data.get("goals", []):
        if g.get("id") == goal_id:
            goal = g
            break

    if not goal:
        print(f"Error: Goal '{goal_id}' not found.", file=sys.stderr)
        sys.exit(1)

    print(f"# {goal.get('title', 'Untitled')}")
    print(f"**ID:** {goal_id}")
    print(f"**Status:** {goal.get('status', '?')}")
    print(f"**Priority:** {goal.get('priority_tier', '?')}")
    print(f"**Target:** {goal.get('target_date', '-') or '-'}")

    ps = goal.get("profit_signal", {})
    if ps:
        print(f"\n## Profit Signal")
        print(f"- **Type:** {ps.get('type', '?')}")
        print(f"- **Hypothesis:** {ps.get('hypothesis', '-')}")
        print(f"- **Confidence:** {ps.get('confidence', '?')}")

    criteria = goal.get("success_criteria", [])
    if criteria:
        print(f"\n## Success Criteria")
        for c in criteria:
            print(f"- {c}")

    # Load tasks
    tasks_file = goal.get("tasks_file")
    if tasks_file:
        tpath = os.path.join(state_dir, tasks_file)
        tdata, terr = load_json(tpath)
        if terr:
            print(f"\n*Tasks file error: {terr}*")
        elif tdata:
            subtasks = tdata.get("subtasks", [])
            if subtasks:
                print(f"\n## Tasks ({len(subtasks)})\n")
                print(f"| ID | Title | Status | Effort (est) | Effort (actual) |")
                print(f"|----|-------|--------|--------------|-----------------|")
                total_est = 0
                total_act = 0
                for t in subtasks:
                    tid = t.get("id", "?")
                    title = t.get("title", "?")
                    status = t.get("status", "?")
                    est = t.get("effort_weeks", "-")
                    act = t.get("actual_effort_weeks", "-")
                    if isinstance(est, (int, float)):
                        total_est += est
                    if isinstance(act, (int, float)):
                        total_act += act
                    print(f"| {tid} | {title} | {status} | {est}w | {act or '-'}w |")
                print(f"| | **Total** | | **{total_est}w** | **{total_act or '-'}w** |")

    # Reflection link
    ref_file = goal.get("reflection_file")
    if ref_file:
        print(f"\n## Reflection")
        rpath = os.path.join(state_dir, ref_file)
        if os.path.exists(rpath):
            print(f"Reflection available at: {ref_file}")
        else:
            print(f"Reflection linked but file not found: {ref_file}")


def action_calibrate(state_dir: str) -> None:
    """Read all reflections and compute calibration biases."""
    reflections_dir = os.path.join(state_dir, "reflections")
    if not os.path.isdir(reflections_dir):
        print("No reflections directory found. Run --action init first.", file=sys.stderr)
        sys.exit(1)

    effort_ratios = []
    confidence_data = []
    history = []

    for fname in sorted(os.listdir(reflections_dir)):
        if not fname.endswith(".reflection.json"):
            continue
        fpath = os.path.join(reflections_dir, fname)
        rdata, err = load_json(fpath)
        if err:
            print(f"Warning: skipping {fname}: {err}", file=sys.stderr)
            continue

        goal_id = rdata.get("goal_id", fname.replace(".reflection.json", ""))

        # Effort accuracy: ratio of actual/estimated per task
        effort_analysis = rdata.get("effort_analysis", {})
        per_task = effort_analysis.get("per_task", [])
        task_ratios = []
        for t in per_task:
            est = t.get("estimated")
            act = t.get("actual")
            if isinstance(est, (int, float)) and isinstance(act, (int, float)) and est > 0:
                task_ratios.append(act / est)
        if task_ratios:
            avg_ratio = sum(task_ratios) / len(task_ratios)
            effort_ratios.append(avg_ratio)
            history.append({
                "goal_id": goal_id,
                "effort_accuracy": round(avg_ratio, 3)
            })

        # Confidence accuracy from hypothesis validation
        hypothesis = rdata.get("hypothesis", {})
        original_conf = hypothesis.get("original_confidence")
        validated = hypothesis.get("validated")
        if isinstance(original_conf, (int, float)) and validated is not None:
            actual_conf = 1.0 if validated else 0.0
            if validated == "partially":
                actual_conf = 0.5
            confidence_data.append((original_conf, actual_conf))

    if not effort_ratios:
        print("No reflection data with effort analysis found.")
        print("Calibration unchanged (biases remain at 1.0).")
        return

    effort_bias = round(sum(effort_ratios) / len(effort_ratios), 3)

    confidence_bias = 1.0
    if confidence_data:
        avg_predicted = sum(c[0] for c in confidence_data) / len(confidence_data)
        avg_actual = sum(c[1] for c in confidence_data) / len(confidence_data)
        if avg_predicted > 0:
            confidence_bias = round(avg_actual / avg_predicted, 3)

    cal_path = os.path.join(state_dir, "calibration.json")
    cal_data = {
        "schema_version": "1.0",
        "completed_goals_count": len(effort_ratios),
        "effort_bias": effort_bias,
        "confidence_bias": confidence_bias,
        "notes": (f"Based on {len(effort_ratios)} goal(s). "
                  f"Effort bias {effort_bias}: "
                  f"{'estimates run under (multiply effort by this)' if effort_bias > 1 else 'estimates run over or are accurate'}. "
                  f"Confidence bias {confidence_bias}: "
                  f"{'predictions are overconfident' if confidence_bias < 1 else 'predictions are well-calibrated or underconfident'}."),
        "history": history
    }

    with open(cal_path, "w") as f:
        json.dump(cal_data, f, indent=2)

    print(f"Calibration updated: {cal_path}")
    print(f"  effort_bias: {effort_bias}")
    print(f"  confidence_bias: {confidence_bias}")
    print(f"  based on: {len(effort_ratios)} completed goal(s)")


def main():
    parser = argparse.ArgumentParser(description="Product CEO Goal Tracker — Read, Validate, Display")
    parser.add_argument("--state-dir", "-s", required=True, help="Path to state directory")
    parser.add_argument("--action", "-a", required=True,
                        choices=["init", "validate", "list", "show", "calibrate"],
                        help="Action to perform")
    parser.add_argument("--goal", "-g", help="Goal ID (required for 'show' action)")
    args = parser.parse_args()

    if args.action == "init":
        action_init(args.state_dir)
    elif args.action == "validate":
        action_validate(args.state_dir)
    elif args.action == "list":
        action_list(args.state_dir)
    elif args.action == "show":
        if not args.goal:
            print("Error: --goal is required for 'show' action", file=sys.stderr)
            sys.exit(1)
        action_show(args.state_dir, args.goal)
    elif args.action == "calibrate":
        action_calibrate(args.state_dir)


if __name__ == "__main__":
    main()
