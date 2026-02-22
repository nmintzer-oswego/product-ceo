# Product Strategy Frameworks Reference

## Jobs-to-be-Done (JTBD)

### Core Concept
Customers don't buy products — they "hire" them to make progress in specific circumstances. Focus on the job, not the solution.

### Job Statement Format
**When** [situation], **I want to** [motivation], **so I can** [expected outcome].

Example: *When I'm preparing a board presentation, I want to quickly visualize our competitive position, so I can make a confident recommendation on where to invest.*

### Interview Template

Use these questions to uncover jobs:

**Switching timeline questions:**
1. When did you first start looking for a solution? What triggered it?
2. What were you using before? What was frustrating about it?
3. What other solutions did you consider? Why did you pick/reject them?
4. When did you actually make the switch? What pushed you over the edge?
5. What has surprised you since switching — good or bad?

**Functional job questions:**
- What are you ultimately trying to accomplish?
- What steps do you go through today?
- Where do you lose the most time?
- What workarounds have you built?

**Emotional job questions:**
- What frustrates you most about the current approach?
- What would make you feel confident this is handled?
- How does this task affect your standing with peers/leadership?

**Social job questions:**
- Who else is affected by how you do this?
- How do others judge whether this was done well?
- What would success look like to your stakeholders?

### Applying JTBD to Prioritization
Map each candidate feature to a job. If a feature doesn't serve a clear job, challenge whether it belongs in the roadmap. Features that serve high-frequency, high-importance jobs with poor current solutions are top priorities.

---

## Market Sizing (TAM / SAM / SOM)

### Definitions
- **TAM** (Total Addressable Market): Total demand for the product category worldwide
- **SAM** (Serviceable Addressable Market): Segment of TAM you can reach with your business model
- **SOM** (Serviceable Obtainable Market): Realistic share you can capture in 1-3 years

### Top-Down Calculation
```
TAM = (Total potential customers in market) × (Average annual contract value)
SAM = TAM × (% reachable by your distribution / geography / segment)
SOM = SAM × (Realistic market share % given competition and resources)
```

### Bottom-Up Calculation (preferred — more defensible)
```
SOM = (Number of customers you can realistically acquire per year)
      × (Your price point)
      × (Expected retention rate)
```

### Sanity Checks
- If SOM > 10% of SAM in year 1, your assumptions are aggressive
- If TAM < $100M, consider whether the market supports a venture-scale business
- Cross-reference with competitor revenue data when available
- Industry reports (Gartner, Forrester, IDC) provide TAM benchmarks

### When to Use
Run a market sizing exercise before committing to a new product line, entering a new segment, or pitching investors. Include it in your strategic decision log.

---

## Value Proposition Canvas

### Structure

**Customer Profile** (right side):
| Element | Question |
|---------|----------|
| Customer Jobs | What tasks are they trying to complete? |
| Pains | What frustrates them? What risks do they face? |
| Gains | What outcomes do they desire? What would delight them? |

**Value Map** (left side):
| Element | Question |
|---------|----------|
| Products & Services | What do you offer? |
| Pain Relievers | How do you eliminate or reduce pains? |
| Gain Creators | How do you create or increase gains? |

### Fit Assessment
Score each pain reliever and gain creator:
- **3** = Directly addresses a top-3 customer pain/gain
- **2** = Addresses a moderate pain/gain
- **1** = Tangential connection
- **0** = No connection

A strong value proposition has multiple items scoring 3. If most items score 1 or below, you have a positioning problem.

---

## Positioning (April Dunford Method)

### Five Components of Positioning

1. **Competitive Alternatives**: What would customers use if you didn't exist?
2. **Unique Attributes**: What do you have that alternatives lack?
3. **Value**: What benefit do those attributes enable?
4. **Target Customers**: Who cares most about that value?
5. **Market Category**: What context makes your value obvious?

### Positioning Statement Template
For [target customers] who [situation/need], [product name] is the [market category] that [key differentiation]. Unlike [competitive alternative], we [unique value].

### Positioning Worksheet
```
Step 1: List all competitive alternatives (including "do nothing" and manual processes)
Step 2: For each alternative, list your unique attributes they lack
Step 3: Map each unique attribute to a customer value (so what?)
Step 4: Identify which customer segments care most about these values
Step 5: Choose the market category that makes your strengths obvious
```

### Positioning Traps
- **Too broad**: "We're a platform for everyone" — no clear buyer
- **Too narrow**: Positioning into a market of one — no reference point
- **Feature-led**: Leading with capabilities instead of outcomes
- **Competitor-anchored**: Defining yourself as "X but better" — you're always chasing

---

## Porter's Five Forces (Product Lens)

Assess competitive intensity and attractiveness of the market:

### 1. Threat of New Entrants
- How hard is it to build what you build?
- Are there network effects or data moats?
- What's the switching cost for customers?
- **Product implication**: If low barriers, prioritize features that create lock-in (integrations, data gravity, workflows)

### 2. Bargaining Power of Suppliers
- How dependent are you on specific APIs, platforms, or data sources?
- Can suppliers forward-integrate?
- **Product implication**: Reduce dependency. Build abstractions over critical supplier integrations.

### 3. Bargaining Power of Buyers
- How many alternatives do buyers have?
- How price-sensitive is the market?
- How concentrated is your customer base?
- **Product implication**: If high buyer power, differentiate on workflow/experience, not features that are easily copied.

### 4. Threat of Substitutes
- What radically different approaches solve the same job?
- Is AI/automation a substitute threat?
- **Product implication**: Watch adjacent categories. Features that address the underlying job (not just the current solution approach) are more durable.

### 5. Competitive Rivalry
- How many competitors exist? How similar are they?
- Is the market growing or zero-sum?
- **Product implication**: In high-rivalry markets, speed of execution and positioning matter more than feature completeness.

### Output Format
Rate each force: **Low / Medium / High**. Summarize product implications. Include in competitive analysis deliverables.

---

## Product-Market Fit Assessment (Sean Ellis Method)

### The Core Survey Question
> "How would you feel if you could no longer use [product]?"
> - Very disappointed
> - Somewhat disappointed
> - Not disappointed
> - N/A — I no longer use it

### The Benchmark
- **≥40% "Very disappointed"** = Strong product-market fit
- **25-39%** = Approaching fit, iterate on value prop
- **<25%** = Pre-fit, focus on discovery not growth

### Supporting Questions
1. What type of person do you think would benefit most from [product]?
2. What is the main benefit you receive from [product]?
3. How can we improve [product] for you?

### When to Run
- Before scaling spend on growth
- After a major pivot
- Quarterly during early-stage development
- When growth stalls unexpectedly

### Interpreting Results
- Segment responses by user persona — fit may be strong in one segment and weak in another
- The "main benefit" answers reveal your real positioning (may differ from what you intended)
- "How to improve" answers from "very disappointed" users are highest-signal feature requests
- Track the 40% metric over time as a leading indicator

### Applying to Prioritization
Features requested by "very disappointed" users should be weighted higher in RICE scoring (higher confidence, higher impact). Features from "not disappointed" users rarely move the needle.

---

## Framework Selection Guide

| Situation | Framework | Why |
|-----------|-----------|-----|
| "What should we build?" | JTBD + RICE | Discover jobs, score candidate features |
| "Who are we building for?" | Value Proposition Canvas | Map pains/gains to your offering |
| "How do we describe what we do?" | Positioning (Dunford) | Clarify differentiation and market category |
| "Is this market worth entering?" | TAM/SAM/SOM + Porter's | Size the opportunity, assess competitive dynamics |
| "Do users actually need this?" | PMF Survey (Ellis) | Measure whether you've found fit |
| "Where should we invest next quarter?" | All of the above → Roadmap | Synthesize insights into prioritized plan |

---

## Quick Reference: Combining Frameworks

A full product strategy sprint typically flows:

1. **JTBD interviews** → Understand what customers are trying to accomplish
2. **Market sizing** → Confirm the opportunity is worth pursuing
3. **Porter's Five Forces** → Understand competitive dynamics
4. **Value Proposition Canvas** → Map your offering to customer needs
5. **Positioning** → Define how you'll win against alternatives
6. **PMF survey** → Validate you're on the right track
7. **RICE scoring** → Prioritize the feature backlog
8. **Roadmap generation** → Plan execution quarter by quarter

Each framework feeds the next. Skip steps only when you have high confidence in existing data.
