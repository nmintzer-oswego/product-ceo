# Team Coordination Playbook

## When to Use Teams vs. Direct Work

### Work Directly (No Team)
- Single research question with a clear answer
- Feature prioritization with data already available
- Generating a single document (roadmap, decision log)
- Answering a product strategy question from existing knowledge

### Spawn a Team
- Multiple independent research threads (e.g., 3+ competitors to analyze)
- Cross-functional analysis requiring different specialist perspectives
- Tasks where parallel work saves significant time
- Synthesis that benefits from structured inputs from multiple sources

**Rule of thumb**: If you'd need to do 3+ sequential research tasks that don't depend on each other, spawn agents to do them in parallel.

---

## Team Architecture Patterns

### Pattern 1: Research Fan-Out
Best for competitive analysis, market research, multi-topic discovery.

```
You (Product CEO)
├── Agent A: Market Researcher (topic 1)
├── Agent B: Market Researcher (topic 2)
└── Agent C: Market Researcher (topic 3)
    └── You synthesize all findings
```

### Pattern 2: Specialist Panel
Best for product strategy sprints requiring diverse perspectives.

```
You (Product CEO)
├── Agent A: Market Researcher (external landscape)
├── Agent B: Technical Feasibility Analyst (internal constraints)
└── Agent C: Competitive Intel Analyst (competitor deep-dive)
    └── You synthesize into strategy recommendation
```

### Pattern 3: Sequential Pipeline
Best for workflows where each stage needs the previous output.

```
You (Product CEO)
├── Step 1: Research Agent → findings
├── Step 2: You run RICE scoring with findings
└── Step 3: You generate roadmap from scored features
```

Use Pattern 3 when agent outputs feed into scripts or structured tools.

---

## Spawning Agents

### Creating a Team

```
Use TeamCreate with:
  team_name: "product-strategy-sprint"
  description: "Parallel research for Q3 product strategy"
```

### Spawning a Market Research Agent

```
Use Task tool with:
  subagent_type: "general-purpose"
  team_name: "product-strategy-sprint"
  name: "market-researcher"
  prompt: |
    You are a market research specialist. Your task:

    Research [SPECIFIC TOPIC] and produce a structured report covering:
    1. Market size and growth trajectory
    2. Key players and their positioning
    3. Emerging trends (last 12 months)
    4. Customer pain points (from reviews, forums, social media)

    Use WebSearch to find current data. Evaluate source reliability:
    - Prefer: industry reports, SEC filings, reputable tech press
    - Acceptable: company blogs, product pages, review sites
    - Avoid: unverified social media claims, outdated articles (>2 years)

    Format output as Markdown with clear sections and bullet points.
    Include source URLs for all claims.
```

### Spawning a Competitive Intelligence Agent

```
Use Task tool with:
  subagent_type: "general-purpose"
  team_name: "product-strategy-sprint"
  name: "competitive-intel"
  prompt: |
    You are a competitive intelligence analyst. Your task:

    Research [COMPETITOR NAME] and produce a structured profile:
    1. Product overview and core features
    2. Pricing model and tiers
    3. Target customer segment
    4. Recent product launches or pivots (last 12 months)
    5. Strengths (what customers praise)
    6. Weaknesses (what customers complain about)
    7. Key differentiators vs. alternatives

    Use WebSearch to find current data. Check:
    - Their official website and pricing page
    - G2/Capterra/TrustRadius reviews
    - Recent press coverage and blog posts
    - Job postings (reveal strategic direction)

    Format as structured JSON matching this schema:
    {
      "name": "Competitor Name",
      "features": {"feature_a": true/false, ...},
      "pricing": "$XX/mo",
      "positioning": "One-line summary",
      "strengths": ["...", "..."],
      "weaknesses": ["...", "..."]
    }
```

### Spawning a Technical Feasibility Agent

```
Use Task tool with:
  subagent_type: "general-purpose"
  team_name: "product-strategy-sprint"
  name: "tech-feasibility"
  prompt: |
    You are a technical feasibility analyst. Your task:

    Analyze the current project codebase and assess feasibility for these
    proposed features: [LIST FEATURES]

    For each feature, evaluate:
    1. Effort estimate (weeks of development)
    2. Technical complexity (Low / Medium / High)
    3. Dependencies on existing code or external services
    4. Risks and unknowns
    5. Recommended approach (brief)

    Read the project's key files to understand the architecture.
    Look at: package.json/requirements.txt, main entry points,
    database schemas, API routes, existing test coverage.

    Output as JSON array:
    [
      {
        "feature": "Feature name",
        "effort_weeks": 4,
        "complexity": "Medium",
        "dependencies": ["auth system", "database migration"],
        "risks": ["Requires API redesign"],
        "approach": "Brief technical approach"
      }
    ]
```

---

## Agent Communication

### Sending Instructions to an Agent
```
Use SendMessage with:
  type: "message"
  recipient: "market-researcher"
  content: "Focus your research on the SMB segment specifically.
            We already know the enterprise landscape."
  summary: "Narrowing research scope to SMB"
```

### Broadcasting to All Agents
Use sparingly — only for critical coordination:
```
Use SendMessage with:
  type: "broadcast"
  content: "Wrap up current research and send findings within
            the next response. We're moving to synthesis."
  summary: "Requesting all agents finalize findings"
```

### Shutting Down Agents
After collecting all findings:
```
Use SendMessage with:
  type: "shutdown_request"
  recipient: "market-researcher"
  content: "Research complete, thank you. Shutting down."
```

---

## Synthesis Protocol

After all agents return findings, follow this synthesis process:

### Step 1: Collect and Validate
- Read each agent's output
- Flag any claims without sources
- Note contradictions between agents
- Identify gaps (topics no agent covered)

### Step 2: Structure the Data
- If running competitive analysis: format as JSON for `competitive_matrix.py`
- If running feature assessment: format as JSON for `rice_scorer.py`
- If building a roadmap: format as JSON for `roadmap_generator.py`

### Step 3: Run Scripts
Execute the relevant scripts with the structured data to produce analysis artifacts.

### Step 4: Apply Judgment
Scripts produce quantitative rankings. Layer on qualitative judgment:
- Does the RICE ranking match strategic intuition? If not, examine assumptions.
- Are there dependencies the scripts didn't capture?
- Are there strategic bets that score low on RICE but are critical for positioning?

### Step 5: Document Decisions
Use the decision log template for every significant product decision:
- What options were considered
- What data informed the decision
- What was decided and why
- How success will be measured

---

## Handling Incomplete Agent Results

### Agent Returns Partial Data
- Check if the gap is critical or acceptable
- If critical: send a follow-up message with specific questions
- If acceptable: note the gap in your synthesis and proceed

### Agent Returns Contradictory Data
- Cross-reference with a quick WebSearch of your own
- Weight more reliable sources higher
- Note the uncertainty in your recommendation

### Agent Times Out or Fails
- Don't retry the same prompt — adjust scope or simplify
- Consider whether you can cover the gap yourself
- Document what's missing and its impact on confidence

---

## End-to-End Orchestration Example

**Scenario**: User asks "Help me plan product strategy for next quarter."

```
1. Read project files to understand current product state
   (package.json, README, existing roadmap if any)

2. Ask user clarifying questions:
   - What's the product? Who are the customers?
   - Who are the main competitors?
   - What's the team size / capacity?
   - Any strategic constraints or bets already decided?

3. Create team:
   TeamCreate → "q3-strategy-sprint"

4. Spawn parallel agents:
   - market-researcher → industry trends + customer pain points
   - competitive-intel → competitor profiles (one per competitor)
   - tech-feasibility → assess proposed features against codebase

5. While agents work, prepare:
   - Feature candidate list from user input + codebase analysis
   - RICE scoring template with known data

6. Collect agent findings

7. Structure competitive data → run competitive_matrix.py
   → produces competitive analysis Markdown

8. Combine all inputs → score features with rice_scorer.py
   → produces ranked feature list with tiers

9. Feed scored features → run roadmap_generator.py
   → produces quarter-by-quarter roadmap

10. Write decision log documenting:
    - Strategic context and constraints
    - Key findings from research
    - Feature prioritization rationale
    - Roadmap and next steps

11. Shutdown agents, delete team

12. Present deliverables to user:
    - Competitive analysis matrix
    - RICE-scored feature ranking
    - Quarterly roadmap
    - Decision log
```

---

## Prompt Template Best Practices

1. **Be specific about output format** — agents work best when you specify JSON schemas or Markdown structure
2. **Set scope boundaries** — "Focus on X, not Y" prevents agents from going too broad
3. **Specify source quality** — tell agents what sources to prefer and avoid
4. **Request structured data** — JSON output from research agents feeds directly into scripts
5. **Give context** — include product name, industry, and key constraints in every agent prompt
6. **One job per agent** — don't ask a single agent to research AND analyze AND recommend

---

## Working with Goal State

When spawning agents for tasks tied to a goal, include goal context so agents understand the bigger picture.

### Passing Goal Context to Agents

Include the goal's `context` field and `key_files` from the tasks file in every agent prompt:

```
Use Task tool with:
  subagent_type: "general-purpose"
  prompt: |
    ## Goal Context
    Goal: [goal title]
    Profit Signal: [type] — [hypothesis]
    Key Files: [list from tasks file]

    ## Your Task
    [specific agent assignment]

    ## Output Format
    [expected structure]
```

### Mapping Agent Output Back to Tasks

When an agent completes work related to a goal's subtask:

1. Review the agent's output for quality and completeness
2. Update the relevant subtask status in `state/goals/{goal-id}.tasks.json`:
   - Set `status` to `completed`
   - Fill in `actual_effort_weeks`
   - Add notes about what was delivered
3. If the agent's work was partial, keep the task `active` and note what remains
4. Run `goal_tracker.py --action validate` to confirm the state is clean

### Example: Agent Completing a Research Task

```
Goal: "Competitive analysis for Q2 planning" (goal-003)
Task: "Research competitor pricing" (task-003-02, estimated 1 week)

1. Spawn competitive-intel agent with goal context
2. Agent returns structured competitor data
3. Update task-003-02:
   - status: "completed"
   - actual_effort_weeks: 0.5
   - notes: "Agent produced pricing data for 4 competitors, saved to competitors.json"
4. Run competitive_matrix.py with the agent's output
```
