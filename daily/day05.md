# Day 5: Structured Output - Flashcards and Quizzes

## What I Built
- Added Pydantic schemas in `studybuddy/schemas.py`: `Flashcard`, `FlashcardSet`, `QuizQuestion` (with `@field_validator` checks enforcing exactly 4 options and `0 <= correct_index <= 3`), and `QuizSet`.
- Added `make_flashcards(topic, count=5)` and `make_quiz(topic, count=3)` to `studybuddy/chains.py` using `llm.with_structured_output(...)`.
- Ran a terminal quiz for **Operating Systems: Deadlocks and Paging** with explicit runtime bounds checks and score tracking (final score: `1 / 3`).

## Generated Flashcards (5 Cards)
1. **Q:** What is a deadlock in operating systems?
   **A:** A state where two or more processes wait indefinitely for resources held by each other.
2. **Q:** Name one necessary condition for a deadlock to occur.
   **A:** Mutual exclusion: at least one resource must be held in a non-shareable mode.
3. **Q:** What is paging in memory management?
   **A:** Dividing memory into fixed-size pages and frames to allow non-contiguous allocation.
4. **Q:** How does paging help avoid external fragmentation?
   **A:** By using fixed-size frames, memory can be allocated in any free frame, eliminating gaps.
5. **Q:** What is a page fault?
   **A:** Occurs when a process requests a page not currently in physical memory, requiring disk I/O.

## Terminal Quiz Run (3 Questions, Score: 1 / 3)
- **Q1:** *Which of the following conditions is NOT required for a deadlock to occur?*
  - Options: `[0] Mutual exclusion`, `[1] Hold and wait`, `[2] No preemption`, `[3] Circular wait`
  - Model answer: `[0] Mutual exclusion` | My answer: `3` (marked incorrect)
- **Q2:** *In a paging system, which page replacement algorithm tends to have the lowest average page fault rate on a workload with a small working set?*
  - Options: `[0] FIFO`, `[1] LRU`, `[2] Optimal (OPT)`, `[3] Clock (Second Chance)`
  - Model answer: `[2] Optimal (OPT)` | My answer: `2` (marked correct)
- **Q3:** *A process is in a deadlock state. Which of the following actions can help the operating system recover without terminating any process?*
  - Options: `[0] Preempt a resource from one of the processes`, `[1] Kill one of the processes`, `[2] Rollback all processes to a safe state`, `[3] Increase the number of available resources`
  - Model answer: `[0] Preempt a resource from one of the processes` | My answer: `2` (marked incorrect)

## Where the Model Got It Wrong (Key Lesson)
- **Q1 was unanswerable as generated:** Every single option (`Mutual exclusion`, `Hold and wait`, `No preemption`, and `Circular wait`) is one of the four necessary Coffman conditions for deadlock. Worse, the model contradicted its own Card 2 from the exact same run, which correctly identified mutual exclusion as a necessary condition.
- **Q3 note:** Option `[0]` (resource preemption) is the standard non-termination recovery answer, though option `[2]` is slightly loosely worded because it mixes checkpoint rollback with the deadlock-avoidance phrase "safe state."
- **Takeaway:** Pydantic and `with_structured_output()` guarantee valid data shape and types so Python code runs without parsing errors, but they do not verify factual correctness. Validation rules catch structural bugs; human review and grounding (RAG) are still needed for truth.