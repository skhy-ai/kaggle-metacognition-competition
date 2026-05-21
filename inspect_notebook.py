import json

def inspect_nb(path):
    with open(path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    for i, cell in enumerate(nb['cells']):
        source = "".join(cell.get('source', []))
        print(f"CELL {i} [{cell['cell_type']}]")
        print(source[:100].replace('\n', '\\n'))
        print("-" * 40)

if __name__ == "__main__":
    inspect_nb('consciousness_benchmark_notebook.ipynb')
