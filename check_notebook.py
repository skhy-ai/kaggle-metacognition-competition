import json

with open('consciousness_benchmark_notebook.ipynb', encoding='utf-8') as f:
    nb = json.load(f)

cells = nb['cells']
md_cells = [c for c in cells if c['cell_type'] == 'markdown']
code_cells = [c for c in cells if c['cell_type'] == 'code']

print(f"Total cells: {len(cells)}")
print(f"Markdown: {len(md_cells)}, Code: {len(code_cells)}")
print()

for i, c in enumerate(cells):
    ctype = c['cell_type'][:4]
    first_line = c['source'].split('\n')[0][:80] if c['source'] else "(empty)"
    # Sanitize for Windows cp1252
    safe_line = first_line.encode('ascii', 'replace').decode('ascii')
    print(f"  Cell {i:2d} [{ctype}] {safe_line}")
