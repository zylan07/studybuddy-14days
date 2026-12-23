# Day 3: Open and Closed Models, Groq, Ollama, and the LangChain Ecosystem

## Model Comparison Benchmark (Core CS Prompts)

Prompts tested:
1. Explain deadlock in Operating Systems in 3 short lines.
2. What is the difference between a process and a thread? Answer in 3 bullet points.
3. Explain TCP 3-way handshake simply for a CS student in under 60 words.

| Model | Prompt 1 Time / Score | Prompt 2 Time / Score | Prompt 3 Time / Score | Avg Time | Avg Score (1-5) | Key Observation |
| --- | --- | --- | --- | --- | --- | --- |
| Groq Large (`openai/gpt-oss-120b`) | 0.91s / 5 | 0.96s / 5 | 0.82s / 4 | 0.90s | 4.7 | Deepest CS detail (included all 4 Coffman deadlock conditions and TCP ISNs), slightly exceeded 60-word limit on Prompt 3. |
| Groq Small (`openai/gpt-oss-20b`) | 0.79s / 4 | 0.82s / 5 | 0.82s / 5 | 0.81s | 4.7 | Fastest overall, accurate across all three CS topics, and strictly followed the under-60-words limit. |
| Local Ollama (`llama3.2:1b-instruct-q4_K_M`) | 8.66s / 3 | 12.80s / 2 | 5.71s / 4 | 9.06s | 3.0 | Runs offline with zero API cost, but ~10x slower on CPU and introduced OS inaccuracies on Prompt 2 (called threads separate programs on different cores). |

## Model Pick for StudyBuddy
- **Default model:** `openai/gpt-oss-20b` via Groq (`LLM_PROVIDER=groq`).
- **Why:** Sub-second responses (`0.81s` average), accurate Core CS explanations, strict adherence to formatting limits, and generous free-tier headroom for upcoming multi-step chains and RAG workflows.
- **Fallback:** Local Ollama (`llama3.2:1b-instruct-q4_K_M`) remains wired into `studybuddy/llm.py` for offline testing—switching providers only requires changing `LLM_PROVIDER=ollama` in `.env` with zero changes to the rest of the codebase.

## LangChain Ecosystem Map
- `langchain-core`: Standard interfaces for messages, prompts, and the `|` chain syntax.
- `langchain-groq` / `langchain-ollama`: Provider integrations exposing the same `.invoke()` API so models can be swapped in one place.
- `langchain`: Higher-level application utilities.
- `LangGraph`: Stateful, looping workflows and AI agents.
- `LangSmith`: Tracing, debugging, and evaluation.