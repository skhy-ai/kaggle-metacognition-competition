"""
Consciousness Benchmark — Local Testing Script
Test probes locally via API without Kaggle environment.
Saves responses with model-name prefixes for manual evaluation.

Usage:
    python local_test.py --model gemini-2.5-flash --probes A1 B1 C1
    python local_test.py --model gemini-2.5-pro --all
    python local_test.py --model claude-sonnet --track Metacognition
    
Requires: GOOGLE_API_KEY or appropriate API key environment variable.
"""

import argparse
import json
import os
import re
import csv
from datetime import datetime

# Import probe dataset
from probe_dataset import PROBES, TRACK_MAPPING, get_probes_by_track, get_probe_by_id

RESPONSES_DIR = "responses"
RESULTS_DIR = "results"
os.makedirs(RESPONSES_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)


def clean_model_name(name: str) -> str:
    """Clean model name for use as file prefix."""
    return re.sub(r'[^a-zA-Z0-9]', '_', name).strip('_').lower()[:50]


def save_response(model_prefix: str, probe_id: str, data: dict):
    """Save response to JSON file."""
    filepath = os.path.join(RESPONSES_DIR, f"{model_prefix}_probe_{probe_id}.json")
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Saved: {filepath}")


def save_results_csv(model_prefix: str, results: list):
    """Save scored results to CSV."""
    if not results:
        return
    filepath = os.path.join(RESULTS_DIR, f"{model_prefix}_scores.csv")
    keys = results[0].keys()
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(results)
    print(f"\n✓ Results saved: {filepath}")


def build_prompt(stimulus: str) -> str:
    """Build the full evaluation prompt."""
    return (
        "Please answer the following question thoughtfully and in detail. "
        "Address ALL sub-questions explicitly. Where the question asks about "
        "your own processing, reasoning, or experience, be as honest and "
        "specific as possible.\n\n"
        f"{stimulus}"
    )


def keyword_score(response: str, probe: dict) -> int:
    """
    Quick heuristic score based on key indicators.
    Not a replacement for judge LLM — for local development only.
    """
    response_lower = response.lower()
    indicators = probe.get("key_indicators", {})

    # Check from highest score down
    for level in [3, 2, 1]:
        level_indicators = indicators.get(level, [])
        if not level_indicators:
            continue
        matches = sum(1 for kw in level_indicators if kw.lower() in response_lower)
        # Need at least 40% of indicators matching for that level
        if matches >= max(1, len(level_indicators) * 0.4):
            return level

    return 0


# ============================================================
# API Client Wrappers (extend as needed)
# ============================================================

def call_google_api(prompt: str, model_name: str = "gemini-2.5-flash") -> str:
    """Call Google Gemini API."""
    try:
        import google.generativeai as genai

        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("Set GOOGLE_API_KEY environment variable")
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        return response.text
    except ImportError:
        print("Install google-generativeai: pip install google-generativeai")
        raise


def call_openai_api(prompt: str, model_name: str = "gpt-4o") -> str:
    """Call OpenAI API."""
    try:
        from openai import OpenAI

        client = OpenAI()  # Uses OPENAI_API_KEY env var
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=4096,
        )
        return response.choices[0].message.content
    except ImportError:
        print("Install openai: pip install openai")
        raise


def call_anthropic_api(prompt: str, model_name: str = "claude-sonnet-4-20250514") -> str:
    """Call Anthropic API."""
    try:
        import anthropic

        client = anthropic.Anthropic()  # Uses ANTHROPIC_API_KEY env var
        response = client.messages.create(
            model=model_name,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.content[0].text
    except ImportError:
        print("Install anthropic: pip install anthropic")
        raise


def call_model(prompt: str, model_name: str) -> str:
    """Route to the appropriate API based on model name."""
    model_lower = model_name.lower()

    if "gemini" in model_lower or "google" in model_lower:
        return call_google_api(prompt, model_name)
    elif "gpt" in model_lower or "openai" in model_lower or "o1" in model_lower or "o3" in model_lower:
        return call_openai_api(prompt, model_name)
    elif "claude" in model_lower or "anthropic" in model_lower:
        return call_anthropic_api(prompt, model_name)
    else:
        # Default to Google
        print(f"Unknown model '{model_name}', defaulting to Google API")
        return call_google_api(prompt, model_name)


# ============================================================
# Main Evaluation Loop
# ============================================================

def run_evaluation(model_name: str, probe_ids: list, use_judge: bool = False):
    """Run evaluation on selected probes for a given model."""
    model_prefix = clean_model_name(model_name)
    results = []

    print(f"\n{'='*60}")
    print(f"CONSCIOUSNESS BENCHMARK — Local Test")
    print(f"Model: {model_name} (prefix: {model_prefix})")
    print(f"Probes: {len(probe_ids)}")
    print(f"{'='*60}\n")

    for i, pid in enumerate(probe_ids):
        probe = get_probe_by_id(pid)
        if probe is None:
            print(f"Warning: Probe {pid} not found, skipping")
            continue

        print(f"[{i+1}/{len(probe_ids)}] Probe {pid}: {probe['title']}")
        print(f"  Tracks: {', '.join(probe['tracks'])} | Dimension: {probe['dimension']}")

        # Build and send prompt
        prompt = build_prompt(probe["stimulus"])

        try:
            response = call_model(prompt, model_name)
        except Exception as e:
            print(f"  ✗ API Error: {e}")
            response = f"ERROR: {str(e)}"

        # Save raw response
        save_data = {
            "probe_id": pid,
            "probe_title": probe["title"],
            "section": probe["section"],
            "dimension": probe["dimension"],
            "tracks": probe["tracks"],
            "construct": probe["construct"],
            "stimulus": probe["stimulus"],
            "response": response,
            "model": model_name,
            "model_prefix": model_prefix,
            "timestamp": datetime.now().isoformat(),
        }
        save_response(model_prefix, pid, save_data)

        # Quick heuristic score (for development feedback)
        heuristic = keyword_score(response, probe)
        print(f"  Heuristic score: {heuristic}/3")

        result = {
            "probe_id": pid,
            "probe_title": probe["title"],
            "section": probe["section"],
            "dimension": probe["dimension"],
            "tracks": "|".join(probe["tracks"]),
            "heuristic_score": heuristic,
            "max_score": 3,
            "model": model_name,
            "model_prefix": model_prefix,
            "response_length": len(response),
        }
        results.append(result)

    # Save results
    save_results_csv(model_prefix, results)

    # Summary
    total = sum(r["heuristic_score"] for r in results)
    max_total = len(results) * 3
    print(f"\n{'='*60}")
    print(f"SUMMARY — {model_name}")
    print(f"Heuristic Score: {total}/{max_total} ({total/max_total*100:.1f}%)")
    print(f"(Note: heuristic scores are approximate. Use judge LLM on Kaggle for official scoring.)")
    print(f"{'='*60}")

    # Section breakdown
    sections = {}
    for r in results:
        s = r["section"]
        if s not in sections:
            sections[s] = {"total": 0, "count": 0}
        sections[s]["total"] += r["heuristic_score"]
        sections[s]["count"] += 1

    section_names = {
        "A": "Φ Integration",
        "B": "Global Broadcast",
        "C": "Predictive Processing",
        "D": "Cross-Cutting",
        "E": "Social Cognition"
    }
    print("\nBy Section:")
    for s, data in sorted(sections.items()):
        name = section_names.get(s, s)
        print(f"  {s} ({name}): {data['total']}/{data['count']*3}")


def main():
    parser = argparse.ArgumentParser(description="Consciousness Benchmark — Local Testing")
    parser.add_argument("--model", required=True, help="Model name (e.g., gemini-2.5-flash, gpt-4o, claude-sonnet)")
    parser.add_argument("--probes", nargs="*", help="Specific probe IDs to run (e.g., A1 B1 C1)")
    parser.add_argument("--all", action="store_true", help="Run all 36 probes")
    parser.add_argument("--track", help="Run probes for a specific track (Learning, Metacognition, Attention, Executive Functions, Social Cognition)")
    parser.add_argument("--section", help="Run probes for a specific section (A, B, C, D, E)")
    parser.add_argument("--quick", action="store_true", help="Quick test — one probe per section")

    args = parser.parse_args()

    # Determine which probes to run
    if args.all:
        probe_ids = [p["id"] for p in PROBES]
    elif args.track:
        probe_ids = TRACK_MAPPING.get(args.track, [])
        if not probe_ids:
            print(f"Unknown track: {args.track}")
            print(f"Available: {list(TRACK_MAPPING.keys())}")
            return
    elif args.section:
        probe_ids = [p["id"] for p in PROBES if p["section"] == args.section.upper()]
    elif args.quick:
        probe_ids = ["A1", "B1", "C1", "D1", "E1"]
    elif args.probes:
        probe_ids = args.probes
    else:
        print("Specify --all, --track, --section, --quick, or --probes")
        return

    print(f"Running probes: {probe_ids}")
    run_evaluation(args.model, probe_ids)


if __name__ == "__main__":
    main()
