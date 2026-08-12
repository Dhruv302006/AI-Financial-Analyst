# LoRA Fine-Tuning Effect Analysis Report

This report isolates and evaluates the specific impact of LoRA/QLoRA fine-tuning by comparing the base model against the fine-tuned model under identical constraints, using the 35-case benchmark.

---

## 1. Direct Comparison: Llama 3.2 1B Base vs 1B Fine-Tuned

| Metric | Llama 3.2 1B Base | Llama 3.2 1B Fine-Tuned | Impact of Fine-Tuning |
| :--- | :---: | :---: | :---: |
| **Execution Success Rate** | 40.00% (14/35) | **91.43%** (32/35) | **+51.43%** |
| **Tool Selection Accuracy** | 45.71% (16/35) | **94.29%** (33/35) | **+48.58%** |
| **RAG Retrieval Recall** | 58.33% | **75.00%** | **+16.67%** |
| **RAG Retrieval MRR** | 58.33% | **75.00%** | **+16.67%** |
| **Citation Correct Rate** | 48.57% | **82.86%** | **+34.29%** |
| **Average Latency (s)** | 51.28s | **42.61s** | **-8.67s (17% faster)** |

### Isolating the Fine-Tuning Effect:
* **Syntax and Compliance (Success & Tool Accuracy)**: The base Llama 3.2 1B model frequently failed to conform to the required ReAct structure, outputting conversational text or incorrect key names (e.g., calling `Name:` or `Action Input: Arguments` instead of standard fields). Fine-tuning on clean observable traces successfully hardened its output structure, yielding a **+51.43% success rate increase**.
* **Citation Adherence**: The fine-tuned model successfully learned the exact formatting syntax for RAG `[Doc: filename#Rule_ID]` and SQL `[SQL: table]` citations, resulting in a **+34.29% citation improvement**.
* **Reasoning Latency**: By removing Chain-of-Thought reasoning steps ("Thought: ...") and preventing formatting retry loops, the fine-tuned model responded **8.67 seconds faster on average**.

---

## 2. Three-Model Comparison

Comparing all evaluated model modes:

| Metric | 1. Llama 3.1 8B Base | 2. Llama 3.2 1B Base | 3. Llama 3.2 1B Fine-Tuned |
| :--- | :---: | :---: | :---: |
| **Execution Success Rate** | **100.00%** | 40.00% | 91.43% |
| **Tool Selection Accuracy** | **100.00%** | 45.71% | 94.29% |
| **RAG Retrieval Recall** | **83.33%** | 58.33% | 75.00% |
| **RAG Retrieval MRR** | **83.33%** | 58.33% | 75.00% |
| **Citation Correct Rate** | **88.57%** | 48.57% | 82.86% |
| **Average Latency (s)** | **30.12s** | 51.28s | 42.61s |

---

## 3. Key Conclusions

1. **Fine-Tuning is Highly Effective for Smaller Models**: The Llama 3.2 1B model cannot follow multi-turn structured tool routing prompts out-of-the-box. Applying a LoRA/QLoRA adapter trained on clean interaction traces successfully bridged this formatting gap, raising success rates from 40% to 91%.
2. **Model Parameter Limits Persist**: Although fine-tuning makes the 1B model functional, the larger **Llama 3.1 8B Base** still outperforms it across all dimensions (100% success rate, 83.33% RAG recall, and 30.12s latency). The 8B model's cognitive capacity permits superior reasoning on multi-table joins.
3. **Engineering Trade-off Recommendation**: 
   * **Production Recommendation**: Keep **Llama 3.1 8B Base** as the default option for standard server deployments.
   * **Edge/VRAM Constrained Recommendation**: Switch to **Llama 3.2 1B Fine-Tuned** for lightweight, memory-constrained machines where VRAM is limited to 4–6 GB.
