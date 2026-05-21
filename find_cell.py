import json

def find_cell_with_text(path, search_text):
    with open(path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    for i, cell in enumerate(nb['cells']):
        source = "".join(cell.get('source', []))
        if search_text in source:
            print(f"FOUND at index {i} ({cell['cell_type']})")
            print("SOURCE:")
            print(source)
            print("-" * 40)

if __name__ == "__main__":
    find_cell_with_text('consciousness_benchmark_notebook.ipynb', 'visual_probe_kanizsa')
