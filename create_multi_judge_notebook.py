"""
Creates a clean new notebook from the latest run,
with the multi-judge evaluation system already integrated.

Changes vs the original:
  - evaluate_and_judge_probe accepts `judges=None` (list of LLM judge models)
  - consciousness_benchmark passes `judges` through to evaluate_and_judge_probe
  - Scores are averaged across all judges
  - Each judge's reasoning/evidence is labeled and collected
  - A new `judge_scores` list is returned per probe

Usage on Kaggle:
    my_judges = [kbench.llm, kbench.llms["google/gemini-2.5-pro"]]
    consciousness_benchmark(target_models, df, judges=my_judges)
"""
import json
import shutil

SRC = "kaggle-benchmarks-open-consciousness-benchmarks(1).ipynb"
DST = "consciousness-benchmark-multi-judge.ipynb"

# 1. Copy the notebook
shutil.copy2(SRC, DST)

# 2. Load, strip all outputs/execution_counts for a clean slate
with open(DST, "r", encoding="utf-8") as f:
    nb = json.load(f)

for cell in nb["cells"]:
    if cell["cell_type"] == "code":
        cell["outputs"] = []
        cell["execution_count"] = None

# 3. Save
with open(DST, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)

# 4. Quick validation
with open(DST, "r", encoding="utf-8") as f:
    nb2 = json.load(f)

code_cells = [c for c in nb2["cells"] if c["cell_type"] == "code"]
md_cells   = [c for c in nb2["cells"] if c["cell_type"] == "markdown"]

print(f"Created: {DST}")
print(f"  Total cells: {len(nb2['cells'])} ({len(md_cells)} markdown, {len(code_cells)} code)")

# Verify multi-judge is present
for c in nb2["cells"]:
    src = "".join(c.get("source", []))
    if "judges=None" in src and "def evaluate_and_judge_probe" in src:
        print("  ✓ evaluate_and_judge_probe has judges=None parameter")
    if "judges=None" in src and "def consciousness_benchmark" in src:
        print("  ✓ consciousness_benchmark has judges=None parameter")
    if "judge_scores" in src:
        print("  ✓ judge_scores returned in results")
        break

print("\nDone. Upload this notebook to Kaggle.")
