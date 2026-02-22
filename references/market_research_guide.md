# Market Research Guide

## WebSearch Query Patterns

### Competitor Discovery
```
"[product category] alternatives" site:g2.com
"[product category] vs" — reveals head-to-head comparisons
"[product category] market share [current year]"
"best [product category] for [target segment]"
"[product category] Gartner Magic Quadrant" OR "Forrester Wave"
```

### Market Sizing
```
"[industry] market size [current year]"
"[industry] TAM" OR "total addressable market"
"[industry] growth rate CAGR"
"[industry] market report" site:statista.com OR site:grandviewresearch.com
```

### Trend Discovery
```
"[industry] trends [current year]"
"[technology] adoption rate"
"[product category] emerging features"
"[industry] predictions [current year]"
"state of [industry] report [current year]"
```

### Customer Pain Points
```
"[competitor name] review" site:g2.com OR site:capterra.com
"[product category] frustrating" OR "wish it could"
"[competitor name] complaints" OR "switching from [competitor]"
"[product category]" site:reddit.com — real user discussions
"[competitor name]" site:news.ycombinator.com — technical audience feedback
```

### Pricing Intelligence
```
"[competitor name] pricing" OR "[competitor name] plans"
"[product category] pricing comparison [current year]"
"[competitor name] enterprise pricing" — often reveals tiers
```

---

## Source Reliability Evaluation

### Tier 1 — High Reliability
Use as primary evidence. Quote directly.

| Source Type | Examples |
|-------------|----------|
| SEC filings | 10-K, 10-Q, S-1 (public companies) |
| Industry analyst reports | Gartner, Forrester, IDC, McKinsey |
| Peer-reviewed research | Academic journals, conference papers |
| Official company data | Pricing pages, documentation, changelogs |
| Government statistics | Census, BLS, trade data |

### Tier 2 — Good Reliability
Use to support Tier 1 findings. Cross-reference when possible.

| Source Type | Examples |
|-------------|----------|
| Reputable tech press | TechCrunch, The Verge, Ars Technica, The Information |
| Review platforms | G2, Capterra, TrustRadius (aggregated, not individual) |
| Industry surveys | Stack Overflow survey, State of JS, HubSpot reports |
| Company blogs | Official engineering/product blogs |
| Job postings | Reveal technology stack and strategic priorities |

### Tier 3 — Use with Caution
Useful for signals and hypotheses. Never cite as sole evidence.

| Source Type | Examples |
|-------------|----------|
| Social media | Twitter/X threads, LinkedIn posts |
| Forums | Reddit, Hacker News (individual comments) |
| Personal blogs | Individual opinion pieces |
| Unattributed claims | "Sources say" articles without named sources |
| Older content | Articles more than 2 years old in fast-moving markets |

### Red Flags — Avoid
- Sponsored content or advertorials disguised as reviews
- SEO-optimized "best of" lists from affiliate sites
- Data without methodology or sample size
- Circular citations (multiple articles citing the same unverified source)
- Press releases presented as independent analysis

---

## Competitor Deep-Dive Checklist

For each competitor, gather:

### Product
- [ ] Core feature set (from product pages + docs)
- [ ] Recent launches (blog, changelog, press releases)
- [ ] Technology stack (job postings, engineering blog, BuiltWith)
- [ ] Integration ecosystem (marketplace, partner pages)
- [ ] Platform/API capabilities

### Business
- [ ] Pricing tiers and model (per-seat, usage-based, flat)
- [ ] Target customer segment (SMB, mid-market, enterprise)
- [ ] Funding and financial status (Crunchbase, SEC filings)
- [ ] Team size and growth (LinkedIn, job postings)
- [ ] Key customers (case studies, logos on website)

### Market Position
- [ ] Positioning statement (how they describe themselves)
- [ ] Key differentiators (what they emphasize)
- [ ] Customer sentiment (review sites, NPS if available)
- [ ] Market share estimates (analyst reports)

### Strategic Signals
- [ ] Recent job postings (reveal product direction)
- [ ] Patent filings (reveal R&D focus)
- [ ] Partnership announcements
- [ ] Conference talks and thought leadership
- [ ] Acquisition activity

---

## Trend Analysis Format

Structure trend findings consistently:

### Trend Report Template
```markdown
## [Trend Name]

**Signal strength**: Strong / Moderate / Emerging
**Timeframe**: Now / 6-12 months / 1-3 years
**Relevance to product**: High / Medium / Low

**What's happening**: 1-2 sentence description

**Evidence**:
- [Source 1]: Key data point
- [Source 2]: Key data point
- [Source 3]: Key data point

**Product implications**:
- What it means for our roadmap
- Features to consider or deprioritize
- Competitive risk if we ignore this

**Confidence level**: High / Medium / Low
(Based on source quality and consensus across sources)
```

---

## Customer Feedback Mining

### Where to Look
1. **Review sites**: G2, Capterra, TrustRadius, Product Hunt
2. **Forums**: Reddit (subreddits for your category), Hacker News
3. **Support channels**: If accessible, support tickets reveal real pain
4. **Social media**: Twitter/X searches for product mentions
5. **App stores**: iOS/Android reviews if mobile product
6. **Community forums**: Discourse, Slack communities, Discord servers

### What to Extract
- **Feature requests**: What do users ask for most?
- **Pain points**: What frustrates users repeatedly?
- **Praise patterns**: What do users love? (Protect these features)
- **Switching triggers**: Why did users leave competitors?
- **Unmet needs**: What workarounds are users building?

### Structuring Feedback Data
Categorize findings by:

| Category | Count | Severity | Example Quote |
|----------|-------|----------|---------------|
| Missing feature X | 23 mentions | High | "I need X to..." |
| Performance issue Y | 15 mentions | Medium | "It's slow when..." |
| UX confusion Z | 8 mentions | Low | "I can't find..." |

Use counts and severity to feed into RICE scoring:
- High-frequency complaints → higher **Reach** score
- Severity maps to **Impact** score
- Volume of evidence maps to **Confidence** score

---

## Research Output Standards

### Always Include
1. **Date of research** — market data has a shelf life
2. **Source URLs** — for every factual claim
3. **Confidence assessment** — how sure are you about each finding?
4. **Methodology note** — what you searched, how many sources you checked

### Output Formats for Scripts

When research feeds into product-ceo scripts, format as:

**For competitive_matrix.py:**
```json
{
  "product_name": "Our Product",
  "evaluation_criteria": ["feature_a", "feature_b", "feature_c"],
  "competitors": [
    {
      "name": "Competitor",
      "features": {"feature_a": true, "feature_b": false, "feature_c": true},
      "pricing": "$X/mo",
      "positioning": "One-line positioning",
      "strengths": ["Strength 1"],
      "weaknesses": ["Weakness 1"]
    }
  ],
  "our_features": {"feature_a": true, "feature_b": true, "feature_c": false}
}
```

**For rice_scorer.py:**
```json
{
  "features": [
    {
      "name": "Feature name",
      "reach": 5000,
      "impact": 2,
      "confidence": 0.8,
      "effort": 3,
      "notes": "Supporting evidence for estimates"
    }
  ]
}
```

**For roadmap_generator.py:**
```json
{
  "product_name": "Product Name",
  "start_quarter": "Q2 2026",
  "num_quarters": 4,
  "team_capacity_weeks_per_quarter": 13,
  "features": [
    {
      "name": "Feature name",
      "effort_weeks": 4,
      "priority": 1,
      "category": "Category",
      "dependencies": [],
      "description": "Brief description"
    }
  ]
}
```
