# StudyBuddy (14 Days of AI Agents)

StudyBuddy is an AI study assistant for Core Computer Science fundamentals (Operating Systems, DBMS, and Computer Networks), built across the 14 Days of AI Agents challenge by Indian Data Club and Codebasics. Over 14 days, it evolves from basic LLM API calls and LangChain prompt chains into structured flashcards and quizzes, conversation memory, a Streamlit web interface, a document-grounded RAG pipeline with source citations, and an n8n AI Agent backed by a persistent vector database and NVIDIA NIMs.

## Tech Stack (So Far)
- Python 3 + `.venv`
- LangChain (`langchain`, `langchain-groq`, `langchain-ollama`)
- Groq (`openai/gpt-oss-20b` default) and local Ollama (`llama3.2:1b-instruct-q4_K_M`)

## Daily Progress

### Phase 1: Kick Start (Days 1-3)
- **Day 1:** AI vs ML vs DL vs GenAI, LLM training stages, chatbot vs agent comparison, and non-determinism / grounding tests (`daily/day01.md`)
- **Day 2:** Python `.venv` setup, `.env` secret management, `get_llm()` wrapper with `ChatGroq` in `studybuddy/llm.py`, plus system-prompt persona and temperature (0 vs 1) tests (`daily/day02.md`)
- **Day 3:** 3-model benchmark on Core CS prompts comparing Groq Large (`openai/gpt-oss-120b`), Groq Small (`openai/gpt-oss-20b`), and local Ollama (`llama3.2:1b-instruct-q4_K_M`), plus `LLM_PROVIDER` switching in `studybuddy/llm.py` (`daily/day03.md`)