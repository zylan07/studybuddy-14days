# Day 11: Build a RAG Chatbot With Sources (StudyBuddy v0.2)

## What I Built
- Created `studybuddy/rag.py` with:
  - `format_source()` normalizing paths to `/` and reading 1-based `page_label` (falling back to `page + 1`, or `-` for `.txt` files).
  - `format_docs()` tagging each retrieved chunk as `[source p.X]`.
  - Grounded `rag_prompt` instructing the model to answer strictly from retrieved context, keep separate facts distinct, and reply with exact text `"I don't know from these notes."` (no `Sources:` line) when unsupported.
  - Lazy-cached `get_retriever()` and `get_llm()` wrappers so importing `rag.py` does not trigger a cold embedding load unless **Ask my notes** is used.
  - `rag_chain` (LCEL pipeline using `RunnablePassthrough`) and `ask_notes()` (retrieves chunks once so UI expanders match the exact context sent to the LLM).
- Updated `app.py` to **StudyBuddy v0.2** by adding a **Chat** vs. **Ask my notes** sidebar toggle, `k` slider (2-6), `similarity` vs. `mmr` selector, session-persisted `rag_history`, and a **Sources retrieved** expander under every answer.

## Initial Run (`k=4`) and What Failed
- Result: **6 / 7 passed**.
  - **A1** (`What are the four Coffman conditions required for a deadlock?`) refused with `I don't know from these notes.` and `Sources: None` (`85.53s` cold start).
  - **A2** blended the Ostrich algorithm with the separate RTIC formal-proof sentence (`0.93s`).
  - **U2** (`ACID` trap question) refused properly but appended a dangling `Sources:` line (`0.85s`).
  - **A3** (`1.06s`), **A4** (`0.85s`), **A5** (`1.16s`), and **U1** (`0.65s`) passed.
- **Root-cause diagnostic on A1 (`k=8` ranking check):**
  - Ranks `[1]`–`[4]` (`dist=0.322` to `0.406`, pages 2–4) mentioned `"Coffman conditions"` or deadlock handling without containing the numbered list.
  - The actual numbered list chunk (`data\os_deadlocks.pdf p.1`, `1. Mutual exclusion...`) sat at **rank `[5]` (`dist=0.416`)**—one slot outside `k=4`.
  - Grounding behaved as intended by refusing rather than answering from training memory.

## Fix Applied
- Increased `DEFAULT_K` from `4` to `6` in `studybuddy/rag.py` (no re-indexing of `chroma_db/` required).
- Tightened `rag_prompt` to avoid merging distinct claims and to forbid appending `Sources:` / `Sources: None` on refusals.
- Updated `day11_test.py` to import and pass `DEFAULT_K` instead of hardcoded `k=4`.

## Final Test Run (`k=6`, `similarity`)
| ID | Question | Time | Result | Answer Summary / Citation |
| --- | --- | ---: | --- | --- |
| A1 | What are the four Coffman conditions required for a deadlock? | 24.07s | Pass | Listed Mutual exclusion, Hold and wait, No preemption, Circular wait. `Sources: [data/os_deadlocks.pdf p.1]` |
| A2 | What does ignoring deadlock (such as the Ostrich algorithm) mean? | 0.95s | Pass | Explained Ostrich algorithm (rare, tolerable loss) and separately noted formal-proof safety (RTIC). `Sources: [data/os_deadlocks.pdf p.2]` |
| A3 | What is deadlock avoidance and which algorithm is mentioned for it? | 0.96s | Pass | Explained advance resource requests and Banker's algorithm. `Sources: [data/os_deadlocks.pdf p.4]` |
| A4 | Which DNS record maps a domain name to a 128-bit IPv6 address, and what is CNAME used for? | 0.75s | Pass | `AAAA` (128-bit IPv6) and `CNAME` (alias to canonical domain). `Sources: [data/dns_notes.txt p.-]` |
| A5 | What is the purpose of TTL in DNS caching, and which port does standard DNS use? | 0.96s | Pass | Caching duration to cut latency and upstream load; UDP port 53. `Sources: [data/dns_notes.txt p.-]` |
| U1 | What is a transformer in deep learning? (`rag_chain.invoke`) | 0.75s | Pass | Exact refusal: `I don't know from these notes.` (no `Sources:` line) |
| U2 | What does ACID stand for in DBMS transactions? (`ask_notes`) | 10.68s | Pass | Exact refusal: `I don't know from these notes.` (no `Sources:` line) |

*(A1 timing includes cold embedding model load; U2's 10.68s latency was likely a brief API or network delay compared to 0.75s–0.96s on the other warm calls.)*

## Retrieved Chunks Check (`k=6`)
- **A1:** `['data/os_deadlocks.pdf p.2', 'data/os_deadlocks.pdf p.2', 'data/os_deadlocks.pdf p.3', 'data/os_deadlocks.pdf p.4', 'data/os_deadlocks.pdf p.1', 'data/os_deadlocks.pdf p.2']`
- **U2:** `['data/os_deadlocks.pdf p.4', 'data/dns_notes.txt p.-', 'data/os_deadlocks.pdf p.4', 'data/os_deadlocks.pdf p.1', 'data/os_deadlocks.pdf p.2', 'data/os_deadlocks.pdf p.4']`

## Phase 3 Milestone (v0.2)
- StudyBuddy v0.2 (document-grounded RAG with source citations and honest refusals) is complete and tagged as `v0.2`.
- Next up (Phase 4, Days 12-14): Agents and RAG workflows with n8n.