"""Quick validation script for the probe dataset."""
from probe_dataset import PROBES, TRACK_MAPPING, get_probes_by_track, get_probe_by_id
from advanced_probe_dataset import VISUAL_PROBES, MULTI_TURN_PROBES

all_probes = PROBES + VISUAL_PROBES + MULTI_TURN_PROBES

def validate():
    print(f"Total Core Probes: {len(PROBES)}")
    print(f"Total Advanced Probes: {len(VISUAL_PROBES) + len(MULTI_TURN_PROBES)}")
    print(f"Combined Total: {len(all_probes)}")
print(f"Tracks: {list(TRACK_MAPPING.keys())}")

# Count by section
sections = {}
for p in all_probes:
    s = p.get("section", "Advanced Features")
    sections[s] = sections.get(s, 0) + 1
print(f"By section: {dict(sorted(sections.items()))}")

# Count by dimension
dims = {}
for p in PROBES:
    d = p["dimension"]
    dims[d] = dims.get(d, 0) + 1
print(f"By dimension: {dims}")

# Verify all probes have required fields
required = ["id", "title", "section", "dimension", "tracks", "construct", "stimulus", "rubric"]
for p in PROBES:
    for f in required:
        assert f in p, f"Probe {p.get('id', '?')} missing field: {f}"
    assert len(p["rubric"]) == 4, f"Probe {p['id']} rubric has {len(p['rubric'])} levels, expected 4"

print(f"\n[OK] All {len(PROBES)} probes validated successfully!")

# Track coverage
print(f"\nTrack coverage:")
for track, ids in TRACK_MAPPING.items():
    print(f"  {track}: {len(ids)} probes — {ids}")

# Verify no duplicate IDs
ids = [p["id"] for p in PROBES]
assert len(ids) == len(set(ids)), f"Duplicate probe IDs found!"
print(f"\n[OK] No duplicate IDs")
