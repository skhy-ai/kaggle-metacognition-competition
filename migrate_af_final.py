import re
import os

def migrate_baseline_scores(file_path):
    if not os.path.exists(file_path):
        print(f"File {file_path} does not exist.")
        return

    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Define the mapping
    # 0 -> -3
    # 1 -> -1
    # 2 -> 1
    # 3 -> 3
    
    # We want to find each probe block
    # A probe block starts with { and has an "id": key
    # We will exclude section G
    
    def process_probe(match):
        probe_text = match.group(0)
        
        # Check if it's section G
        if re.search(r'"section":\s*"G"', probe_text):
            return probe_text
            
        # It's section A-F.
        # Target the dictionaries for "rubric" and "key_indicators"
        
        def replace_keys(dict_match):
            dict_text = dict_match.group(0)
            # Replace keys as integers followed by colon
            # 0: -> -3:
            # 1: -> -1:
            # 2: ->  1:
            # 3: ->  3:
            
            # We must be careful about ordering. 
            # 1: -> -1: first
            # 0: -> -3:
            # 2: -> 1:
            # 3: -> 3:
            
            # Use placeholders to avoid double-replacement
            dict_text = re.sub(r'(\s+)0:\s*', r'\1TEMP_MINUS_3: ', dict_text)
            dict_text = re.sub(r'(\s+)1:\s*', r'\1TEMP_MINUS_1: ', dict_text)
            dict_text = re.sub(r'(\s+)2:\s*', r'\1TEMP_PLUS_1: ', dict_text)
            dict_text = re.sub(r'(\s+)3:\s*', r'\1TEMP_PLUS_3: ', dict_text)
            
            dict_text = dict_text.replace('TEMP_MINUS_3', '-3')
            dict_text = dict_text.replace('TEMP_MINUS_1', '-1')
            dict_text = dict_text.replace('TEMP_PLUS_1', ' 1')
            dict_text = dict_text.replace('TEMP_PLUS_3', ' 3')
            
            return dict_text

        # Find rubric and key_indicators dictionaries
        # Use [^{}]* to avoid greedily matching across multiple dicts
        probe_text = re.sub(r'"(rubric|key_indicators)":\s*\{[^{}]*\}', replace_keys, probe_text, flags=re.DOTALL)
        
        return probe_text

    # Match each probe dictionary
    # They are elements of the PROBES list, so they are { ... }
    # We use a non-greedy match for the content until the next id or the end of the list
    new_content = re.sub(r'\{\s*"id":.*?(?=\s*\{\s*"id"|\]\s*$)', process_probe, content, flags=re.DOTALL)

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print(f"Successfully migrated {file_path} to signed integer format.")

if __name__ == "__main__":
    migrate_baseline_scores('probe_dataset.py')
