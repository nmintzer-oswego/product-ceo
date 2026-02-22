# State Schemas Reference

## Directory Structure

```
state/
  goals.json              # All goals and metadata
  calibration.json        # Effort and confidence bias from reflections
  goals/
    goal-001.tasks.json   # Subtasks for goal-001
    goal-002.tasks.json   # Subtasks for goal-002
  reflections/
    goal-001.reflection.json  # Post-completion reflection
```

## goals.json

Top-level file tracking all goals.

```json
{
  "schema_version": "1.0",
  "project_name": "Your Project Name",
  "last_updated": "2026-02-22T10:00:00",
  "goals": [
    {
      "id": "goal-001",
      "title": "Deploy to Railway",
      "status": "active",
      "priority_tier": "P0",
      "profit_signal": {
        "type": "direct_revenue",
        "hypothesis": "Deploying enables paid subscriptions, targeting $2k MRR in 3 months",
        "confidence": 0.85
      },
      "success_criteria": [
        "All 5 services running in production",
        "CI/CD pipeline passing on push to main"
      ],
      "created": "2026-02-20T09:00:00",
      "target_date": "2026-03-15",
      "tasks_file": "goals/goal-001.tasks.json",
      "reflection_file": null,
      "tags": ["infra"],
      "depends_on": [],
      "notes": ""
    }
  ]
}
```

### Field Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | string | yes | Unique ID, format: `goal-NNN` |
| title | string | yes | Short descriptive title |
| status | enum | yes | `draft`, `active`, `paused`, `completed`, `abandoned` |
| priority_tier | enum | yes | `P0` (survival), `P1` (growth), `P2` (efficiency), `P3` (nice-to-have) |
| profit_signal | object | yes | See profit signal section below |
| success_criteria | string[] | yes | Measurable outcomes (at least 1) |
| created | ISO-8601 | no | Auto-set on creation |
| target_date | string/null | no | Target completion date (YYYY-MM-DD) |
| tasks_file | string | no | Relative path to tasks JSON |
| reflection_file | string/null | no | Relative path to reflection JSON (set after completion) |
| tags | string[] | no | Freeform labels |
| depends_on | string[] | no | IDs of goals this depends on |
| notes | string | no | Freeform notes |

### Profit Signal Types

| Type | Tier | RICE Multiplier | Description |
|------|------|-----------------|-------------|
| direct_revenue | P0 | 1.5x | Directly generates revenue |
| compliance | P0 | 1.5x | Required by law or regulation |
| user_acquisition | P1 | 1.2x | Brings new users |
| retention | P1 | 1.2x | Keeps existing users |
| cost_reduction | P2 | 1.0x | Reduces operational costs |
| strategic_positioning | P3 | 0.8x | Nice-to-have market positioning |

### Status Transitions

```
draft → active → completed
                → paused → active
                → abandoned
```

---

## {goal-id}.tasks.json

Subtasks for a specific goal. Stored in `state/goals/`.

```json
{
  "schema_version": "1.0",
  "goal_id": "goal-001",
  "goal_title": "Deploy to Railway",
  "context": "Self-contained summary for reference. We need to deploy 5 services to Railway with CI/CD.",
  "key_files": ["docker-compose.yml", "backend/Dockerfile"],
  "subtasks": [
    {
      "id": "task-001-01",
      "title": "Create Railway project with 5 services",
      "status": "completed",
      "effort_weeks": 1,
      "actual_effort_weeks": 1.5,
      "acceptance_criteria": ["All 5 containers running on Railway"],
      "depends_on": [],
      "notes": ""
    },
    {
      "id": "task-001-02",
      "title": "Set up CI/CD pipeline",
      "status": "active",
      "effort_weeks": 2,
      "actual_effort_weeks": null,
      "acceptance_criteria": ["Push to main triggers deploy", "Tests run before deploy"],
      "depends_on": ["task-001-01"],
      "notes": ""
    }
  ]
}
```

### Task Field Reference

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | string | yes | Unique ID, format: `task-{goal}-{NN}` |
| title | string | yes | What needs to be done |
| status | enum | yes | `pending`, `active`, `completed`, `blocked`, `cut` |
| effort_weeks | number | no | Estimated effort in weeks |
| actual_effort_weeks | number/null | no | Filled in after completion |
| acceptance_criteria | string[] | no | How to know this task is done |
| depends_on | string[] | no | IDs of tasks this depends on |
| notes | string | no | Freeform notes |

---

## {goal-id}.reflection.json

Post-completion reflection. Stored in `state/reflections/`. Created by converting the filled-in reflection template to JSON.

```json
{
  "schema_version": "1.0",
  "goal_id": "goal-001",
  "goal_title": "Deploy to Railway",
  "completed_date": "2026-03-10",
  "hypothesis": {
    "original": "Deploying enables paid subscriptions, targeting $2k MRR in 3 months",
    "original_confidence": 0.85,
    "validated": true,
    "evidence": "First paying customer within 2 weeks of deploy"
  },
  "effort_analysis": {
    "per_task": [
      {"task_id": "task-001-01", "estimated": 1, "actual": 1.5},
      {"task_id": "task-001-02", "estimated": 2, "actual": 3}
    ]
  },
  "what_worked": ["Starting with Docker Compose locally first"],
  "what_didnt_work": ["Underestimated Railway service config complexity"],
  "surprises": ["Database migration took longer than expected"],
  "would_do_differently": ["Spike the most uncertain task first"],
  "signals_to_watch": ["MRR growth rate", "Deploy failure rate"]
}
```

### Used by `goal_tracker.py --action calibrate`

The calibrate action reads all `.reflection.json` files and computes:
- **effort_bias**: Mean of (actual/estimated) ratios across all tasks. >1.0 means estimates run under.
- **confidence_bias**: Ratio of actual outcomes to predicted confidence. <1.0 means overconfident.

---

## calibration.json

Aggregate calibration data from all reflections.

```json
{
  "schema_version": "1.0",
  "completed_goals_count": 2,
  "effort_bias": 1.3,
  "confidence_bias": 0.85,
  "notes": "Based on 2 goals. Estimates run 30% under. Confidence 15% too optimistic.",
  "history": [
    {"goal_id": "goal-001", "effort_accuracy": 1.5},
    {"goal_id": "goal-002", "effort_accuracy": 1.1}
  ]
}
```

Used by `rice_scorer.py --calibration state/calibration.json` to adjust RICE scores before ranking.
