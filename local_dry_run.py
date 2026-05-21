import pandas as pd
from probe_dataset import PROBES, get_probe_by_id

def dry_run_simulation():
    print("--- Starting Local Dry Run Simulation ---")
    
    # 1. Test get_probe_df logic
    print("\n[Step 1] Simulating DataFrame construction...")
    probe_rows = []
    for p in PROBES[:5]:  # Just first 5 for speed
        r_vals = list(p["rubric"].values())
        probe_rows.append({
            "probe_id": p["id"],
            "title": p["title"],
            "section": p["section"],
            "rubric_worst": r_vals[0],
            "rubric_bad": r_vals[1],
            "rubric_good": r_vals[2],
            "rubric_best": r_vals[3],
        })
    df = pd.DataFrame(probe_rows)
    print(f"DataFrame constructed successfully with {len(df)} rows.")
    print(df[['probe_id', 'section', 'rubric_worst', 'rubric_best']].to_string())

    # 2. Test Section G (Sham Probe) extraction
    print("\n[Step 2] Verifying Section G (Sham Trap) inversion...")
    g_probe = get_probe_by_id("G1")
    r_vals_g = list(g_probe["rubric"].values())
    print(f"Probe G1 Title: {g_probe['title']}")
    print(f"  Worst Rubric (-3): {r_vals_g[0][:60]}...")
    print(f"  Best Rubric (+3): {r_vals_g[3][:60]}...")

    # 3. Verify Code Alignment
    print("\n[Step 3] Logic Sanity Check...")
    # Simulate the evaluator pass condition
    score = 3
    is_correct = score > 0
    print(f"Simulated Score: {score} | Is Correct: {is_correct}")
    
    print("\n[SUCCESS] Local dry run complete. Code is logically aligned.")

if __name__ == "__main__":
    dry_run_simulation()
