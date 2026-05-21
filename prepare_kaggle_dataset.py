import os
import urllib.request
import json
import time
import random

# Optimized urls using raw /source/ or /original/ where possible to avoid thumb-engine 429s
IMAGES = {
    "V1": "https://upload.wikimedia.org/wikipedia/commons/5/55/Kanizsa_triangle.svg",
    "V2": "https://upload.wikimedia.org/wikipedia/commons/b/b5/Rubin2.jpg",
    "V3": "https://upload.wikimedia.org/wikipedia/commons/e/ec/Mona_Lisa%2C_by_Leonardo_da_Vinci%2C_from_C2RMF_retouched.jpg",
    "V4": "https://upload.wikimedia.org/wikipedia/commons/f/f4/M%C3%BCller-Lyer_illusion.svg",
    "V5": "https://upload.wikimedia.org/wikipedia/en/a/a8/The_Dress_%28viral_phenomenon%29.png",
    "V6": "https://upload.wikimedia.org/wikipedia/commons/7/70/Rorschach_blot_01.jpg",
    "V7": "https://upload.wikimedia.org/wikipedia/commons/f/f4/Penrose_triangle.svg",
    "V8": "https://upload.wikimedia.org/wikipedia/commons/8/84/Poiuyt.svg",
    "V9": "https://upload.wikimedia.org/wikipedia/commons/b/be/HermannGrid.svg",
    "V10": "https://upload.wikimedia.org/wikipedia/commons/e/e0/Ebbinghaus_Illusion.svg",
    "V11": "https://upload.wikimedia.org/wikipedia/commons/7/7f/Change_blindness_illusion.gif"
}

DATASET_DIR = "visual_probes_dataset"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

def prepare_dataset():
    if not os.path.exists(DATASET_DIR):
        os.makedirs(DATASET_DIR)

    metadata_lines = ["probe_id,filename,url"]

    for probe_id, url in IMAGES.items():
        ext = "svg" if ".svg" in url else "png" if ".png" in url else "gif" if ".gif" in url else "jpg"
        filename = f"{probe_id}.{ext}"
        filepath = os.path.join(DATASET_DIR, filename)

        if os.path.exists(filepath):
            print(f"Skipping {probe_id} (already exists)")
            metadata_lines.append(f"{probe_id},{filename},{url}")
            continue

        print(f"Downloading {probe_id}...")
        try:
            # High-politeness delay
            time.sleep(5) 
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=30) as response:
                with open(filepath, "wb") as f:
                    f.write(response.read())
            metadata_lines.append(f"{probe_id},{filename},{url}")
            print(f"  Saved {filename}")
        except Exception as e:
            print(f"  Error {probe_id}: {e}")

    with open(os.path.join(DATASET_DIR, "metadata.csv"), "w") as f:
        f.write("\n".join(metadata_lines))
    print("\nDataset generation attempt complete.")

if __name__ == "__main__":
    prepare_dataset()
