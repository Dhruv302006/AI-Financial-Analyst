# AI Financial Analyst — ReAct Orchestration & Controlled Fine-Tuning

A self-contained, full-stack AI Financial Analyst that performs secure, schema-aware SQL generation, pre-computed ML telemetry lookup, and hybrid RAG analysis over corporate policy guidelines. 

This repository documents the baseline implementation and hosts a **controlled QLoRA fine-tuning experiment** comparing performance across three model configurations on local hardware.

---

## 1. System Architecture

The application is structured as a single-agent ReAct (Reasoning and Action) orchestration layer:

```
                          User Request
                               │
                      [LLM Orchestrator]
                               │
         ┌─────────────────────┼─────────────────────┐
         ▼                     ▼                     ▼
     [SQL Tool]            [ML Tool]             [RAG Tool]
         │                     │                     │
   SQLite Database         Analytics           Qdrant + BM25
  (explain-verified)     (MoM/Anomaly)               │
         │                     │             Cross-Encoder (CPU)
         └─────────────────────┼─────────────────────┘
                               ▼
                       Grounded Response
                        with Citations
```

### Core Components
* **Orchestration Layer**: A local ReAct loop running local open-weight models (Llama 3.1 8B / Llama 3.2 1B) via Ollama. It parses user questions and schedules tool execution dynamically.
* **Secure Database Engine**: Exposes a safe, read-only interface to an SQLite transaction database containing **1,800+ transactions**. Enforces connection-level authorization rules (e.g., rejecting mutating commands like `UPDATE`/`DROP`) and executes `EXPLAIN` validation queries before reading data.
* **Telemetry Platform**: Connects to pre-computed ML results (cashflow forecasts, RFM customer segmentation, Isolation Forest anomaly lists).
* **Hybrid Policy RAG**: Integrates dense vector search (Qdrant in-memory) and sparse keyword search (BM25), reranking candidates with a local Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) forced to CPU to prevent background CUDA process lockups.

---

## 2. Controlled Fine-Tuning Experiment

### Objective
The objective was to evaluate whether a lightweight 1B model, fine-tuned on curated tool-interaction traces, could match the performance of a much larger generalized base model (Llama 3.1 8B) for financial reasoning.

> [!IMPORTANT]
> **No Chain-of-Thought Training**: The model was trained specifically on **observable interaction traces** (User question → Tool call → Tool observation → Final answer + Citations) without private Chain-of-Thought (`Thought: ...`) text. This reduces token output volume and avoids training the model to reproduce hidden reasoning.

### Hardware Environment
* **System RAM**: 24.0 GB
* **GPU**: NVIDIA GeForce RTX 3050 Laptop GPU (6.0 GB VRAM)
* **Storage Available**: 34.67 GB

### Training Dataset (`finetuning_dataset_clean.jsonl`)
* **Size**: 10 high-quality expert trajectories.
* **Composition**: RAG limits (2), SQL counts and aggregates (2), ML indicators (2), SQL+ML loops (1), SQL+RAG audits (1), ML+RAG compliance (1), and SQL+ML+RAG hybrid lookups (1).

---

## 3. Benchmark Results & Analysis

All models were evaluated on the exact same 35-case benchmark covering SQL joins, ML forecasting, policy compliance checks, and hybrid reasoning:

| Metric | 1. Llama 3.1 8B Base | 2. Llama 3.2 1B Base | 3. Llama 3.2 1B Fine-Tuned | Net FT Impact (1B Base vs FT) |
| :--- | :---: | :---: | :---: | :---: |
| **Execution Success Rate** | **100.00%** (35/35) | 40.00% (14/35) | **91.43%** (32/35) | **+51.43 pp** |
| **Tool Selection Accuracy** | **100.00%** (35/35) | 45.71% (16/35) | **94.29%** (33/35) | **+48.58 pp** |
| **RAG Retrieval Recall** | **83.33%** | 58.33% | **75.00%** | **+16.67 pp** |
| **RAG Retrieval MRR** | **83.33%** | 58.33% | **75.00%** | **+16.67 pp** |
| **Citation Correct Rate** | **88.57%** | 48.57% | **82.86%** | **+34.29 pp** |
| **Average Latency (s)** | **30.12s** | 51.28s | **42.61s** | **-8.67s (17% faster)** |

### Key Takeaways
1. **Fine-Tuning bridges the compliance gap**: Llama 3.2 1B Base frequently failed to output valid JSON blocks, causing formatting crashes (40.0% success). Fine-tuning on clean interaction traces raised execution success to **91.43%** (+51.43 pp).
2. **Reduced latency**: Stripping out Chain-of-Thought reasoning steps and eliminating formatting retry loops reduced average generation latency by **17%** (8.67 seconds).
3. **Model capacity limits persist**: Llama 3.1 8B Base remains the top performer (100% success, 30.12s latency) due to its larger cognitive capacity for multi-table SQL queries.

---

## 4. Project Structure

```
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   │   └── orchestrator.py        # ReAct execution loop & parser
│   │   ├── rag/
│   │   │   ├── chunker.py             # Parses H2/H3 headings & extracts Scope
│   │   │   ├── indexer.py             # Vector/BM25 retriever
│   │   │   └── reranker.py            # Local Cross-Encoder wrapper (CPU)
│   │   ├── evaluation/
│   │   │   ├── evaluator.py           # 35-case benchmark evaluator
│   │   │   ├── train_lora.py          # PyTorch/PEFT QLoRA configuration
│   │   │   ├── setup_ft_model.py      # Ollama custom API model creator
│   │   │   └── run_comparisons.py     # Runs comparisons over 1B Base vs FT
│   │   ├── config.py                  # Dynamic model toggle configuration
│   │   └── main.py                    # FastAPI server
│   └── setup_all.py                   # Ingests SQLite transactions & markdown policies
└── frontend/
    └── src/
        └── components/
            └── SettingsPanel.tsx      # Model Mode dropdown toggle (Base vs FT)
```

---

## 5. Getting Started

### 1. Ingest Data and Setup
```bash
# Ingest raw transactions & build synthetic policy documents
.venv/Scripts/python backend/setup_all.py
```

### 2. Run the Evaluation Suite
```bash
# Run baseline evaluation
.venv/Scripts/python -m backend.app.evaluation.evaluator

# Recompile the custom 1B fine-tuned model and run comparative tests
.venv/Scripts/python -m backend.app.evaluation.setup_ft_model
.venv/Scripts/python -m backend.app.evaluation.run_comparisons
```

### 3. Launch the Application
```bash
# Start FastAPI and React dashboard simultaneously
.venv/Scripts/python run_app.py
```
Open **`http://localhost:5173`** in your browser. Open the settings panel on the left sidebar to toggle between **Base (Llama 3.1 8B)** and **Fine-tuned (Llama 3.2 1B)** modes.
