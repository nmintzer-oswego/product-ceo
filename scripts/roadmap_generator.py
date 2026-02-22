#!/usr/bin/env python3
"""
Product Roadmap Generator

Converts prioritized features into a quarter-by-quarter roadmap document.
Bin-packs features by priority while respecting dependencies and capacity.

Usage:
    python scripts/roadmap_generator.py --input priorities.json
    python scripts/roadmap_generator.py --input priorities.json --quarters 4
    cat priorities.json | python scripts/roadmap_generator.py

Input JSON format:
{
  "product_name": "My Product",
  "start_quarter": "Q2 2026",
  "num_quarters": 4,
  "team_capacity_weeks_per_quarter": 13,
  "features": [
    {
      "name": "Dark mode",
      "effort_weeks": 4,
      "priority": 1,
      "category": "UX",
      "dependencies": [],
      "description": "Optional description"
    }
  ]
}
"""

import json
import sys
import argparse
from typing import Dict, List
from datetime import datetime


def validate_input(data: Dict) -> List[str]:
    """Return list of error messages. Empty list means valid."""
    errors = []
    if not isinstance(data, dict):
        return ["Input must be a JSON object"]
    features = data.get("features")
    if features is None:
        errors.append("Missing required field: 'features'")
    elif not isinstance(features, list):
        errors.append("'features' must be a JSON array")
    else:
        for i, f in enumerate(features):
            if not isinstance(f, dict):
                errors.append(f"Feature at index {i} must be a JSON object")
                continue
            if "name" not in f:
                errors.append(f"Feature at index {i} missing required field: 'name'")
            ew = f.get("effort_weeks")
            if ew is not None and not isinstance(ew, (int, float)):
                errors.append(f"Feature '{f.get('name', i)}': 'effort_weeks' must be a number")
            deps = f.get("dependencies")
            if deps is not None and not isinstance(deps, list):
                errors.append(f"Feature '{f.get('name', i)}': 'dependencies' must be an array")
    capacity = data.get("team_capacity_weeks_per_quarter")
    if capacity is not None and not isinstance(capacity, (int, float)):
        errors.append("'team_capacity_weeks_per_quarter' must be a number")
    return errors


def parse_quarter(q_str: str) -> tuple:
    parts = q_str.strip().split()
    if len(parts) == 2:
        q_num = int(parts[0].replace("Q", ""))
        year = int(parts[1])
        return q_num, year
    return 1, 2026


def next_quarter(q_num: int, year: int) -> tuple:
    if q_num >= 4:
        return 1, year + 1
    return q_num + 1, year


def format_quarter(q_num: int, year: int) -> str:
    return f"Q{q_num} {year}"


def bin_pack_features(features: List[Dict], num_quarters: int,
                      capacity_per_quarter: float) -> List[Dict]:
    sorted_features = sorted(features, key=lambda f: f.get("priority", 999))

    quarters = []
    for _ in range(num_quarters):
        quarters.append({
            "features": [],
            "used_weeks": 0,
            "capacity": capacity_per_quarter
        })

    placed_names = set()
    unplaced = []
    warnings = []

    for feature in sorted_features:
        name = feature["name"]
        effort = feature.get("effort_weeks", 1)
        deps = feature.get("dependencies", [])

        # Find earliest quarter where dependencies are met
        earliest = 0
        has_unresolved_dep = False
        for dep in deps:
            dep_found = False
            for qi, q in enumerate(quarters):
                if any(f["name"] == dep for f in q["features"]):
                    earliest = max(earliest, qi + 1)
                    dep_found = True
                    break
            if not dep_found and dep not in placed_names:
                has_unresolved_dep = True
                warnings.append(
                    f"WARNING: '{name}' depends on '{dep}' which is not scheduled. "
                    f"Placing '{name}' in overflow."
                )

        if has_unresolved_dep:
            unplaced.append(feature)
            continue

        placed = False
        for qi in range(earliest, num_quarters):
            remaining = quarters[qi]["capacity"] - quarters[qi]["used_weeks"]
            if effort <= remaining:
                quarters[qi]["features"].append(feature)
                quarters[qi]["used_weeks"] += effort
                placed_names.add(name)
                placed = True
                break

        if not placed:
            unplaced.append(feature)

    return quarters, unplaced, warnings


def format_markdown(data: Dict, quarters: List[Dict], unplaced: List[Dict],
                    warnings: List[str] = None) -> str:
    product = data.get("product_name", "Product")
    start = data.get("start_quarter", "Q1 2026")
    capacity = data.get("team_capacity_weeks_per_quarter", 13)
    q_num, year = parse_quarter(start)

    lines = [
        f"# {product} - Product Roadmap",
        "",
        f"*Generated: {datetime.now().strftime('%Y-%m-%d')}*",
        f"*Team capacity: {capacity} weeks/quarter*",
        ""
    ]

    # Summary
    total_features = sum(len(q["features"]) for q in quarters)
    total_effort = sum(q["used_weeks"] for q in quarters)
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **Features planned:** {total_features}")
    lines.append(f"- **Total effort:** {total_effort} weeks")
    lines.append(f"- **Quarters covered:** {len(quarters)}")
    if unplaced:
        lines.append(f"- **Overflow (unplaced):** {len(unplaced)} features")
    lines.append("")

    # Quarter-by-quarter
    lines.append("## Roadmap")
    lines.append("")

    current_q, current_y = q_num, year
    for qi, quarter in enumerate(quarters):
        q_label = format_quarter(current_q, current_y)
        utilization = round(quarter["used_weeks"] / capacity * 100, 1) if capacity > 0 else 0
        over_capacity = " !! OVER CAPACITY" if utilization > 100 else ""

        lines.append(f"### {q_label}")
        lines.append(f"*Utilization: {quarter['used_weeks']}/{capacity} weeks ({utilization}%){over_capacity}*")
        lines.append("")

        if not quarter["features"]:
            lines.append("*No features scheduled*")
            lines.append("")
        else:
            # Group by category
            by_category = {}
            for f in quarter["features"]:
                cat = f.get("category", "General")
                by_category.setdefault(cat, []).append(f)

            for cat, feats in sorted(by_category.items()):
                lines.append(f"**{cat}**")
                for f in feats:
                    effort = f.get("effort_weeks", "?")
                    desc = f.get("description", "")
                    deps = f.get("dependencies", [])
                    dep_note = f" (depends on: {', '.join(deps)})" if deps else ""
                    desc_note = f" -- {desc}" if desc else ""
                    lines.append(f"- [ ] {f['name']} ({effort}w){dep_note}{desc_note}")
                lines.append("")

        current_q, current_y = next_quarter(current_q, current_y)

    # Overflow
    if unplaced:
        lines.append("## Overflow (Beyond Planned Quarters)")
        lines.append("")
        lines.append("These features did not fit within the planned capacity:")
        lines.append("")
        for f in unplaced:
            effort = f.get("effort_weeks", "?")
            lines.append(f"- {f['name']} ({effort}w, priority {f.get('priority', '?')})")
        lines.append("")
        lines.append("*Consider: adding team capacity, extending the timeline, or re-prioritizing.*")
        lines.append("")

    # Warnings
    if warnings:
        lines.append("## Warnings")
        lines.append("")
        for w in warnings:
            lines.append(f"- {w}")
        lines.append("")

    # Capacity chart
    lines.append("## Capacity Overview")
    lines.append("")
    lines.append("```")
    current_q, current_y = q_num, year
    for qi, quarter in enumerate(quarters):
        q_label = format_quarter(current_q, current_y)
        bar_length = min(int(quarter["used_weeks"] / capacity * 30), 40) if capacity > 0 else 0
        bar = "#" * bar_length + "." * max(0, 30 - bar_length)
        pct = round(quarter["used_weeks"] / capacity * 100) if capacity > 0 else 0
        lines.append(f"{q_label}: [{bar}] {pct}%")
        current_q, current_y = next_quarter(current_q, current_y)
    lines.append("```")
    lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Product Roadmap Generator")
    parser.add_argument("--input", "-i", help="Path to JSON input file")
    parser.add_argument("--output", "-o", help="Path to write output (default: stdout)")
    parser.add_argument("--quarters", "-q", type=int, help="Override number of quarters")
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

    num_quarters = args.quarters or data.get("num_quarters", 4)
    capacity = data.get("team_capacity_weeks_per_quarter", 13)
    features = data.get("features", [])

    quarters, unplaced, warnings = bin_pack_features(features, num_quarters, capacity)
    for w in warnings:
        print(w, file=sys.stderr)
    output = format_markdown(data, quarters, unplaced, warnings)

    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"Output written to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
