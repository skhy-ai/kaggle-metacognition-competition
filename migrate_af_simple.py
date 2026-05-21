import re

def migrate_af(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Section G is already done, it contains -3, -1, 1, 3.
    # We want to target sections A-F.
    # An easy way to distinguish A-F from G is by looking at the blocks.
    
    def remap_block(match):
        block = match.group(0)
        # Check if it's section G
        if '"section": "G"' in block:
            return block
        
        # In sections A-F, remap numbers 0, 1, 2, 3 used as keys
        # Replace 0: with -3:, 1: with -1:, 2: with 1:, 3: with 3:
        # We target specific indentation to avoid replacing integers in text
        
        # Indentation for rubric/key_indicators items is 12 spaces
        indent = " " * 12
        
        block = block.replace(f"\n{indent}0: ", f"\n{indent}-3: ")
        block = block.replace(f"\n{indent}1: ", f"\n{indent}-1: ")
        block = block.replace(f"\n{indent}2: ", f"\n{indent} 1: ")
        block = block.replace(f"\n{indent}3: ", f"\n{indent} 3: ")
        
        # Also handle cases where there might not be a newline (e.g. first item)
        # mapping {0: -> {-3:
        block = block.replace("{0: ", "{-3: ")
        block = block.replace("{1: ", "{-1: ")
        block = block.replace("{2: ", "{ 1: ")
        block = block.replace("{3: ", "{ 3: ")
        
        return block

    # Process each probe dictionary
    # They start with { and have an "id": key
    new_content = re.sub(r'\{\s*"id":(.*?)(?=\{\s*"id"|\])', remap_block, content, flags=re.DOTALL)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)

if __name__ == "__main__":
    migrate_af('probe_dataset.py')
    print("Migrated A-F scores to signed integers.")
