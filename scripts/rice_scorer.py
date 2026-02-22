#!/usr/bin/env python3
"""
RICE Prioritization Scorer

Scores features using RICE framework (Reach, Impact, Confidence, Effort)
and outputs a ranked Markdown table with tier recommendations.

Usage:
    python scripts/rice_scorer.py --input features.json
    python scripts/rice_scorer.py --input features.json --format json
    python scripts/rice_scorer.py --input features.json --profit-filter
    python scripts/rice_scorer.py --input features.json --profit-filter --calibration cal.json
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


PROFIT_TIER_MULTIPLIERS = {
    "direct_revenue": ("P0", 1.5),
    "compliance": ("P0", 1.5),
    "user_acquisition": ("P1", 1.2),
    "retention": ("P1", 1.2),
    "cost_reduction": ("P2", 1.0),
    "strategic_positioning": ("P3", 0.8),
}


def apply_profit_filter(data: Dict) -> Dict:
    """Filter features by profit signal. Returns filtered data and prints reasons for filtered items."""
    features = data.get("features", [])
    kept = []
    for f in features:
        name = f.get("name", "Unnamed")
        ps = f.get("profit_signal")
        if not ps or not isinstance(ps, dict):
            print(f"FILTERED: '{name}' — no profit signal provided", file=sys.stderr)
            continue
        ps_type = ps.get("type", "")
        ps_conf = ps.get("confidence", 0)
        if ps_type not in PROFIT_TIER_MULTIPLIERS:
            print(f"FILTERED: '{name}' — unknown profit signal type '{ps_type}'", file=sys.stderr)
            continue
        if isinstance(ps_conf, (int, float)) and ps_conf < 0.3:
            print(f"FILTERED: '{name}' — profit signal confidence too low ({ps_conf:.0%} < 30%)", file=sys.stderr)
            continue
        kept.append(f)

    filtered_count = len(features) - len(kept)
    if filtered_count > 0:
        print(f"\n{filtered_count} feature(s) filtered out by profit signal gate.\n", file=sys.stderr)

    return {**data, "features": kept}


def apply_tier_multipliers(results: List[Dict], features: List[Dict]) -> None:
    """Apply profit signal tier multipliers to RICE scores."""
    name_to_ps = {}
    for f in features:
        ps = f.get("profit_signal", {})
        if isinstance(ps, dict):
            name_to_ps[f.get("name", "")] = ps.get("type", "")

    for r in results:
        ps_type = name_to_ps.get(r["name"], "")
        if ps_type in PROFIT_TIER_MULTIPLIERS:
            tier, mult = PROFIT_TIER_MULTIPLIERS[ps_type]
            r["rice_score"] = round(r["rice_score"] * mult, 1)
            r["tier_multiplier"] = mult
            r["profit_tier"] = tier
        else:
            r["tier_multiplier"] = 1.0
            r["profit_tier"] = "-"


def load_calibration(path: str) -> Dict:
    """Load calibration data. Returns dict with effort_bias and confidence_bias."""
    try:
        with open(path, "r") as f:
            cal = json.load(f)
        return {
            "effort_bias": cal.get("effort_bias", 1.0),
            "confidence_bias": cal.get("confidence_bias", 1.0),
        }
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Warning: Could not load calibration from {path}: {e}", file=sys.stderr)
        return {"effort_bias": 1.0, "confidence_bias": 1.0}


def apply_calibration(data: Dict, calibration: Dict) -> Dict:
    """Adjust effort and confidence values based on calibration biases."""
    eb = calibration["effort_bias"]
    cb = calibration["confidence_bias"]

    if eb == 1.0 and cb == 1.0:
        return data

    adjusted = []
    for f in data.get("features", []):
        f_copy = dict(f)
        if eb != 1.0 and "effort" in f_copy:
            f_copy["effort"] = round(f_copy["effort"] * eb, 2)
        if cb != 1.0 and "confidence" in f_copy:
            f_copy["confidence"] = min(1.0, round(f_copy["confidence"] * cb, 3))
        adjusted.append(f_copy)

    notes = []
    if eb != 1.0:
        notes.append(f"effort x{eb}")
    if cb != 1.0:
        notes.append(f"confidence x{cb}")
    print(f"Calibration applied: {', '.join(notes)}", file=sys.stderr)

    return {**data, "features": adjusted}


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
    parser.add_argument("--profit-filter", action="store_true",
                        help="Filter features by profit signal and apply tier multipliers")
    parser.add_argument("--calibration", "-c",
                        help="Path to calibration.json for effort/confidence bias adjustment")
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

    if args.calibration:
        calibration = load_calibration(args.calibration)
        data = apply_calibration(data, calibration)

    if args.profit_filter:
        data = apply_profit_filter(data)

    results = score_features(data)

    if args.profit_filter:
        apply_tier_multipliers(results, data.get("features", []))
        results.sort(key=lambda x: x["rice_score"], reverse=True)
        assign_tiers(results)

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
