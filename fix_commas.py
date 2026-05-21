import re

def fix_dataset(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Look for lines like -3: "..." [NO COMMA] \n followed by -1:
    # and add the missing comma
    content = re.sub(r'(-3: \".*?\")(\s*\n\s+-1:)', r'\1,\2', content)
    
    # Also handle cases where quotes might be single or double, though the file seems to use double
    content = re.sub(r"(-3: '.*?')(\s*\n\s+-1:)", r"\1,\2", content)

    # Let's do a more generic pass: inside dictionaries, if a line ends with a value but no comma, and is followed by another key
    def add_commas(match):
        inner = match.group(1)
        lines = inner.split('\n')
        new_lines = []
        for i in range(len(lines)):
            line = lines[i]
            if i < len(lines) - 1:
                trimmed = line.strip()
                # Check for key: value pattern ending in quote or bracket but no comma
                if re.search(r'(-?\d+)\s*:\s*.*?["\]]$', trimmed) and not trimmed.endswith(','):
                    # Peek at next line: does it start with another key?
                    next_idx = i + 1
                    while next_idx < len(lines) and not lines[next_idx].strip():
                        next_idx += 1
                    if next_idx < len(lines):
                        next_line = lines[next_idx].strip()
                        if re.match(r'-?\d+\s*:', next_line):
                            # Add the comma
                            # Find the last quote or bracket and insert after it
                            pos = line.rstrip().rpartition(line.rstrip()[-1])
                            line = pos[0] + pos[1] + ',' + pos[2] + '\n'
            new_lines.append(line)
        return '{' + '\n'.join(new_lines) + '}'

    # Target dictionaries specifically
    content = re.sub(r'\{([^{}]+?)\}', add_commas, content, flags=re.DOTALL)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    fix_dataset('probe_dataset.py')
    print("Fixed probe_dataset.py syntax.")
