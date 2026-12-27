# Day 7: Mini Project - StudyBuddy v0.1 Web App (Streamlit)

## What I Built
- Added `app.py` to bring together Days 2-6 into a single browser-based Streamlit app for Core Computer Science topics (Operating Systems, DBMS, and Computer Networks).
- Wired `st.session_state` to keep conversation history (`history`) and tool outputs (`explain_result`, `flashcard_result`) alive across Streamlit reruns.
- Built a sidebar (`Study Tools`) with a **Topic** input, a **Level** selector (`school`, `college`, `professional`), two action buttons (**Explain** via `study_chain` and **Flashcards** via `make_flashcards()` with 5 cards rendered inside `st.expander` widgets), a **Clear Chat & Results** button, and a live chat memory counter (`X / 10 messages`).
- Connected the main chat interface (`st.chat_message` and `st.chat_input`) to `studybuddy/chat.py`, skipping `history[0]` so the pinned `SystemMessage` persona stays hidden while rendering user and assistant messages.
- Kept API keys completely out of `app.py`; model loading continues to go through `studybuddy/llm.py` and `.env`.
- Updated `requirements.txt` to include `streamlit`.
- Added an automatic retry wrapper (`_invoke_with_retry`) and stricter card-object instructions in `studybuddy/chains.py` for structured output tool-call glitches.
- Recorded a demo video and saved a screenshot of the app at `assets/studybuddy-v0.1.png`.

## How to Run Locally
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Issues Hit and Fixed
1. **`pip` timeout leading to `ModuleNotFoundError: No module named 'langchain_core'`:**
   - **What happened:** `pip install streamlit` hit `ReadTimeoutError` (15-second default timeout) against `pypi.org` and was cancelled before completing, so Streamlit was not installed inside `.venv`. Running `streamlit run app.py` fell back to a global Python installation (`C:\Users\Admin\AppData\Roaming\Python\Python314\site-packages\streamlit`), which did not have `langchain_core`.
   - **Fix:** Installed Streamlit directly into `.venv` with an extended timeout (`.\.venv\Scripts\python.exe -m pip install --default-timeout=120 --retries 10 streamlit`) and launched the app via `.\.venv\Scripts\python.exe -m streamlit run app.py` to avoid Windows `PATH` conflicts.

2. **Malformed JSON tool call on `FlashcardSet` (`HTTP 400 / tool_use_failed`):**
   - **What happened:** Generating flashcards for `ACID Properties in DBMS` failed Groq's schema validator because `openai/gpt-oss-20b` split the Isolation card across two separate objects (`/cards/2` had only `question`, `/cards/3` had only `answer`), turning 5 requested cards into 6 malformed entries.
   - **Fix:** Tightened `flashcard_prompt` in `studybuddy/chains.py` to state that each item must hold both `question` and `answer` in a single object, and wrapped structured output calls in `_invoke_with_retry()` (up to 3 attempts on Pydantic `ValidationError` or Groq `tool_use_failed` errors while still surfacing real errors like auth or rate limits).

## Phase 2 Milestone (v0.1)
- StudyBuddy v0.1 is complete and tagged as `v0.1`.
- Next up (Phase 3, Days 8-11): document-grounded RAG with source citations.