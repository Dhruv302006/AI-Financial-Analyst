# AI Financial Analyst — Interview Preparation & Deep-Dive Guide

This guide is designed to help you master every technical detail of the **AI Financial Analyst** application and confidently navigate system design, machine learning, and codebase interviews.

---

## 1. Executive Summary & System Overview

### Purpose
The **AI Financial Analyst** is a secure, local, full-stack reasoning agent that assists corporate finance teams by auditing database transactions, querying pre-computed machine learning telemetry, and checking transactions against corporate policy guidelines.

### Tech Stack Breakdown
* **Frontend**: React, TypeScript, Vite. Implements a streaming-like chat window, a setting panel to dynamically switch LLMs, and source citation inspector panels.
* **Backend**: FastAPI (Python). Exposes REST endpoints (`/api/chat`, `/api/settings`, `/api/status`, `/api/reindex`) and manages service lifecycles.
* **Database Layer**: SQLite (`finance.db`) containing `users`, `wallets`, `transactions`, `transaction_metadata`, and `ledger_entries` (double-entry ledger postings).
* **Retrieval (RAG)**: Qdrant vector database (running in-memory) + BM25 keyword search (`rank-bm25`) + local Cross-Encoder reranker (`cross-encoder/ms-marco-MiniLM-L-6-v2`) forced to single-threaded CPU mode for process-level deadlock prevention.
* **Orchestrator**: A custom python-native ReAct (Reasoning + Action) execution loop that drives Ollama (`llama3.1:8b` or `financial-analyst-ft`).

---

## 2. Concept-by-Concept Technical Breakdown

### Concept 1: ReAct (Reasoning and Action) Loop
* **Technical Definition**: An agentic prompt structure where the LLM generates alternating reasoning steps ("Thoughts") and actions ("Tool Calls" in JSON format) before receiving "Observations" from execution.
* **Implementation Context**: Implemented in [`orchestrator.py`](file:///C:/Users/Dhruv/OneDrive/Desktop/AI_fin_project/backend/app/agent/orchestrator.py#L183-L265). It limits the loop to a maximum of 8 turns.
* **Under-the-Hood Mechanics**: 
  - *Regex Parsing*: Uses `re.search` to parse `Action: <name>` and `Action Input: {<json>}`. 
  - *Loop Execution*: If `Action` matches a tool name, the orchestrator executes the tool, appends the output as an `Observation` to the message history, and re-invokes the LLM. If `Action` is `Final Answer`, the loop terminates.

### Concept 2: Safe Database Introspection & AST Validation
* **Technical Definition**: Programmatically analyzing database schema and validating incoming SQL query structures without running potentially destructive queries.
* **Implementation Context**: Implemented in [`db_service.py`](file:///C:/Users/Dhruv/OneDrive/Desktop/AI_fin_project/backend/app/db_service.py).
* **Under-the-Hood Mechanics**:
  - *Schema Injection*: PRAGMA commands (`table_info`, `foreign_key_list`) retrieve column types and keys on startup, caching them to inject directly into the system prompt.
  - *Security Authorizer*: Implements an SQLite connection authorizer (`conn.set_authorizer`) that blocks SQL execution if any write action code (like `SQLITE_INSERT`, `SQLITE_UPDATE`, `SQLITE_DELETE`) is detected.
  - *Explain Verification*: Evaluates incoming queries using `EXPLAIN <query>`. If the query is invalid (e.g. referencing a non-existent column), SQLite throws an error *before* any execution begins, which is caught and sent back to the LLM for self-correction.

### Concept 3: Context Window Flooding Mitigation (Truncation)
* **Technical Definition**: Preventing input sequence overflow (which triggers LLM attention drift or ReAct formatting failures) by capping observation payloads.
* **Implementation Context**: Implemented in [`db_service.py`](file:///C:/Users/Dhruv/OneDrive/Desktop/AI_fin_project/backend/app/db_service.py#L48-L62).
* **Under-the-Hood Mechanics**:
  - If a SELECT query returns more than **15 rows**, the database service truncates the list to exactly 15 rows.
  - It appends a metadata tag: `"... [Note: Only showing first 15 of X rows. Adjust your query if you need to fetch specific subsets]"`. This keeps token sizes below 1,000 tokens while preserving the true row count in the context.

### Concept 4: Hybrid RAG Search & Reranking
* **Technical Definition**: Combining dense semantic vector retrieval (capturing meaning) and sparse keyword retrieval (capturing exact names/IDs) and sorting results using a Cross-Encoder classifier.
* **Implementation Context**: Implemented in [`indexer.py`](file:///C:/Users/Dhruv/OneDrive/Desktop/AI_fin_project/backend/app/rag/indexer.py#L78-L102).
* **Under-the-Hood Mechanics**:
  - *Dense Match (Qdrant)*: Generates a 384-dimensional query embedding via `SentenceTransformer` (`all-MiniLM-L6-v2`) and computes Cosine similarity.
  - *Sparse Match (BM25)*: Tokens are parsed using BM25, scoring candidates by exact keyword frequency.
  - *Reranking (Cross-Encoder)*: Merges both candidate lists (top 10 each). The Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) accepts the query-document text pair directly and computes a raw logits similarity score, resolving conflicts by placing the most relevant rules at rank 1.
  - *Local Single-Threading*: PyTorch is set to CPU-only and limited to a single thread (`torch.set_num_threads(1)`) to avoid OpenMP duplicate runtime conflicts with Ollama's `llama-server`.

### Concept 5: QLoRA Fine-Tuning on Observable Interaction Traces
* **Technical Definition**: Parameter-efficient fine-tuning (PEFT) that updates only low-rank matrices added to target transformer modules, utilizing 4-bit quantized base weights.
* **Implementation Context**: Configured in [`train_lora.py`](file:///C:/Users/Dhruv/OneDrive/Desktop/AI_fin_project/backend/app/evaluation/train_lora.py) and formatted in [`generate_clean_dataset.py`](file:///C:/Users/Dhruv/OneDrive/Desktop/AI_fin_project/backend/app/evaluation/generate_clean_dataset.py).
* **Under-the-Hood Mechanics**:
  - *Target Modules*: Target linear projections `q_proj`, `v_proj`, `k_proj`, and `o_proj`.
  - *Rank/Alpha*: Rank ($r=8$) and scaling factor ($\alpha=16$) bound trainable parameters to less than 1% of the base network.
  - *Format*: Training pairs are converted into observable ChatML traces (`user`, `assistant` tool-call JSON, `tool` observation, and `assistant` cited response) with **zero Chain-of-Thought reasoning steps ("Thought:")**, ensuring the model learns only formatting, tool selection, and citation output behavior.

---

## 3. Deep-Dive: Hybrid Policy RAG Pipeline

This pipeline implements a two-stage hybrid search retrieval system designed to index and query structured policy documents with high precision.

### High-Level Architecture & Flow

```
                   [ Raw Markdown Policies (.md) ]
                                 │
                                 ▼
                     [ 1. Chunker (H2 / H3) ]
                     Extracts Scope, Dates, Rule IDs
                                 │
                 ┌───────────────┴───────────────┐
                 ▼                               ▼
       [ 2. LocalEmbedder ]             [ 3. BM25Searcher ]
       Converts to 384d Vectors         Builds Word Frequency Index
                 │
                 ▼
     [ 4. QdrantVectorStore ]
     Stores Vectors + Text Payloads
```

```
========================= SEARCH PIPELINE =========================

                          [ User Query ]
                                 │
                 ┌───────────────┴───────────────┐
                 ▼                               ▼
        Dense Vector Search             Sparse Keyword Search
       (Qdrant - Top 10 by Meaning)    (BM25 - Top 10 by Exact Words)
                 │                               │
                 └───────────────┬───────────────┘
                                 ▼
                    Merged Candidates (~20 items)
                                 │
                                 ▼
                   [ 5. Cross-Encoder Reranker ]
                   Deep semantic re-scoring (Top 3)
                                 │
                                 ▼
                      [ Final Context to LLM ]
```

### Component Breakdown

#### A. Document Ingestion & Structuring (`chunker.py`)
* **Role**: Breaks down long markdown documents into discrete, contextualized pieces.
* **Chunking Strategy**: Heading-Aware Splitting (Splits on `## ` and `### `).
* **Global Context Preservation**: Scans document headers with Regex for global variables like `Effective Date:` and `Scope:`, then prefixes every chunk with this metadata so the LLM retains this context even when retrieving isolated rules.
* **Rule Extraction**: Scans chunk text for specific identifier patterns (e.g., `EXP-001`) to store as queryable metadata.

#### B. Dense Semantic Embedder (`embedder.py`)
* **Role**: Translates raw text into dense mathematical vectors (arrays of 384 floats).
* **Model Used**: `all-MiniLM-L6-v2` via `sentence-transformers`.
* **Resource Control**: Sets `torch.set_num_threads(1)` and targets `device="cpu"` to prevent CPU thrashing in local or shared server environments.

#### C. Sparse Keyword Engine (`keyword_search.py`)
* **Role**: Performs lexical/exact-match search based on word rarity and frequency.
* **Algorithm Used**: `BM25Okapi` (`rank_bm25`).
* **Non-Zero Filtering**: Drops chunks with zero lexical overlap (`score > 0`) before sorting.

#### D. Vector Database & Storage (`vector_store.py`)
* **Role**: Persistent or in-memory vector index optimized for multi-dimensional similarity search.
* **Engine Used**: `Qdrant` (`qdrant-client`).
* **Distance Metric**: Uses **Cosine Similarity** (`Distance.COSINE`) to calculate the angle between query and document vectors.

#### E. Two-Stage Retrieval Orchestration (`indexer.py`)
* **Stage 1 (High Recall / Broad Filter)**: Rapidly retrieves candidate pools (Top 10 from Qdrant + Top 10 from BM25 = ~20 candidate chunks).
* **Stage 2 (High Precision / Deep Rerank)**: A Cross-Encoder model (`ms-marco-MiniLM-L-6-v2`) re-scores and filters the pool down to the final top 3 chunks.

```
All Chunks in DB ──(Bi-Encoder / BM25)──► Top 20 Candidates ──(Cross-Encoder)──► Top 3 Contexts
  [Fast & Broad]                                             [Slow & Accurate]
```

### Core Concept Reference Table

| Module / Component | Primary Technology | Core Pattern / Strategy | Purpose |
| --- | --- | --- | --- |
| **`Chunker`** | Regex + Python string parsing | Structure-Aware Chunking | Splits markdown on H2/H3 while injecting global metadata (Date, Scope). |
| **`LocalEmbedder`** | `sentence-transformers` (`all-MiniLM-L6-v2`) | Lazy Loading & Memoization | Translates text to 384-dimensional dense vectors on CPU. |
| **`BM25Searcher`** | `rank_bm25` (`BM25Okapi`) | Sparse Lexical Retrieval | Finds exact keyword matches and policy IDs using TF-IDF principles. |
| **`QdrantVectorStore`** | `qdrant-client` | Abstract Factory / Unified Payload | Stores dense vectors with text payloads and performs Cosine similarity search. |
| **`PolicyRAGService`** | `CrossEncoder` + Pipeline Orchestration | Two-Stage Hybrid Search | Merges Dense + Sparse candidate pools and applies deep cross-encoder reranking. |

---

## 4. System Architecture & Data Flow

### Step-by-Step Execution Trace

```
1. User Query: "Verify if Amit's $60k transaction followed corporate sign-off limits."
   │
   ▼
2. [Orchestrator] System Prompt compiled (Table Schema + RAG Guidelines + Rules)
   │
   ▼
3. Turn 1: LLM selects Tool: query_financial_database
   │       Arguments: SELECT id, amount, category FROM transactions ...
   ▼
4. [SQL Engine] AUTHORIZER checks read-only -> EXPLAIN validates query -> Executes SQL
   │            Returns: {"id": "tx99", "amount": 60000.0, "category": "Business"}
   ▼
5. Turn 2: LLM selects Tool: search_financial_policies
   │       Arguments: {"query": "Business expense VP CFO approval limits"}
   ▼
6. [Hybrid RAG] Qdrant (Cosine) + BM25 retrieves top candidates -> Cross-Encoder reranks on CPU
   │            Returns: Chunk 1 [Source: approval_policy.md#APP-601] "Expenses > $10k require CFO sign-off."
   ▼
7. Turn 3: LLM compiles findings and citation tags
   │
   ▼
8. Final Answer: "The transaction of $60,000 (ID: tx99) [SQL: transactions] required CFO sign-off [Doc: approval_policy.md#APP-601]."
```

---

## 5. Engineering Trade-offs & Edge Cases

### Design Decisions & Alternatives
* **SQLite vs. PostgreSQL**: SQLite was chosen to keep the repository self-contained and easily testable on local consumer laptops (zero database installation required). It operates using local read-only connections which run in-process, bypassing TCP connection overhead.
* **In-Memory Qdrant vs. Qdrant Cloud**: In-memory mode enables instantaneous indexing on backend boot without requiring API keys or network requests, ensuring 100% offline functionality.
* **CPU vs. GPU for sentence-transformers**: sentence-transformers were forced to the CPU to prevent laptop GPU thread locks. Running multiple CUDA contexts concurrently on a consumer laptop card (Ollama + PyTorch) results in driver freezing due to VRAM memory paging.

### Bottlenecks & Edge Cases
* **VRAM Limits**: Llama 3.1 8B Base requires 5.5 GB VRAM in 4-bit, meaning it completely consumes local 6 GB laptop cards. We introduced support for Llama 3.2 1B Fine-Tuned to allow the system to run on machines with less memory (e.g. 4 GB VRAM).
* **Multi-Table Joins**: Large databases with complex relationships can cause 1B models to generate syntax errors. We resolved this by pre-injecting the database schema and using explicit join rules in the prompt instructions.

---

## 6. Interview Question & Answer Bank

### Q1: How did you ensure SQL query safety and prevent injection attacks?
* **Model Answer**: 
  > *"I implemented a dual-layer security architecture. First, all database connections are strictly read-only. Second, before executing a query, I hook an SQLite authorizer (`set_authorizer`) to the connection which actively blocks any statement attempting write operations (e.g., `INSERT`, `UPDATE`, `DELETE`, `DROP`).*
  > 
  > *Finally, I pass uvicorn query to `EXPLAIN <query>` before running it. This runs SQLite’s internal syntax and schema checker without executing the actual data read, catching syntax errors and structural exploits early."*

### Q2: Why did you force sentence-transformers to run on the CPU?
* **Model Answer**: 
  > *"During baseline testing on local laptop GPUs, I observed that the evaluation script would freeze indefinitely during the first RAG tool call. This is a common multi-process CUDA lockup. Ollama's `llama-server` and PyTorch were competing for GPU CUDA contexts on a single 6 GB VRAM card, triggering memory paging deadlocks.*
  > 
  > *I resolved this by forcing both the `SentenceTransformer` and the `CrossEncoder` to run on the CPU (`device='cpu'`) and setting `torch.set_num_threads(1)` to prevent OpenMP duplicate library conflicts. Because our index contains only 33 chunks, CPU inference executes in less than 0.2 seconds and is completely deadlock-free."*

### Q3: How did you fine-tune the Llama 3.2 1B model without training its Chain-of-Thought?
* **Model Answer**: 
  > *"Instead of training the model on conversational text or raw thinking traces, I generated a clean fine-tuning dataset containing only observable interaction traces. In every training example, the model starts with the user question, outputs a structured JSON tool call directly, receives the tool's raw output under a `tool` role, and finally outputs the cited answer.*
  > 
  > *This teaches the model how to route queries and format JSON inputs correctly, without training it to generate verbose, ungrounded thought tokens, reducing latency by 17%."*

### Q4: If a database query returns 10,000 rows, how does your system handle it?
* **Model Answer**: 
  > *"If an agent requests a query that returns thousands of rows, loading them directly into the context window will cause model drift, or exceed context token limits. I implemented a truncation filter inside `execute_query` in `db_service.py`.*
  > 
  > *It limits the data payload returned to the LLM to the first 15 rows and appends a notice showing the total row count. This keeps the prompt size small while informing the model of the actual match volume so it can paginate or refine its query if necessary."*
