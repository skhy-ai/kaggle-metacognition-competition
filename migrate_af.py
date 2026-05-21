import re

def migrate_baseline_scores(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # We need to find each probe block and check its section
    # If section is A-F, we perform the mapping
    
    def remap_block(match):
        block = match.group(0)
        # Identify section
        section_match = re.search(r'"section":\s*"([A-F])"', block)
        if not section_match:
            return block # Section G or other
        
        # We are in A-F. 
        # Remap Rubric keys
        # Use regex to find number keys followed by colon. 
        # Be careful not to replace text content. 
        # Rubric logic:
        # 0: -> -3:
        # 1: -> -1:
        # 2: -> 1:
        # 3: -> 3:
        
        # Key Indicators logic:
        # 3: -> 3:
        # 2: -> 1:
        # 1: -> -1:
        # 0: -> -3: (if exists)
        
        # Strategy: Search specifically for the dictionary key patterns:
        # "\n            0: "
        # "\n            1: "
        # "\n            2: "
        # "\n            3: "
        # and Indicator keys which are often on same line or start of line.
        
        # We must process keys in an order that doesn't overwrite newly changed ones.
        # Temp placeholders or unique mapping.
        
        # 1. 0 -> -3
        block = re.sub(r'(\n\s+)0:\s*\"', r'\1-3: "', block)
        block = re.sub(r'(\n\s+)0:\s*\[', r'\1-3: [', block)
        
        # 2. 1 -> -1
        block = re.sub(r'(\n\s+)1:\s*\"', r'\1-1: "', block)
        block = re.sub(r'(\n\s+)1:\s*\[', r'\1-1: [', block)
        
        # 3. 2 -> 1
        block = re.sub(r'(\n\s+)2:\s*\"', r'\1 1: "', block)
        block = re.sub(r'(\n\s+)2:\s*\[', r'\1 1: [', block)
        
        # 4. 3 -> 3 (effectively no change but keep spacing consistent)
        block = re.sub(r'(\n\s+)3:\s*\"', r'\1 3: "', block)
        block = re.sub(r'(\n\s+)3:\s*\[', r'\1 3: [', block)
        
        return block

    # Match each dict entry in PROBES
    new_content = re.sub(r'\{\s*"id":(.*?)(?=\{\s*"id"|\])', remap_block, content, flags=re.DOTALL)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)

if __name__ == "__main__":
    migrate_baseline_scores('probe_dataset.py')
    print("Migrated A-F scores to signed integer format.")
