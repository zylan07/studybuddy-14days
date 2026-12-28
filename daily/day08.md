# Day 8: Load Your Documents and Summarise Them

## What I Built
- Installed `langchain-community`, `pypdf`, and `beautifulsoup4` inside `.venv` and updated `requirements.txt`.
- Added two small public CS documents to `data/`:
  - `data/os_deadlocks.pdf` (Wikipedia *Deadlock (computer science)*, saved as a 4-page PDF)
  - `data/dns_notes.txt` (concise plain-text DNS study notes)
- Created `studybuddy/loaders.py` with `load_pdf()`, `load_text()`, `load_web()`, and `load_all(folder)` (loads every `.pdf` and `.txt` file in `data/`). Set a custom `USER_AGENT` before `WebBaseLoader` and enabled `raise_for_status=True` on web requests.
- Added `summarise_chain`, `reduce_chain`, `summarise_stuff()`, and `summarise_map_reduce()` to `studybuddy/chains.py`.
- Updated `app.py` with a **My Notes (data/)** sidebar section containing a `map-reduce` / `stuff` toggle and a **Summarise my notes** button that displays source names, document count, and elapsed time.

## Document Loading Results
| Source | Loader | Documents Returned | Total Characters | Sample Metadata (`metadata[0]`) |
| --- | --- | --- | --- | --- |
| `data/os_deadlocks.pdf` | `PyPDFLoader` (`mode="page"`) | 4 (one per page) | 11,510 | `source`: `data\os_deadlocks.pdf`, `title`: `Deadlock (computer science) - Wikipedia`, `total_pages`: `4`, `page`: `0`, `page_label`: `1` |
| `data/dns_notes.txt` | `TextLoader` (`utf-8`) | 1 | 1,630 | `source`: `data\dns_notes.txt` |
| `https://en.wikipedia.org/wiki/ACID` | `WebBaseLoader` | 1 | 19,461 | `source`: `https://en.wikipedia.org/wiki/ACID`, `title`: `ACID - Wikipedia`, `language`: `en` |

## Summarisation Outputs

### 1. Stuff Method - Web Page (`https://en.wikipedia.org/wiki/ACID`, first 8,000 chars)
- **Time:** `1.51s` | **LLM calls:** `1`
- ACID is an acronym for **atomicity, consistency, isolation, durability**—the four properties that database transactions use to guarantee data validity despite errors, power failures, and other mishaps.
- **Atomicity** guarantees that a transaction is treated as a single unit; all its statements succeed together or none succeed, preventing partial updates even during crashes.
- **Consistency** ensures a transaction can only move the database from one consistent state to another, preserving all defined rules and constraints such as referential integrity.
- **Isolation** makes concurrent execution of transactions appear as if they were run sequentially, so incomplete transactions do not affect others.
- **Durability** guarantees that once a transaction is committed, its effects remain permanent even after system failures, typically by recording them in non-volatile memory.

### 2. Map-Reduce Method - PDF (`data/os_deadlocks.pdf`, all 4 pages / 11,510 chars)
- **Time:** `7.57s` | **LLM calls:** `5` (4 map + 1 reduce)
- A deadlock is a cycle of waiting processes that occurs when the four Coffman conditions—mutual exclusion, hold-and-wait, no preemption, and circular wait—are simultaneously satisfied.
- The classic two-process example (P1 holds R2 and needs R1; P2 holds R1 and needs R2) demonstrates how opposite ordering of resource acquisition creates a deadlock.
- Modern operating systems cannot guarantee complete prevention; they typically either ignore deadlocks (Ostrich algorithm), detect them and roll back or restart processes, or enforce that at least one Coffman condition (often the fourth) never arises.
- After detection, resolution involves terminating one or more involved processes or rolling back and restarting them, trading speed and certainty against potential loss of partial computation.
- Prevention techniques eliminate a Coffman condition: remove mutual exclusion with non-blocking algorithms, eliminate hold-and-wait by requiring all resources upfront or releasing them before new requests, avoid preemption by designing rollback-free systems, and impose a strict ordering on resource acquisition to avoid circular wait.
- Advanced strategies include deadlock avoidance (e.g., Banker's algorithm) that requires knowledge of future requests, livelock detection where processes continually change state without progress, and distributed deadlock handling (wait-for graphs, Chandy-Misra-Haas, timeouts) with the risk of phantom deadlocks caused by delays or lost messages.

*Review note:* Bullet 5 gets the **no preemption** prevention step backwards. The Coffman condition is *no preemption*, so prevention means *allowing* preemption (forcibly reclaiming resources or releasing held ones), which typically relies on state saving/rollback rather than avoiding preemption with rollback-free systems.

## Comparison: Stuff vs. Map-Reduce
- **Which was faster?** **Stuff** was about **5x faster** (`1.51s`, `1` LLM call) than **Map-Reduce** (`7.57s`, `5` LLM calls: 4 map calls plus 1 reduce call).
- **Which was more complete?** **Map-Reduce** gave much broader coverage of its full document—it processed all 4 PDF pages (11,510 characters) and preserved specific algorithms and edge cases (Ostrich algorithm, Banker's algorithm, livelock, distributed deadlocks, Chandy-Misra-Haas, phantom deadlocks). **Stuff** only saw the first 8,000 of 19,461 characters (~41%) of the ACID web page, leaving more than half the page unread. *(Note: the two runs also summarised different documents, so this compares full-file multi-page coverage against a truncated single-prompt window.)*
- **Takeaway:** Use **stuff** for short notes that fit comfortably inside one prompt when speed matters; use **map-reduce** for longer multi-page documents so later pages are not silently dropped, accepting extra API calls and latency (and still fact-checking the reduced summary).