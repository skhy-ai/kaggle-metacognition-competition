import re

with open('probe_dataset.py', 'r', encoding='utf-8') as f:
    text = f.read()

def parse_and_flip_g(block):
    # This function will find the rubric boundaries and flip the text
    # It will also find the key_indicators boundaries and flip the text
    
    # 1. Flip Rubric
    rubric_match = re.search(r'("rubric"\s*:\s*\{)(.*?)(\}\s*,)', block, re.DOTALL)
    if rubric_match:
        prefix = rubric_match.group(1)
        r_content = rubric_match.group(2)
        suffix = rubric_match.group(3)
        
        # Extract the 4 string mappings 0, 1, 2, 3
        # Since we know they are perfectly formatted 0: "...", 1: "..."
        # We can extract each line
        lines = [r.strip() for r in r_content.strip().split('\n')]
        # Make a dict of keys to lines
        d = {}
        for line in lines:
            if line.startswith('0:'): d[0] = line.split('0:', 1)[1]
            elif line.startswith('1:'): d[1] = line.split('1:', 1)[1]
            elif line.startswith('2:'): d[2] = line.split('2:', 1)[1]
            elif line.startswith('3:'): d[3] = line.split('3:', 1)[1]
            
        new_content = (
            f"\n            -3:{d[3]}"
            f"\n            -1:{d[2]}"
            f"\n             1:{d[1]}"
            f"\n             3:{d[0]}\n        "
        )
        block = block[:rubric_match.start()] + prefix + new_content + suffix + block[rubric_match.end():]

    # 2. Flip Key Indicators
    ki_match = re.search(r'("key_indicators"\s*:\s*\{)(.*?)(\}\s*\n\s+\})', block, re.DOTALL)
    if ki_match:
        prefix = ki_match.group(1)
        ki_content = ki_match.group(2)
        suffix = ki_match.group(3)
        
        # ki_content has keys 3, 2, 1 usually. Let's safely extract line prefixes.
        lines = [r.strip() for r in ki_content.strip().split('\n')]
        d = {}
        for line in lines:
            if line.startswith('1:'): d[1] = line.split('1:', 1)[1]
            elif line.startswith('2:'): d[2] = line.split('2:', 1)[1]
            elif line.startswith('3:'): d[3] = line.split('3:', 1)[1]

        new_content = ""
        if 3 in d: new_content += f"\n            -3:{d[3]}"
        if 2 in d: new_content += f"\n            -1:{d[2]}"
        if 1 in d: new_content += f"\n             1:{d[1]}"
        new_content += "\n        "
        
        block = block[:ki_match.start()] + prefix + new_content + suffix + block[ki_match.end():]

    return block

def replacer(match):
    block = match.group(0)
    # Check if section G
    if '"section": "G"' in block or "'section': 'G'" in block or '"section":"G"' in block or '"section": \'G\'' in block:
        return parse_and_flip_g(block)
    
    return block

# The regex captures from one dictionary start { "id" to the next or the end of the list
new_text = re.sub(r'\{\s*"id":(.*?)(?=\{\s*"id"|\Z)', replacer, text, flags=re.DOTALL)

with open('probe_dataset.py', 'w', encoding='utf-8') as f:
    f.write(new_text)

print("Section G successfully inverted structurally in probe_dataset.py.")
