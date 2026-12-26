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
                if '# 2. Judge the combined multi-turn response' in line:
                    new_source.append("    # 2. Judge the combined multi-turn response: Self-Evaluation + Random External\n")
                    new_source.append("    import random\n")
                    new_source.append("    available_judges = list(kbench.llms.keys()) if hasattr(kbench, 'llms') else []\n")
                    new_source.append("    model_name = getattr(llm, 'model_name', str(llm))\n")
                    new_source.append("    valid_judges = [j for j in available_judges if j != model_name]\n")
                    new_source.append("    if not valid_judges:\n")
                    new_source.append("        valid_judges = available_judges\n\n")
                    new_source.append("    random_judge_name = random.choice(valid_judges) if valid_judges else model_name\n")
                    new_source.append("    \n")
                    new_source.append("    self_judge = llm\n")
                    new_source.append("    external_judge = kbench.llms.get(random_judge_name, llm)\n\n")
                    
                    # skip old judge instantiation logic
                    while i < len(lines) and 'judge_prompt =' not in lines[i]:
                        i += 1
                        
                    # append the judge prompt setup
                    while i < len(lines) and 'with kbench.chats.new' not in lines[i]:
                        new_source.append(lines[i])
                        i += 1
                        
                    # Now we replace the chats loop
                    new_source.append("    # Self Evaluation\n")
                    new_source.append("    with kbench.chats.new(f\"judge_self_{probe_id}\"):\n")
                    new_source.append("        self_result = self_judge.prompt(judge_prompt, schema=ProbeScore)\n")
                    new_source.append("        self_score = max(-3, min(3, self_result.score))\n\n")
                    new_source.append("    # External Evaluation\n")
                    new_source.append("    with kbench.chats.new(f\"judge_ext_{probe_id}_{random_judge_name}\"):\n")
                    new_source.append("        ext_result = external_judge.prompt(judge_prompt, schema=ProbeScore)\n")
                    new_source.append("        ext_score = max(-3, min(3, ext_result.score))\n\n")
                    new_source.append("    avg_score = (self_score + ext_score) / 2\n")
                    new_source.append("    is_correct = bool(avg_score > 0)\n")
                    new_source.append("    \n")
                    new_source.append("    kbench.assertions.assert_true(\n")
                    new_source.append("        is_correct,\n")
                    new_source.append("        expectation=f\"The model should score positively (> 0) on probe {probe_id}.\"\n")
                    new_source.append("    )\n")
                    new_source.append("    \n")
                    new_source.append("    return {\n")
                    new_source.append("        \"probe_id\": probe_id,\n")
                    new_source.append("        \"is_correct\": is_correct,\n")
                    new_source.append("        \"score\": avg_score,\n")
                    new_source.append("        \"raw_score\": avg_score,\n")
                    new_source.append("        \"model_evaluated\": model_name,\n")
                    new_source.append("        \"model_response\": combined_transcript,\n")
                    new_source.append("        \"self_judge_score\": self_score,\n")
                    new_source.append("        \"self_judge_reasoning\": self_result.reasoning,\n")
                    new_source.append("        \"external_judge_model\": random_judge_name,\n")
                    new_source.append("        \"external_judge_score\": ext_score,\n")
                    new_source.append("        \"external_judge_reasoning\": ext_result.reasoning\n")
                    new_source.append("    }\n")
                    break
                else:
                    new_source.append(line)
                i += 1
            cell['source'] = new_source
            
        elif 'JUDGE_MODEL_KEYS =' in source_str:
            # Patch the top-level execution cell
            new_source = []
            skip = False
            for line in cell['source']:
                if 'ALL_JUDGES =' in line or skip:
                    if 'ALL_JUDGES =' in line:
                        new_source.append("TOP_10_MODELS = [kbench.llms[key] for key in JUDGE_MODEL_KEYS if key in kbench.llms]\n")
                        new_source.append("print(f\"\\nEvaluating {len(TOP_10_MODELS)} top models as subjects:\")\n")
                        new_source.append("for m in TOP_10_MODELS:\n")
                        new_source.append("    print(f\"  - {getattr(m, 'model_name', str(m))}\")\n\n")
                        new_source.append("consciousness_benchmark.run(TOP_10_MODELS, probe_df)\n")
                        skip = True
                else:
                    new_source.append(line)
            cell['source'] = new_source

with open(nb_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=1)

print("Notebook updated for self-eval + random external + top 10 models.")
