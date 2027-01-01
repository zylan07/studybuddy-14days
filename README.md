# StudyBuddy (14 Days of AI Agents)

StudyBuddy is an AI study assistant for Core Computer Science fundamentals (Operating Systems, DBMS, and Computer Networks), built across the 14 Days of AI Agents challenge by Indian Data Club and Codebasics. Over 14 days, it evolves from basic LLM API calls and LangChain prompt chains into structured flashcards and quizzes, conversation memory, a Streamlit web interface, a document-grounded RAG pipeline with source citations, and an n8n AI Agent backed by a persistent vector database and NVIDIA NIMs.

## StudyBuddy v0.2 Preview

![StudyBuddy v0.2 Ask My Notes RAG Mode](assets/studybuddy-v0.2.png)

*(Previous milestone: [StudyBuddy v0.1 Preview](assets/studybuddy-v0.1.png))*

## Features (v0.2)
- **Ask My Notes (RAG with Sources):** Retrieves the top `k` chunks (default `k=6`, configurable 2–6 with `similarity` or `mmr`) from Chroma, answers strictly from `data/`, prints `[source p.X]` citations (1-based page labels), displays the raw retrieved chunks inside an `st.expander`, and replies `"I don't know from these notes."` when unsupported.
- **Chat with Memory:** Conversational Core CS tutor using a pinned system persona and sliding-window memory (`1 system + last 10 messages`), persisted across reruns via `st.session_state` with a live memory counter in the sidebar.
- **Two-Step Explain Workflow:** Takes a topic and depth level (`school`, `college`, or `professional`), runs `study_chain`, and outputs 3 concise revision bullet points.
- **Structured Flashcards:** Generates 5 Pydantic-validated Q&A cards via `with_structured_output()` and renders each card inside a collapsible `st.expander`, backed by retry handling for occasional tool-call formatting slips.
- **Document Loading & Summarisation:** Loads PDF and TXT notes from `data/` (plus public web pages via `WebBaseLoader`) with preserved source/page metadata, and summarises notes using either **stuff** (fast, single prompt) or **map-reduce** (multi-page batch + reduce).
- **Provider Switching:** Swap between Groq cloud models and local Ollama by changing `LLM_PROVIDER` in `.env` without editing app code.

## Tech Stack (So Far)
- Python 3 + `.venv`
- Streamlit for the web UI
- `python-dotenv` for environment and API key management
- Pydantic for schema definition and field validation
- LangChain (`langchain`, `langchain-chroma`, `langchain-community`, `langchain-groq`, `langchain-huggingface`, `langchain-ollama`, `langchain-text-splitters`, LCEL, `with_structured_output`, message history, document loaders, retrievers)
- Chroma (`chromadb>=1.5.2`) for local persistent vector storage
- `pypdf` and `beautifulsoup4` for PDF and web document loading
- `sentence-transformers` (`all-MiniLM-L6-v2`) and `numpy` for local embeddings and similarity scoring
- Groq (`openai/gpt-oss-20b` default) and local Ollama (`llama3.2:1b-instruct-q4_K_M`)

## Quick Start
1. Create and activate `.venv`, then install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and add your `GROQ_API_KEY` (or configure Ollama).
3. Launch StudyBuddy:
   ```powershell
   .\.venv\Scripts\python.exe -m streamlit run app.py
   ```
4. Switch **Mode** in the sidebar to **Ask my notes** to query the documents inside `data/`.

## Current Structure
```text
studybuddy-14days/
  assets/
    studybuddy-v0.1.png
    studybuddy-v0.2.png
  data/
    dns_notes.txt
    os_deadlocks.pdf
  studybuddy/
    llm.py
    chains.py
    schemas.py
    chat.py
    loaders.py
    kb.py
    rag.py
  daily/
    day01.md
    day02.md
    day03.md
    day04.md
    day05.md
    day06.md
    day07.md
    day08.md
    day09.md
    day10.md
    day11.md
  n8n/
  app.py
  .env.example
  .gitignore
  requirements.txt
  README.md
```
*(Local `chroma_db/` is generated on first index build and excluded via `.gitignore`.)*

## Daily Progress

### Phase 1: Kick Start (Days 1-3)
- **Day 1:** AI vs ML vs DL vs GenAI, LLM training stages, chatbot vs agent comparison, and non-determinism / grounding tests (`daily/day01.md`)
- **Day 2:** Python `.venv` setup, `.env` secret management, `get_llm()` wrapper with `ChatGroq` in `studybuddy/llm.py`, plus system-prompt persona and temperature (0 vs 1) tests (`daily/day02.md`)
- **Day 3:** 3-model benchmark on Core CS prompts comparing Groq Large (`openai/gpt-oss-120b`), Groq Small (`openai/gpt-oss-20b`), and local Ollama (`llama3.2:1b-instruct-q4_K_M`), plus `LLM_PROVIDER` switching in `studybuddy/llm.py` (`daily/day03.md`)

### Phase 2: Your First AI Workflows (Days 4-7)
- **Day 4:** Built `explain_chain` and a two-step `study_chain` using `ChatPromptTemplate`, LCEL (`|`), `RunnableLambda`, and `StrOutputParser` in `studybuddy/chains.py`; tested school vs. college depth on Virtual Memory and ran `.batch()` across Virtual Memory and Paging, ACID Properties, and DNS (`daily/day04.md`)
- **Day 5:** Added Pydantic models (`Flashcard`, `FlashcardSet`, `QuizQuestion`, `QuizSet`) with option/index validators in `studybuddy/schemas.py`, added `make_flashcards()` and `make_quiz()` to `studybuddy/chains.py`, and ran a terminal quiz on Deadlocks and Paging catching a factual flaw in Q1 (`daily/day05.md`)
- **Day 6:** Built `studybuddy/chat.py` with a pinned StudyBuddy tutor persona, `new_history()`, `trim_history()`, and `chat(history, user_text)`; tested full history vs. a 4-message sliding window (`daily/day06.md`)
- **Day 7 (v0.1):** Shipped the Streamlit web app in `app.py` combining chat memory, **Explain**, and **Flashcards** expanders; updated `requirements.txt`, added retry handling in `studybuddy/chains.py` for malformed tool calls, resolved `.venv` vs. global Python `PATH` issues, and tagged release `v0.1` (`daily/day07.md`)

### Phase 3: Chat with Your Documents (Days 8-11)
- **Day 8:** Built `studybuddy/loaders.py` (`load_pdf`, `load_text`, `load_web`, `load_all`) using `PyPDFLoader`, `TextLoader`, and `WebBaseLoader`; added `summarise_chain`, `reduce_chain`, `summarise_stuff()`, and `summarise_map_reduce()` to `studybuddy/chains.py`; added a **Summarise my notes** button to `app.py`; tested loading `data/os_deadlocks.pdf`, `data/dns_notes.txt`, and Wikipedia ACID, comparing stuff (1.51s, 1 call, truncated at 8,000 chars) vs. map-reduce (7.57s, 5 calls, all 4 pages) (`daily/day08.md`)
- **Day 9:** Built `studybuddy/kb.py` with `split_docs()` (`chunk_size=1000`, `chunk_overlap=200`) and local Hugging Face embeddings (`all-MiniLM-L6-v2`, 384 dims); benchmarked chunk sizes 300/1000/2000 on 5 docs (13,140 chars) and ran 6x6 cosine similarity tests (`daily/day09.md`)
- **Day 10:** Completed `studybuddy/kb.py` with `build_index()` (persistent Chroma store in `chroma_db/` with empty-store duplicate guard and cosine HNSW space) and `get_retriever()` (similarity and MMR); added `chroma_db/` to `.gitignore`; tested 5 semantic queries (22-60 ms), `k=2` vs. `k=6`, and normal search vs. MMR (`daily/day10.md`)
- **Day 11 (v0.2):** Built `studybuddy/rag.py` with `rag_chain` and `ask_notes()` (1-based `[source p.X]` citations and grounded refusal prompt); added **Ask my notes** mode with retrieved-chunk expanders to `app.py`; diagnosed and fixed a `k=4` retrieval miss by raising `DEFAULT_K` to `6`, achieving 7/7 passing checks, and tagged release `v0.2` (`daily/day11.md`)