# Day 9: Split Text and Turn It Into Embeddings

## What I Built
- Installed `langchain-huggingface` and `sentence-transformers` (with `torch`, `transformers`, and `scikit-learn`) inside `.venv` and updated `requirements.txt`.
- Created `studybuddy/kb.py` with:
  - `split_docs(docs, chunk_size=1000, chunk_overlap=200)` using `RecursiveCharacterTextSplitter` while keeping source and page metadata intact.
  - `get_embeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")` running locally on CPU (`384`-dimensional vectors).
- Tested chunk sizes `300`, `1000`, and `2000` (20% overlap) against the 5 loaded documents in `data/` (`13,140` total characters).
- Embedded 6 sentences (3 Core CS + 3 unrelated) and computed the full 6x6 cosine similarity matrix plus all 15 unique pairs.

## Source Documents (`data/`)
- `data/dns_notes.txt`: 1,630 chars (1 Document)
- `data/os_deadlocks.pdf`: 4 pages totaling 11,510 chars (`page=0`: 2,585; `page=1`: 2,639; `page=2`: 3,354; `page=3`: 2,932)
- Total: 5 Documents, 13,140 characters

## Chunk Size Comparison (20% Overlap)
| `chunk_size` | `chunk_overlap` | Chunks | Min / Avg / Max Length (chars) | Likely Mid-Sentence Cuts | Sample Boundary Observation |
| --- | --- | --- | --- | --- | --- |
| 300 | 60 | 55 | 63 / 252 / 297 | 37 | `dns_notes.txt` broke cleanly at paragraph `2. Main Server Hierarchy`; PDF pages fragmented heavily. |
| 1000 | 200 | 18 | 165 / 830 / 990 | 10 | `dns_notes.txt` broke cleanly before `3. Common Record Types`; balanced size for retrieval. |
| 2000 | 400 | 9 | 960 / 1,616 / 1,988 | 3 | `os_deadlocks.pdf` (`page=0`) overlapped into the lead-in to the Coffman conditions list, keeping context intact at the cost of much larger chunks. |

## Chosen Chunk Size and Reason
- **Chosen defaults:** `chunk_size=1000`, `chunk_overlap=200` (saved in `studybuddy/kb.py`).
- **Why:** `300` produced 55 small fragments with 37 likely mid-sentence cuts (measured heuristically by non-punctuation endings on non-final chunks within a source page), which risks breaking explanations apart during retrieval. `2000` dropped mid-cuts to 3 but yielded only 9 broad chunks averaging 1,616 characters, which mixes unrelated subtopics into one vector and spends extra prompt tokens later. `1000` with `200` overlap (20%) balances both: 18 focused chunks averaging 830 characters—small enough to pull targeted passages while keeping definitions and bullet lists readable. *(Because `RecursiveCharacterTextSplitter` splits on `"\n\n"`, `"\n"`, spaces, and characters rather than sentence punctuation, dense PDF text still creates occasional mid-sentence splits.)*

## Local Embeddings and Cosine Similarity (`all-MiniLM-L6-v2`, 384 dims)

Sentences tested:
- **S1_OS:** A deadlock happens when two processes wait forever for resources held by each other.
- **S2_OS:** Breaking circular wait through strict resource ordering helps prevent system deadlocks.
- **S3_CN:** DNS translates human-readable domain names into IP addresses using hierarchical servers.
- **S4_Food:** I baked a warm loaf of sourdough bread with rosemary and olive oil.
- **S5_Tax:** You should submit your annual income tax return before the filing deadline.
- **S6_Rain:** Heavy monsoon rain delayed the evening cricket match at the stadium.

### Cosine Similarity Matrix
| | S1_OS | S2_OS | S3_CN | S4_Food | S5_Tax | S6_Rain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **S1_OS** | 1.000 | 0.682 | -0.011 | 0.018 | -0.004 | 0.022 |
| **S2_OS** | 0.682 | 1.000 | 0.001 | -0.006 | 0.046 | 0.082 |
| **S3_CN** | -0.011 | 0.001 | 1.000 | -0.027 | -0.075 | 0.025 |
| **S4_Food** | 0.018 | -0.006 | -0.027 | 1.000 | 0.036 | -0.063 |
| **S5_Tax** | -0.004 | 0.046 | -0.075 | 0.036 | 1.000 | 0.002 |
| **S6_Rain** | 0.022 | 0.082 | 0.025 | -0.063 | 0.002 | 1.000 |

### All 15 Unique Pairs (Highest to Lowest)
1. `S1_OS <-> S2_OS`: **0.682**
2. `S2_OS <-> S6_Rain`: **0.082**
3. `S2_OS <-> S5_Tax`: **0.046**
4. `S4_Food <-> S5_Tax`: **0.036**
5. `S3_CN <-> S6_Rain`: **0.025**
6. `S1_OS <-> S6_Rain`: **0.022**
7. `S1_OS <-> S4_Food`: **0.018**
8. `S5_Tax <-> S6_Rain`: **0.002**
9. `S2_OS <-> S3_CN`: **0.001**
10. `S1_OS <-> S5_Tax`: **-0.004**
11. `S2_OS <-> S4_Food`: **-0.006**
12. `S1_OS <-> S3_CN`: **-0.011**
13. `S3_CN <-> S4_Food`: **-0.027**
14. `S4_Food <-> S6_Rain`: **-0.063**
15. `S3_CN <-> S5_Tax`: **-0.075**

## Key Takeaway (Surprising Pair)
- **`S1_OS <-> S2_OS` (`0.682`)** separated cleanly from every other pair, showing that `all-MiniLM-L6-v2` recognizes shared technical meaning even with different phrasing.
- **Surprising result:** `S2_OS <-> S3_CN` scored `0.001` and `S1_OS <-> S3_CN` scored `-0.011`—lower than `S2_OS <-> S6_Rain` (`0.082`) and `S2_OS <-> S5_Tax` (`0.046`). Embeddings capture specific topical concepts rather than broad exam categories like "Core CS." DNS and deadlocks are unrelated concepts at the sentence level, while the `0.082` noise/overlap with `S6_Rain` likely reflects weak generic similarity or near-zero baseline scatter.