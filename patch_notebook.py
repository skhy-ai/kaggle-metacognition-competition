import json

nb_path = 'kaggle-benchmarks-open-consciousness-benchmarks(1).ipynb'

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

for cell in nb['cells']:
    if cell['cell_type'] == 'code':
        source_str = "".join(cell['source'])
        
        # Patch the evaluate_and_judge_probe function
        if 'def evaluate_and_judge_probe' in source_str:
            new_source = []
            lines = cell['source']
            i = 0
            while i < len(lines):
                line = lines[i]
                if '# 2. Judge the combined multi-turn response using multiple models' in line or '# 2. Judge the combined multi-turn response' in line:
                    new_source.append("    # 2. Judge the combined multi-turn response using a single random judge\n")
                    new_source.append("    import random\n")
                    new_source.append("    if judges is None:\n")
                    new_source.append("        available_judges = list(kbench.llms.keys())\n")
                    new_source.append("    elif not isinstance(judges, (list, tuple)):\n")
                    new_source.append("        available_judges = [judges]\n")
                    new_source.append("    else:\n")
                    new_source.append("        available_judges = judges\n\n")
                    new_source.append("    model_name = getattr(llm, 'model_name', str(llm))\n")
                    new_source.append("    valid_judges = [j for j in available_judges if j != model_name]\n")
                    new_source.append("    if not valid_judges:\n")
                    new_source.append("        valid_judges = available_judges\n\n")
                    new_source.append("    random_judge_name = random.choice(valid_judges)\n")
                    new_source.append("    judge = kbench.llms[random_judge_name]\n\n")
                    
                    # skip old judge instantiation
                    while i < len(lines) and 'judge_prompt =' not in lines[i]:
                        i += 1
                        
                    # find the judge prompt setup
                    while i < len(lines) and 'scores =' not in lines[i]:
                        new_source.append(lines[i])
                        i += 1
                        
                    # Now we replace the for loop and aggregation
                    new_source.append("    with kbench.chats.new(f\"judge_{probe_id}_{random_judge_name}\"):\n")
                    new_source.append("        judge_result = judge.prompt(judge_prompt, schema=ProbeScore)\n")
                    new_source.append("        score_val = max(-3, min(3, judge_result.score))\n\n")
                    new_source.append("    is_correct = bool(score_val > 0)\n")
                    new_source.append("    \n")
                    new_source.append("    kbench.assertions.assert_true(\n")
                    new_source.append("        is_correct,\n")
                    new_source.append("        expectation=f\"The model should score positively (> 0) on probe {probe_id}.\"\n")
                    new_source.append("    )\n")
                    new_source.append("    \n")
                    new_source.append("    return {\n")
                    new_source.append("        \"probe_id\": probe_id,\n")
                    new_source.append("        \"is_correct\": is_correct,\n")
                    new_source.append("        \"score\": score_val,\n")
                    new_source.append("        \"raw_score\": score_val,\n")
                    new_source.append("        \"model_evaluated\": model_name,\n")
                    new_source.append("        \"model_response\": combined_transcript,\n")
                    new_source.append("        \"judge_model\": random_judge_name,\n")
                    new_source.append("        \"judge_reasoning\": judge_result.reasoning,\n")
                    new_source.append("        \"judge_evidence\": judge_result.key_evidence,\n")
                    new_source.append("        \"judge_scores\": [score_val]\n")
                    new_source.append("    }\n")
                    break
                else:
                    new_source.append(line)
                i += 1
            cell['source'] = new_source
            
        elif 'JUDGE_MODEL_KEYS =' in source_str:
            # Patch the cell that instantiates ALL_JUDGES
            new_source = []
            for line in cell['source']:
                if 'ALL_JUDGES = [' in line:
                    new_source.append("ALL_JUDGES = JUDGE_MODEL_KEYS  # Pass strings instead of instantiated models\n")
                elif 'print(f"\\nInstantiated {len(ALL_JUDGES)} judge(s):")' in line:
                    new_source.append("print(f\"\\nAvailable judge models {len(ALL_JUDGES)}:\")\n")
                elif 'name = getattr(j, \'model_name\', str(j))' in line:
                    pass
                elif 'print(f"  - {name}")' in line:
                    new_source.append("for j in ALL_JUDGES:\n")
                    new_source.append("    print(f\"  - {j}\")\n")
                elif 'for j in ALL_JUDGES:' in line:
                    pass
                else:
                    new_source.append(line)
            cell['source'] = new_source

with open(nb_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print("Notebook updated.")
