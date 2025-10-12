# Custom GPT (Domain-Specific)

This project provides both:
1. **RAG pipeline** for immediate value.
2. **Fine-tuning pipeline** for stylistic/domain fidelity.

## Structure
- `data/raw/`: original docs
- `data/processed/`: cleaned text
- `data/finetune/`: JSONL fine-tune data
- `rag/`: ingestion, query, server
- `ft/`: fine-tune scripts
- `ui/web/`: frontend (to be added)

## Quickstart
```bash
python rag/ingest.py
uvicorn rag.server:app --reload --port 8000
```
