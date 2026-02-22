#!/usr/bin/env python3
"""
RICE Prioritization Scorer

Scores features using RICE framework (Reach, Impact, Confidence, Effort)
and outputs a ranked Markdown table with tier recommendations.

Usage:
    python scripts/rice_scorer.py --input features.json
    python scripts/rice_scorer.py --input features.json --format json
    cat features.json | python scripts/rice_scorer.py

Input JSON format:
{
  "features": [
    {
      "name": "Feature name",
      "reach": 5000,        # users affected per quarter
      "impact": 2,          # 0.25=minimal, 0.5=low, 1=medium, 2=high, 3=massive
      "confidence": 0.8,    # 0.0 to 1.0
      "effort": 3           # person-months
    }
  ]
}
"""

import json
import sys
import argparse
from typing import Dict, List


IMPACT_LABELS = {
    0.25: "Minimal",
    0.5: "Low",
    1: "Medium",
    2: "High",
    3: "Massive"
}


def validate_input(data: Dict) -> List[str]:
    """Return list of error messages. Empty list means valid."""
    errors = []
    if not isinstance(data, dict):
        return ["Input must be a JSON object"]
    features = data.get("features")
    if features is None:
        errors.append("Missing required field: 'features'")
        return errors
    if not isinstance(features, list):
        errors.append("'features' must be a JSON array")
        return errors
    for i, f in enumerate(features):
        if not isinstance(f, dict):
            errors.append(f"Feature at index {i} must be a JSON object")
            continue
        if "name" not in f:
            errors.append(f"Feature at index {i} missing required field: 'name'")
        for field in ("reach", "impact", "confidence", "effort"):
            val = f.get(field)
            if val is not None and not isinstance(val, (int, float)):
                errors.append(f"Feature '{f.get('name', i)}': '{field}' must be a number, got {type(val).__name__}")
    return errors


def calculate_rice(feature: Dict) -> float:
    reach = feature.get("reach", 0)
    impact = feature.get("impact", 1)
    confidence = feature.get("confidence", 0.5)
    effort = feature.get("effort", 1)
    if effort <= 0:
        effort = 0.5
    return (reach * impact * confidence) / effort


def assign_tiers(results: List[Dict]) -> None:
    """Assign tiers by rank position. Handles any list size without collapsing."""
    count = len(results)
    if count == 0:
        return

    tier_labels = ["Build Now", "Build Next", "Consider Later", "Deprioritize"]
    for i, r in enumerate(results):
        # Divide ranked list into 4 equal buckets by position
        bucket = min(int(i / count * 4), 3)
        r["tier"] = tier_labels[bucket]


def format_impact(value: float) -> str:
    return IMPACT_LABELS.get(value, f"{value}")


def score_features(data: Dict) -> List[Dict]:
    features = data.get("features", [])
    if not features:
        return []

    results = []
    for f in features:
        rice = calculate_rice(f)
        results.append({
            "name": f.get("name", "Unnamed"),
            "rice_score": round(rice, 1),
            "reach": f.get("reach", 0),
            "impact": f.get("impact", 1),
            "impact_label": format_impact(f.get("impact", 1)),
            "confidence": f.get("confidence", 0.5),
            "effort": f.get("effort", 1),
            "notes": f.get("notes", "")
        })

    results.sort(key=lambda x: x["rice_score"], reverse=True)
    assign_tiers(results)

    return results


def format_markdown(results: List[Dict]) -> str:
    if not results:
        return "No features to score.\n"

    lines = [
        "# RICE Feature Prioritization",
        "",
        "| Rank | Feature | RICE Score | Tier | Reach | Impact | Confidence | Effort |",
        "|------|---------|------------|------|-------|--------|------------|--------|"
    ]

    for i, r in enumerate(results, 1):
        lines.append(
            f"| {i} | {r['name']} | {r['rice_score']:,.1f} | {r['tier']} "
            f"| {r['reach']:,} | {r['impact_label']} | {r['confidence']:.0%} "
            f"| {r['effort']} mo |"
        )

    lines.extend(["", "## Tier Summary", ""])

    tiers = {}
    for r in results:
        tiers.setdefault(r["tier"], []).append(r["name"])

    tier_order = ["Build Now", "Build Next", "Consider Later", "Deprioritize"]
    tier_descriptions = {
        "Build Now": "High impact, strong confidence. Start immediately.",
        "Build Next": "Good value. Queue after current priorities.",
        "Consider Later": "Moderate value. Revisit next planning cycle.",
        "Deprioritize": "Low RICE score. Unlikely worth the effort now."
    }

    for tier in tier_order:
        if tier in tiers:
            lines.append(f"### {tier}")
            lines.append(f"*{tier_descriptions[tier]}*")
            lines.append("")
            for name in tiers[tier]:
                lines.append(f"- {name}")
            lines.append("")

    return "\n".join(lines)


def format_json(results: List[Dict]) -> str:
    return json.dumps({"ranked_features": results}, indent=2)


def main():
    parser = argparse.ArgumentParser(description="RICE Feature Prioritization Scorer")
    parser.add_argument("--input", "-i", help="Path to JSON input file")
    parser.add_argument("--output", "-o", help="Path to write output (default: stdout)")
    parser.add_argument("--format", "-f", choices=["markdown", "json"], default="markdown",
                        help="Output format (default: markdown)")
    args = parser.parse_args()

    if args.input:
        with open(args.input, "r") as f:
            data = json.load(f)
    elif not sys.stdin.isatty():
        data = json.load(sys.stdin)
    else:
        print("Error: Provide --input file or pipe JSON to stdin", file=sys.stderr)
        sys.exit(1)

    errors = validate_input(data)
    if errors:
        for e in errors:
            print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    results = score_features(data)

    if args.format == "json":
        output = format_json(results)
    else:
        output = format_markdown(results)

    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"Output written to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
