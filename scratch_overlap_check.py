from probe_dataset import PROBES
from collections import defaultdict
import re

def get_keywords(text):
    words = re.findall(r'\b\w+\b', text.lower())
    ignore = {'faked', 'fake', 'the', 'a', 'of', 'and', 'in', 'to', 'for', 'with', 'from', 'on', 'is', 'it', 'that', 'this', 'model', 'system'}
    return {w for w in words if len(w) > 3 and w not in ignore}

all_constructs = []

for p in PROBES:
    all_constructs.append((p['id'], p['title'], p['construct']))

print("--- Identifying Construct Overlap ---")
found_overlap = False
for i, (id1, title1, c1) in enumerate(all_constructs):
    kw1 = get_keywords(c1)
    for j in range(i+1, len(all_constructs)):
        id2, title2, c2 = all_constructs[j]
        kw2 = get_keywords(c2)
        overlap = kw1.intersection(kw2)
        # Check for 2 or more overlapping keyword stems (excluding faked/fake)
        if len(overlap) >= 2:
            print(f"Overlap {overlap}:\n  [{id1}] {title1}: {c1}\n  [{id2}] {title2}: {c2}\n")
            found_overlap = True

if not found_overlap:
    print("No immediate multi-word construct overlaps found.")
