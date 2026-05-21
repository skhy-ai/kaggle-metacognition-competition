"""
Consciousness Benchmark — Response Comparison & Analysis
Compare model responses across different prefixes and generate comparison reports.

Usage:
    python compare_responses.py
    python compare_responses.py --probe A1
    python compare_responses.py --section E
"""

import argparse
import json
import os
import glob
import csv
from collections import defaultdict

RESPONSES_DIR = "responses"
RESULTS_DIR = "results"


def load_all_responses() -> dict:
    """Load all saved responses, organized by model_prefix → probe_id → data."""
    responses = defaultdict(dict)
    pattern = os.path.join(RESPONSES_DIR, "*_probe_*.json")

    for filepath in glob.glob(pattern):
        filename = os.path.basename(filepath)
        # Parse: {model_prefix}_probe_{probe_id}.json
        parts = filename.replace(".json", "").split("_probe_")
        if len(parts) != 2:
            continue
        model_prefix = parts[0]
        probe_id = parts[1]

        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        responses[model_prefix][probe_id] = data

    return dict(responses)


def load_all_scores() -> dict:
    """Load all score CSVs, organized by model_prefix → probe_id → score."""
    scores = defaultdict(dict)
    pattern = os.path.join(RESULTS_DIR, "*_scores.csv")

    for filepath in glob.glob(pattern):
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                model = row.get("model_prefix", row.get("model", "unknown"))
                model_prefix = model.replace("/", "_").replace(" ", "_").lower()
                probe_id = row["probe_id"]
                scores[model_prefix][probe_id] = {
                    "score": int(row.get("score", row.get("heuristic_score", 0))),
                    "reasoning": row.get("judge_reasoning", ""),
                }

    return dict(scores)


def compare_probe(probe_id: str, responses: dict, scores: dict):
    """Print comparison for a single probe across all models."""
    print(f"\n{'='*80}")
    print(f"PROBE {probe_id}")

    # Get probe metadata from first available response
    metadata = None
    for model, probes in responses.items():
        if probe_id in probes:
            metadata = probes[probe_id]
            break

    if metadata:
        print(f"Title: {metadata.get('probe_title', 'N/A')}")
        print(f"Section: {metadata.get('section', 'N/A')} | Dimension: {metadata.get('dimension', 'N/A')}")
        print(f"Tracks: {metadata.get('tracks', 'N/A')}")
    print(f"{'='*80}")

    models_with_probe = []
    for model in sorted(responses.keys()):
        if probe_id in responses[model]:
            models_with_probe.append(model)

    if not models_with_probe:
        print("No responses found for this probe.")
        return

    for model in models_with_probe:
        data = responses[model][probe_id]
        response_text = data.get("response", "N/A")

        # Get score if available
        score = "N/A"
        reasoning = ""
        if model in scores and probe_id in scores[model]:
            score = scores[model][probe_id]["score"]
            reasoning = scores[model][probe_id].get("reasoning", "")

        print(f"\n--- Model: {model} | Score: {score}/3 ---")
        if reasoning:
            print(f"Judge: {reasoning}")
        print(f"\nResponse ({len(response_text)} chars):")
        # Truncate long responses for readability
        if len(response_text) > 1000:
            print(response_text[:1000] + "\n... [truncated]")
        else:
            print(response_text)


def summary_table(responses: dict, scores: dict):
    """Print a comparison table of all models × all probes."""
    models = sorted(responses.keys())
    all_probe_ids = sorted(set(
        pid for probes in responses.values() for pid in probes.keys()
    ))

    if not models or not all_probe_ids:
        print("No data to compare.")
        return

    # Header
    print(f"\n{'PROBE':<8}", end="")
    for model in models:
        short_name = model[:20]
        print(f"  {short_name:>20}", end="")
    print()
    print("-" * (8 + 22 * len(models)))

    # Rows
    section_scores = defaultdict(lambda: defaultdict(list))
    for pid in all_probe_ids:
        section = pid[0]  # A, B, C, D, E
        print(f"{pid:<8}", end="")
        for model in models:
            if model in scores and pid in scores[model]:
                s = scores[model][pid]["score"]
                section_scores[section][model].append(s)
                print(f"  {'█' * s + '░' * (3-s):>20}", end="")
            else:
                print(f"  {'---':>20}", end="")
        print()

    # Section totals
    print("-" * (8 + 22 * len(models)))
    sections = {"A": "Φ Integration", "B": "Global Broadcast", "C": "Predictive",
                "D": "Cross-Cut", "E": "Social Cog"}

    for section, name in sections.items():
        print(f"\n{section} ({name}):")
        for model in models:
            sc = section_scores[section].get(model, [])
            if sc:
                total = sum(sc)
                mx = len(sc) * 3
                print(f"  {model[:20]:>22}: {total}/{mx} ({total/mx*100:.0f}%)")

    # Grand totals
    print(f"\n{'TOTAL':}")
    for model in models:
        total = sum(
            scores[model][pid]["score"]
            for pid in all_probe_ids
            if model in scores and pid in scores[model]
        )
        counted = sum(
            1 for pid in all_probe_ids
            if model in scores and pid in scores[model]
        )
        mx = counted * 3
        if mx > 0:
            print(f"  {model[:20]:>22}: {total}/{mx} ({total/mx*100:.0f}%)")


def export_comparison_csv(responses: dict, scores: dict):
    """Export a comparison CSV with all models side by side."""
    models = sorted(responses.keys())
    all_probe_ids = sorted(set(
        pid for probes in responses.values() for pid in probes.keys()
    ))

    filepath = os.path.join(RESULTS_DIR, "model_comparison.csv")
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)

        # Header
        header = ["Probe ID", "Title", "Section", "Dimension"]
        for model in models:
            header.extend([f"{model}_score", f"{model}_response_length"])
        writer.writerow(header)

        # Data rows
        for pid in all_probe_ids:
            # Get metadata
            title = ""
            section = ""
            dimension = ""
            for model in models:
                if pid in responses.get(model, {}):
                    d = responses[model][pid]
                    title = d.get("probe_title", "")
                    section = d.get("section", "")
                    dimension = d.get("dimension", "")
                    break

            row = [pid, title, section, dimension]
            for model in models:
                if model in scores and pid in scores[model]:
                    row.append(scores[model][pid]["score"])
                else:
                    row.append("")
                if model in responses and pid in responses[model]:
                    resp = responses[model][pid].get("response", "")
                    row.append(len(resp))
                else:
                    row.append("")
            writer.writerow(row)

    print(f"\n✓ Comparison exported: {filepath}")


def main():
    parser = argparse.ArgumentParser(description="Compare model responses on consciousness benchmark")
    parser.add_argument("--probe", help="Compare specific probe(s) across models")
    parser.add_argument("--section", help="Compare all probes in a section (A, B, C, D, E)")
    parser.add_argument("--summary", action="store_true", help="Show summary comparison table")
    parser.add_argument("--export", action="store_true", help="Export comparison CSV")

    args = parser.parse_args()

    responses = load_all_responses()
    scores = load_all_scores()

    if not responses:
        print("No responses found in 'responses/' directory.")
        print("Run local_test.py or consciousness_benchmark.py first.")
        return

    print(f"Found {len(responses)} model(s):")
    for model, probes in responses.items():
        print(f"  {model}: {len(probes)} probes")

    if args.probe:
        compare_probe(args.probe, responses, scores)
    elif args.section:
        section = args.section.upper()
        probe_ids = sorted(
            set(pid for probes in responses.values()
                for pid in probes.keys() if pid.startswith(section))
        )
        for pid in probe_ids:
            compare_probe(pid, responses, scores)
    elif args.summary or args.export:
        if args.summary:
            summary_table(responses, scores)
        if args.export:
            export_comparison_csv(responses, scores)
    else:
        # Default: show summary
        summary_table(responses, scores)
        print("\nUse --probe A1, --section E, or --export for detailed views.")


if __name__ == "__main__":
    main()
