# StudyBuddy (14 Days of AI Agents)

StudyBuddy is an AI study assistant for Core Computer Science fundamentals (Operating Systems, DBMS, and Computer Networks), built across the 14 Days of AI Agents challenge by Indian Data Club and Codebasics. Over 14 days, it evolves from basic LLM API calls and LangChain prompt chains into structured flashcards and quizzes, conversation memory, a Streamlit web interface, a document-grounded RAG pipeline with source citations, and an n8n AI Agent backed by a persistent vector database and NVIDIA NIMs.

## Tech Stack (So Far)
- Python 3 + `.venv`
- `python-dotenv` for environment and API key management
- Pydantic for schema definition and field validation
- LangChain (`langchain`, `langchain-groq`, `langchain-ollama`, LCEL, `with_structured_output`, message history)
- Groq (`openai/gpt-oss-20b` default) and local Ollama (`llama3.2:1b-instruct-q4_K_M`)

## Current Structure
```text
studybuddy-14days/
  studybuddy/
    llm.py
    chains.py
    schemas.py
    chat.py
  daily/
    day01.md
    day02.md
    day03.md
    day04.md
    day05.md
    day06.md
  data/
  n8n/
  .env.example
  .gitignore
  requirements.txt
  README.md
```

## Daily Progress

### Phase 1: Kick Start (Days 1-3)
- **Day 1:** AI vs ML vs DL vs GenAI, LLM training stages, chatbot vs agent comparison, and non-determinism / grounding tests (`daily/day01.md`)
- **Day 2:** Python `.venv` setup, `.env` secret management, `get_llm()` wrapper with `ChatGroq` in `studybuddy/llm.py`, plus system-prompt persona and temperature (0 vs 1) tests (`daily/day02.md`)
- **Day 3:** 3-model benchmark on Core CS prompts comparing Groq Large (`openai/gpt-oss-120b`), Groq Small (`openai/gpt-oss-20b`), and local Ollama (`llama3.2:1b-instruct-q4_K_M`), plus `LLM_PROVIDER` switching in `studybuddy/llm.py` (`daily/day03.md`)

### Phase 2: Your First AI Workflows (Days 4-7)
- **Day 4:** Built `explain_chain` and a two-step `study_chain` using `ChatPromptTemplate`, LCEL (`|`), `RunnableLambda`, and `StrOutputParser` in `studybuddy/chains.py`; tested school vs. college depth on Virtual Memory and ran `.batch()` across Virtual Memory and Paging, ACID Properties, and DNS (`daily/day04.md`)
- **Day 5:** Added Pydantic models (`Flashcard`, `FlashcardSet`, `QuizQuestion`, `QuizSet`) with option/index validators in `studybuddy/schemas.py`, added `make_flashcards()` and `make_quiz()` to `studybuddy/chains.py`, and ran a terminal quiz on Deadlocks and Paging catching a factual flaw in Q1 (`daily/day05.md`)
- **Day 6:** Built `studybuddy/chat.py` with a pinned StudyBuddy tutor persona, `new_history()`, `trim_history()`, and `chat(history, user_text)`; tested full history vs. a 4-message sliding window (`daily/day06.md`)