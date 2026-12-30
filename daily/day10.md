# Day 10: Vector Stores and Retrievers

## What I Built
- Installed `langchain-chroma` (`1.2.0`) and `chromadb` (`1.5.9`, pinned `chromadb>=1.5.2` in `requirements.txt` to avoid older Python 3.14 Pydantic V1 issues).
- Added `chroma_db/` to `.gitignore` so local vector index files stay out of Git.
- Completed `studybuddy/kb.py` with:
  - `@lru_cache(maxsize=1)` on `get_embeddings()` so `all-MiniLM-L6-v2` loads once per process.
  - `build_index()` creating a persistent Chroma collection (`collection_name="studybuddy"`, `persist_directory="chroma_db"`, cosine HNSW space) that indexes `data/` only when the collection is empty.
  - `get_retriever(k=4, search_type="similarity", ...)` returning a LangChain `VectorStoreRetriever` supporting both normal similarity search and MMR.

## Persistence and Duplicate Guard Verification
- First `build_index()` call: `[kb] Indexed 18 chunk(s) from 'data' into 'chroma_db'.` (`39.75s`, stored count: `18`)
- Second `build_index()` call: `[kb] Loaded existing Chroma index at 'chroma_db' (18 chunk(s) stored; skipping re-index).` (`0.03s`, stored count: `18`)
- Result: Persistence worked and no duplicate chunks were added on re-run.

## Five Semantic Search Questions (top `k=2`, cosine distance)
Lower cosine distance means a closer match. Previews printed by `day10_test.py` were truncated to 190 characters, so hits beyond char 190 are marked for full-chunk verification.

| # | Question | Latency | Rank 1 (`dist`, Source, Page) | Rank 2 (`dist`, Source, Page) | Hand-Check Notes |
| --- | --- | ---: | --- | --- | --- |
| Q1 | How can a system break out of a freeze without shutting down programs? | 59.5 ms | `0.625`, `data\os_deadlocks.pdf` (`page=1, label=2`) | `0.627`, `data\os_deadlocks.pdf` (`page=0, label=1`) | **Miss / Weak** — both snippets show the two-process deadlock example caption rather than recovery/resolution text. |
| Q2 | What happens when a computer pretends deadlocks never exist? | 32.6 ms | `0.324`, `data\os_deadlocks.pdf` (`page=0, label=1`) | `0.329`, `data\os_deadlocks.pdf` (`page=1, label=2`) | **Top-2 Hit (noisy chunk)** — Rank 1 is the intro paragraph; Rank 2 literally reads `Deadlock handling Ignoring deadlock Detection` mixed with Chrome's PDF print header/footer (`12/28/26, 7:43 PM...`). |
| Q3 | Which record converts a website name into a 128-bit IP address? | 22.3 ms | `0.567`, `data\dns_notes.txt` (`page: n/a`) | `0.588`, `data\dns_notes.txt` (`page: n/a`) | **Confirmed Hit at Rank 1** — snippet explicitly shows `AAAA: Maps a hostname to a 128-bit IPv6 address.` |
| Q4 | Why do browsers remember IP addresses instead of asking servers every single time? | 22.4 ms | `0.705`, `data\dns_notes.txt` (`page: n/a`) | `0.745`, `data\dns_notes.txt` (`page: n/a`) | **Rank 1 Miss / Likely Rank 2** — Rank 1 starts at `1. Purpose` (sections 1-2); `4. Caching and TTL` sits in the second chunk (`[2]`, starting at `3. Common Record Types`). High distance (`0.705`/`0.745`). |
| Q5 | Which deadlock condition involves holding a resource while waiting for another one? | 26.7 ms | `0.222`, `data\os_deadlocks.pdf` (`page=0, label=1`) | `0.227`, `data\os_deadlocks.pdf` (`page=1, label=2`) | **Likely Hit at Rank 1** — lowest distance across all 5 queries; snippet starts in the `page=0` intro chunk (full chunk holds the Coffman conditions list past char 190 — verify full text). |

## Comparison: `k=2` vs. `k=6`
Query: `"How do operating systems handle or prevent deadlocks?"`
- **`k=2` (2 chunks, 2 unique source/pages):** Returned `page=0` (intro) and `page=1` (Coffman prevention lead-in). Focused, low token usage, missed deadlock avoidance details on `page=3`.
- **`k=6` (6 chunks, 3 unique source/pages):** Kept those 2 chunks, added 2 chunks from `page=3` (deadlock avoidance and Banker's algorithm / advance request info), and appended 2 illustrative deadlock examples from `page=0` and `page=1`. Broader coverage at the cost of extra prompt tokens and overlapping context.

## Comparison: Normal Similarity Search vs. MMR (`k=4`)
Query: `"How do operating systems handle or prevent deadlocks?"` (`fetch_k=12`, `lambda_mult=0.5` for MMR)
- **Normal similarity (3 unique source/pages):** `page=0` (intro), `page=1` (Coffman prevention), `page=3` (deadlock avoidance), `page=3` (Banker's algorithm / future requests).
- **MMR diverse (2 unique source/pages):** `page=0` (intro), `page=1` (Coffman prevention), `page=1` (rollback/restart recovery), `page=1` (`Deadlock handling Ignoring deadlock Detection` + Wikipedia print header/footer).
- **Takeaway:** MMR traded off `page=3` avoidance duplication to pull in *different* `page=1` content (including rollback/restart recovery), which also let a short PDF print-header chunk sneak in.

## `get_retriever()` Check
- Called `get_retriever(k=3, search_type="mmr", fetch_k=10, lambda_mult=0.5).invoke("What port does standard DNS use?")`.
- Returned 3 chunks: both `data\dns_notes.txt` chunks (`[1]` starting at `3. Common Record Types`, which also holds `5. Transport Protocol` UDP/TCP port 53; `[2]` starting at `1. Purpose`) plus 1 unrelated chunk from `data\os_deadlocks.pdf` (`page=1, label=2`, the short header/footer chunk) because `dns_notes.txt` only has 2 chunks total while `k=3` requested 3.

## What to Improve Next
- Clean Chrome's printed header/footer lines when converting web pages to PDF (or load clean text/Markdown) so boilerplate chunks do not pollute retrieval.
- Print full chunk text (or raise preview length) during retrieval evaluation so hand-checks cover the entire 1,000-char passage.