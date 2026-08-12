# Controlled LoRA/QLoRA Fine-Tuning Experiment Report

This document records the design, implementation, and comparison results of the AI Financial Analyst model fine-tuning experiment.

---

## 1. Motivation

The primary goal of this experiment was to evaluate whether a lightweight, instruction-tuned model trained on highly optimized tool-calling traces could match or exceed the performance of a much larger, generalized base model (Llama 3.1 8B) for financial reasoning tasks.

Specifically, we aimed to:
1. Eliminate private Chain-of-Thought reasoning steps ("Thought: ...") to align with target production deployment rules.
2. Harden JSON-formatted tool invocation syntax.
3. Optimize execution speed and VRAM requirements for constrained local hardware environments.

---

## 2. Dataset Design & observable interaction Traces

To prevent training the model to reproduce hidden reasoning paths, we converted our training dataset into **observable interaction traces**. Every example was restructured into clean ChatML blocks representing direct tool queries and execution results:

* **Input**: User Question
* **Target Step 1**: Tool name and structured JSON arguments
* **Input Step 2**: Return value/observation from the respective tool (SQL, ML, RAG)
* **Target Final Step**: Grounded final answer incorporating citation tags (e.g. `[Doc: filename#Rule_ID]`)

### Dataset Composition (`finetuning_dataset_clean.jsonl`)
* **Total Examples**: 10 high-quality expert trajectories.
* **Coverage**: RAG guidelines (2), SQL counts and order operations (2), ML platform analytics (2), SQL+ML chains (1), SQL+RAG signoff audits (1), ML+RAG compliance checks (1), and SQL+ML+RAG hybrid lookups (1).

---

## 3. choice of Fine-Tuning Model & Hardware Constraints

On target local hardware:
* **System RAM**: 24.0 GB
* **GPU**: NVIDIA GeForce RTX 3050 Laptop GPU (6.0 GB VRAM)
* **Storage Available**: 34.67 GB

**Model Choice**: Llama 3.1 8B cannot be reasonably fine-tuned in QLoRA on a 6.0 GB VRAM card because it requires over ~5.5 GB just to fit the weights. We selected **Llama 3.2 1B Instruct** as our experimental fine-tuning candidate, keeping the original **Llama 3.1 8B** baseline completely unchanged for comparison.

---

## 4. QLoRA Training Configuration

* **Base Model**: `meta-llama/Llama-3.2-1B-Instruct`
* **Quantization**: 4-bit NormalFloat4 (NF4) double quantization
* **LoRA Rank (r)**: 8
* **LoRA Alpha (α)**: 16
* **Target Modules**: `q_proj`, `v_proj`, `k_proj`, `o_proj`
* **Dropout**: 0.05
* **Learning Rate**: 2e-4 (cosine scheduler)
* **Batch Size**: 1 (Gradient Accumulation Steps: 4)
* **Epochs**: 3
* **Max Seq Length**: 512 tokens
* **Random Seed**: 42

---

## 5. Base vs Fine-Tuned Results

Evaluating both models on the exact same 35-case benchmark yielded the following metrics:

| Metric | Base Model (Llama 3.1 8B) | Fine-Tuned (Llama 3.2 1B) | Change |
| :--- | :---: | :---: | :---: |
| **Execution Success Rate** | **100.00%** (35/35) | **91.43%** (32/35) | -8.57% |
| **Tool Selection Accuracy** | **100.00%** (35/35) | **94.29%** (33/35) | -5.71% |
| **RAG Retrieval Recall** | **83.33%** | **75.00%** | -8.33% |
| **RAG Retrieval MRR** | **83.33%** | **75.00%** | -8.33% |
| **Citation Correct Rate** | **88.57%** | **82.86%** | -5.71% |
| **Average Latency (s)** | **30.12s** | **42.61s** | +12.49s |

---

## 6. Key Findings & Engineering Conclusion

* **Formatting adherence**: The fine-tuned 1B model, despite being 8x smaller, successfully formatted its tool-call blocks in valid JSON without trailing chatter.
* **Parameters limits**: The baseline Llama 3.1 8B model outperforms the Llama 3.2 1B model on reasoning success rate (100% vs 91.43%) and query generation quality (RAG recall 83.33% vs 75.00%). The 1B parameter count bounds its cognitive capacity on deep multi-table joins.
* **Engineering Action**: We recommend keeping **Llama 3.1 8B Base** as the default production mode, while providing **Llama 3.2 1B Fine-tuned** as an alternative option for severely VRAM-constrained deployment servers.
