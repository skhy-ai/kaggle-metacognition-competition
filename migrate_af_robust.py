import re

def migrate_baseline_scores(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Find the sections. We want to skip section G which is already converted.
    # The structure of PROBES is a list of dictionaries.
    
    # Let's split by probe entry.
    # Probes normally start with { and have an "id": "A1" etc.
    probe_blocks = re.findall(r'(\{\s*"id":\s*".*?".*?\}\s*,)', content, re.DOTALL)
    
    # If the above fails, just go through everything.
    
    def replacer(match):
        block = match.group(0)
        # Check section
        # Section G is already done
        if '"section": "G"' in block or "'section': 'G'" in block or '"section":"G"' in block:
            return block
        
        # In sections A-F
        # Mapping: 0 -> -3, 1 -> -1, 2 -> 1, 3 -> 3
        # Be careful not to replace text inside strings
        
        # Replacement for rubric keys and indicator keys
        # We look for: (start or space or newline) (0,1,2,3) : (space or quote or bracket)
        # Rubric: 0: "..."
        # Indicators: 3: ["...", "..."]
        
        # Replacement order to avoid collisions: 2->temp, 1->-1, 0->-3, temp->1, 3->3
        # But we can just use re.sub with specific boundaries
        
        # Replace rubric keys exclusively
        block = re.sub(r'(\s+)0:\s*\"', r'\1-3: "', block)
        block = re.sub(r'(\s+)1:\s*\"', r'\1-1: "', block)
        block = re.sub(r'(\s+)2:\s*\"', r'\1 1: "', block)
        block = re.sub(r'(\s+)3:\s*\"', r'\1 3: "', block)

        # Replace key_indicator keys exclusively
        block = re.sub(r'(\s+)0:\s*\[', r'\1-3: [', block)
        block = re.sub(r'(\s+)1:\s*\[', r'\1-1: [', block)
        block = re.sub(r'(\s+)2:\s*\[', r'\1 1: [', block)
        block = re.sub(r'(\s+)3:\s*\[', r'\1 3: [', block)
        
        return block

    # Match each dict entry in PROBES
    new_content = re.sub(r'\{\s*"id":(.*?)(?=\{\s*"id"|\])', replacer, content, flags=re.DOTALL)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)

if __name__ == "__main__":
    migrate_baseline_scores('probe_dataset.py')
    print("Migrated A-F scores successfully.")
