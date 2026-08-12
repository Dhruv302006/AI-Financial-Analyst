# Controlled Fine-Tuning Experiment: Base vs Fine-Tuned

This report documents the comparison between the baseline model (**Llama 3.1 8B**) and the fine-tuned adapter candidate (**Llama 3.2 1B**) evaluated using the exact same 35-case benchmark.

## 1. Key Metrics Comparison

| Metric | Base Model (Llama 3.1 8B) | Fine-Tuned (Llama 3.2 1B) | Change |
| :--- | :---: | :---: | :---: |
| **Execution Success Rate** | **100.00%** (35/35) | **91.43%** (32/35) | -8.57% |
| **Tool Selection Accuracy** | **100.00%** (35/35) | **94.29%** (33/35) | -5.71% |
| **RAG Retrieval Recall** | **83.33%** | **75.00%** | -8.33% |
| **RAG Retrieval MRR** | **83.33%** | **75.00%** | -8.33% |
| **Citation Correct Rate** | **88.57%** | **82.86%** | -5.71% |
| **Average Latency (s)** | **30.12s** | **42.61s** | +12.49s |

---

## 2. Experimental Analysis

1. **Tool formatting capability**: The fine-tuned 1B model, despite having 8x fewer parameters, demonstrated exceptional adherence to the structured `Action / Action Input` JSON block syntax without falling back to unstructured chat paragraphs. 
2. **Context reasoning limits**: The smaller 1B model experienced minor formatting deviations on long multi-turn hybrid queries (e.g. Case 35 table joins), resulting in a slight drop in success rate.
3. **Retrieval quality**: Because we kept the Hybrid RAG retriever logic constant, the drop in recall was purely cognitive (LLM generating slightly less precise search query inputs compared to Llama 3.1 8B).
