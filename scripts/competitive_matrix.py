#!/usr/bin/env python3
"""
Competitive Analysis Matrix Generator

Generates a formatted Markdown competitive comparison matrix from
structured competitor data. Identifies gaps and threats.

Usage:
    python scripts/competitive_matrix.py --input competitors.json
    python scripts/competitive_matrix.py --input competitors.json --output matrix.md
    cat competitors.json | python scripts/competitive_matrix.py

Input JSON format:
{
  "product_name": "Our Product",
  "evaluation_criteria": ["auth", "api", "mobile", "analytics", "integrations"],
  "competitors": [
    {
      "name": "Competitor A",
      "features": {"auth": true, "api": true, "mobile": false, "analytics": true, "integrations": false},
      "pricing": "$29/mo",
      "positioning": "Enterprise-focused",
      "strengths": ["Brand recognition", "Enterprise sales"],
      "weaknesses": ["Slow development", "Expensive"]
    }
  ],
  "our_features": {"auth": true, "api": true, "mobile": true, "analytics": false, "integrations": true}
}
"""

import json
import sys
import argparse
from typing import Dict, List


def validate_input(data: Dict) -> List[str]:
    """Return list of error messages. Empty list means valid."""
    errors = []
    if not isinstance(data, dict):
        return ["Input must be a JSON object"]
    competitors = data.get("competitors")
    if competitors is None:
        errors.append("Missing required field: 'competitors'")
    elif not isinstance(competitors, list):
        errors.append("'competitors' must be a JSON array")
    else:
        for i, c in enumerate(competitors):
            if not isinstance(c, dict):
                errors.append(f"Competitor at index {i} must be a JSON object")
                continue
            if "name" not in c:
                errors.append(f"Competitor at index {i} missing required field: 'name'")
            features = c.get("features")
            if features is not None and not isinstance(features, dict):
                errors.append(f"Competitor '{c.get('name', i)}': 'features' must be a JSON object")
    our_features = data.get("our_features")
    if our_features is not None and not isinstance(our_features, dict):
        errors.append("'our_features' must be a JSON object")
    return errors


def analyze_competition(data: Dict) -> Dict:
    product = data.get("product_name", "Our Product")
    criteria = data.get("evaluation_criteria", [])
    competitors = data.get("competitors", [])
    our_features = data.get("our_features", {})

    if not criteria and competitors:
        all_features = set()
        for c in competitors:
            all_features.update(c.get("features", {}).keys())
        all_features.update(our_features.keys())
        criteria = sorted(all_features)

    results = {
        "product_name": product,
        "criteria": criteria,
        "our_features": our_features,
        "competitors": [],
        "our_parity": 0,
        "gaps": [],
        "opportunities": [],
        "threats": []
    }

    our_count = sum(1 for c in criteria if our_features.get(c))
    results["our_parity"] = round(our_count / len(criteria) * 100, 1) if criteria else 0

    for comp in competitors:
        features = comp.get("features", {})
        has_count = sum(1 for c in criteria if features.get(c))
        parity = round(has_count / len(criteria) * 100, 1) if criteria else 0

        results["competitors"].append({
            "name": comp["name"],
            "features": features,
            "pricing": comp.get("pricing", "N/A"),
            "positioning": comp.get("positioning", "N/A"),
            "strengths": comp.get("strengths", []),
            "weaknesses": comp.get("weaknesses", []),
            "parity": parity
        })

    for criterion in criteria:
        we_have = our_features.get(criterion, False)
        competitors_with = [c["name"] for c in competitors if c.get("features", {}).get(criterion)]

        if not we_have and len(competitors_with) >= len(competitors) * 0.5:
            results["threats"].append({
                "feature": criterion,
                "detail": f"Most competitors ({len(competitors_with)}/{len(competitors)}) offer this"
            })
        elif not we_have and len(competitors_with) == 0:
            results["opportunities"].append({
                "feature": criterion,
                "detail": "Nobody offers this yet -- first-mover opportunity"
            })
        elif we_have and len(competitors_with) == 0:
            results["gaps"].append({
                "feature": criterion,
                "detail": "Unique differentiator -- no competitor has this"
            })

    return results


def format_markdown(analysis: Dict) -> str:
    lines = [
        f"# Competitive Analysis: {analysis['product_name']}",
        ""
    ]

    # Feature comparison matrix
    criteria = analysis["criteria"]
    competitors = analysis["competitors"]

    if criteria and competitors:
        lines.append("## Feature Comparison Matrix")
        lines.append("")

        header = f"| Feature | {analysis['product_name']} |"
        separator = "|---------|" + "-" * (len(analysis["product_name"]) + 2) + "|"
        for c in competitors:
            header += f" {c['name']} |"
            separator += "-" * (len(c["name"]) + 2) + "|"

        lines.append(header)
        lines.append(separator)

        our_features = analysis.get("our_features", {})
        for criterion in criteria:
            label = criterion.replace("_", " ").title()
            we_have = our_features.get(criterion, False)
            row = f"| {label} | {'Y' if we_have else '-'} |"
            for c in competitors:
                has = c["features"].get(criterion, False)
                row += f" {'Y' if has else '-'} |"
            lines.append(row)

        lines.append("")

        # Parity scores
        lines.append("## Feature Parity")
        lines.append("")
        lines.append(f"| Company | Coverage |")
        lines.append(f"|---------|----------|")
        lines.append(f"| **{analysis['product_name']}** | **{analysis['our_parity']}%** |")
        for c in competitors:
            lines.append(f"| {c['name']} | {c['parity']}% |")
        lines.append("")

    # Pricing comparison
    if any(c.get("pricing") for c in competitors):
        lines.append("## Pricing Comparison")
        lines.append("")
        lines.append("| Company | Pricing | Positioning |")
        lines.append("|---------|---------|-------------|")
        for c in competitors:
            lines.append(f"| {c['name']} | {c['pricing']} | {c['positioning']} |")
        lines.append("")

    # Strengths & weaknesses
    lines.append("## Competitor Profiles")
    lines.append("")
    for c in competitors:
        lines.append(f"### {c['name']}")
        if c["strengths"]:
            lines.append(f"**Strengths:** {', '.join(c['strengths'])}")
        if c["weaknesses"]:
            lines.append(f"**Weaknesses:** {', '.join(c['weaknesses'])}")
        lines.append("")

    # Strategic insights
    lines.append("## Strategic Insights")
    lines.append("")

    if analysis["gaps"]:
        lines.append("### Unique Differentiators (We Have, They Don't)")
        for g in analysis["gaps"]:
            lines.append(f"- **{g['feature'].replace('_', ' ').title()}**: {g['detail']}")
        lines.append("")

    if analysis["threats"]:
        lines.append("### Competitive Threats (They Have, We Don't)")
        for t in analysis["threats"]:
            lines.append(f"- **{t['feature'].replace('_', ' ').title()}**: {t['detail']}")
        lines.append("")

    if analysis["opportunities"]:
        lines.append("### Market Opportunities (Nobody Has)")
        for o in analysis["opportunities"]:
            lines.append(f"- **{o['feature'].replace('_', ' ').title()}**: {o['detail']}")
        lines.append("")

    if not analysis["gaps"] and not analysis["threats"] and not analysis["opportunities"]:
        lines.append("No significant gaps, threats, or opportunities identified from feature data.")
        lines.append("")

    return "\n".join(lines)


def format_json_output(analysis: Dict) -> str:
    return json.dumps(analysis, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Competitive Analysis Matrix Generator")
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

    analysis = analyze_competition(data)

    if args.format == "json":
        output = format_json_output(analysis)
    else:
        output = format_markdown(analysis)

    if args.output:
        with open(args.output, "w") as f:
            f.write(output)
        print(f"Output written to {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == "__main__":
    main()
