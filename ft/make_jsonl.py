import json

examples = [
    {
        "messages": [
            {"role": "system", "content": "You are a domain expert assistant."},
            {"role": "user", "content": "Summarize this case: ..."},
            {"role": "assistant", "content": "Here’s a structured summary..."}
        ]
    }
]

with open("data/finetune/train.jsonl", "w", encoding="utf-8") as f:
    for ex in examples:
        f.write(json.dumps(ex, ensure_ascii=False) + "\n")
