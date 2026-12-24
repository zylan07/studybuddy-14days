# Day 4: Prompt Templates and Your First Chain

## Workflow vs. Agent
In a workflow, the developer defines the exact sequence of steps in code beforehand (such as explain -> format into revision points), whereas in an agent, the LLM dynamically decides which steps and tools to run to reach a goal.

## Two-Step Chain Architecture (`studybuddy/chains.py`)

```text
{"level": "college", "topic": "..."}
            |
            v
     [explain_prompt]
            |
            v
          [llm]
            |
            v
    [StrOutputParser]     <-- end of explain_chain
            |
            v
[RunnableLambda: text -> {"text": text}]
            |
            v
    [revision_prompt]
            |
            v
          [llm]
            |
            v
    [StrOutputParser]     <-- end of study_chain
            |
            v
  3 revision bullet points
```

## School vs. College Test (`explain_chain` on Virtual Memory)
- **School level:** Explained virtual memory intuitively using terms like "computer trick," pages, and a "swap file" on the hard drive/SSD.
- **College level:** Introduced 32-/64-bit address spaces, page tables mapping virtual addresses to physical frames, page faults, and process isolation.

## Batch Output (`study_chain.batch()` on 3 Core CS Topics)

### 1. Virtual Memory and Paging (college)
- Virtual memory presents each process with a contiguous address space, divided into fixed-size pages (e.g., 4 KB).
- A page table maps virtual page numbers to physical frame numbers; a page fault triggers the OS to load the missing page from disk into RAM and update the table.
- Paging hides disk latency, allows programs to use more memory than physically available, and isolates processes from one another.

*Review note:* Bullet 3 contains a factual slip from the model. Disk/swap access during a page fault is much slower than RAM and adds latency rather than hiding it.

### 2. ACID Properties in DBMS (college)
- ACID: Atomicity, Consistency, Isolation, Durability - the four rules that keep database transactions reliable.
- Atomicity: all-or-nothing commits; Consistency: moves the database from one valid state to another; Isolation: concurrent transactions don't interfere.
- Durability: once committed, changes survive crashes, ensuring accurate and recoverable data.

### 3. How DNS Works (college)
- DNS translates human-friendly domain names into IP addresses via a hierarchical lookup: local resolver -> root server -> TLD server -> authoritative name server.
- If a resolver lacks the address, it queries higher-level servers until the authoritative server returns the IP, which the resolver then caches for a TTL period.
- The browser uses the cached IP to connect, enabling scalable and efficient web access.