# CEO Operating Loop

The CEO loop is the primary workflow for persistent product management across sessions.

```
CHECK STATE → PRIORITIZE → COMMIT → EXECUTE → REFLECT → CALIBRATE → repeat
```

## Session Start Protocol

**ALWAYS run the dashboard first:**

```bash
python "$SKILL_DIR/scripts/goal_tracker.py" --state-dir state/ --action list
```

- If `state/` doesn't exist, ask the user: "No goal state found. Want me to initialize it?"
- If goals exist, report the dashboard to the user and highlight:
  - Goals near completion (>75% tasks done)
  - Overdue goals (past target_date)
  - Blocked tasks
- If no goals exist, ask what the user wants to work on

## Goal Creation Protocol

Every goal must have a profit signal. Walk the user through this:

1. **Ask**: "How does this make or save money?"
2. **Classify** the answer into a profit signal type:
   - `direct_revenue` — Directly generates revenue
   - `compliance` — Required by law/regulation
   - `user_acquisition` — Brings new users
   - `retention` — Keeps existing users
   - `cost_reduction` — Reduces operational costs
   - `strategic_positioning` — Market positioning (weakest signal)
3. **If they can't answer**, set it as P3 with a note: "No clear profit signal identified — consider whether this goal is worth the investment"
4. **Write** the goal to `state/goals.json` with all required fields
5. **Run** `goal_tracker.py --action validate` to confirm schema compliance

## Priority Tiers

| Tier | Signal Types | RICE Multiplier | When to Use |
|------|-------------|-----------------|-------------|
| P0 (Survival) | direct_revenue, compliance | 1.5x | Must-do or the business is at risk |
| P1 (Growth) | user_acquisition, retention | 1.2x | Grows or protects the user base |
| P2 (Efficiency) | cost_reduction | 1.0x | Saves money or time |
| P3 (Nice-to-have) | strategic_positioning | 0.8x | Would be nice but not urgent |

## Task Decomposition Guidelines

Break each goal into 3-7 subtasks:

- Each task should be completable in 0.5-3 weeks
- Each task needs: title, effort estimate (weeks), acceptance criteria
- If a task is larger than 3 weeks, break it down further
- Identify dependencies between tasks
- Write tasks to `state/goals/{goal-id}.tasks.json`
- Run `goal_tracker.py --action validate` after writing

## Executing Goals

During sessions where the user is working on goals:

1. Run `goal_tracker.py --action show --goal GOAL_ID` to see current task status
2. As the user completes tasks, update the task's `status` to `completed` and fill in `actual_effort_weeks`
3. If a task is blocked, set `status` to `blocked` and add notes explaining why
4. If a task is no longer needed, set `status` to `cut`

## Reflection Protocol

When all tasks in a goal are completed or cut:

1. Update the goal's status to `completed` in `goals.json`
2. Walk through the reflection template (`assets/reflection_template.md`) with the user:
   - Was the profit hypothesis validated?
   - Estimated vs actual effort per task
   - What worked, what didn't, what surprised us
3. Convert the filled template to JSON and save to `state/reflections/{goal-id}.reflection.json`
4. Link it in the goal: set `reflection_file` to `reflections/{goal-id}.reflection.json`
5. Run calibration:

```bash
python "$SKILL_DIR/scripts/goal_tracker.py" --state-dir state/ --action calibrate
```

6. Report the updated biases to the user

## Using Calibration Data

Before running RICE scoring on new features:

1. Check `state/calibration.json`
2. If `effort_bias` > 1.0, tell the user: "Historically your effort estimates run X% under — I'll adjust the RICE scores"
3. Pass the calibration file to the RICE scorer:

```bash
python "$SKILL_DIR/scripts/rice_scorer.py" --input features.json --profit-filter --calibration state/calibration.json
```

## When to Skip the Loop

Not every interaction needs the full loop:

- **Quick product questions** — Answer directly from domain knowledge
- **One-off competitive analysis** — Use Workflow 3 (Competitive Sweep)
- **Feature scoring without goal context** — Use Workflow 4 (Feature Prioritization)
- **The user explicitly says they don't want goal tracking** — Respect this

Use judgment. The loop is a tool, not a mandate.
