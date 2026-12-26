# Day 6: A Chatbot That Remembers

## Why LLMs Need Chat History on Every Turn
LLMs are stateless, meaning every API call starts from zero with no built-in memory of previous calls. To simulate memory, the application keeps a list of messages (`SystemMessage`, `HumanMessage`, `AIMessage`) and sends the conversation history back to the model on every turn.

## What I Built (`studybuddy/chat.py`)
- Added StudyBuddy's persona in `SYSTEM_PROMPT`: friendly, encouraging Core CS tutor (OS, DBMS, Computer Networks), concise answers (under 120 words unless asked for more), ends explanations with a check-your-understanding question, no emojis, and no inventing missing user details.
- Added `new_history()` to initialize a conversation pinned with the `SystemMessage`.
- Added `trim_history(history, max_messages=10)` to keep `history[0]` (the system message) plus only the last `max_messages` chat messages—slicing `history[1:]` first so the system message is never duplicated on early turns.
- Added `chat(history, user_text, max_messages=10)` returning `(reply_text, updated_history)`.

## Before vs. After Trimming Test (Same 4 Turns)

Prompts sent in both runs:
1. `Hi! My name is Sathya and my Operating Systems exam is on January 20.`
2. `Explain deadlock in 2 short lines.`
3. `Now explain paging in 2 short lines.`
4. `What is my name and when is my exam?`

| Turn | Full History (`max_messages=None`) | Trimmed History (`max_messages=4`) |
| --- | --- | --- |
| Turn 1 (Intro) | `3 msgs` (1 sys + 2 chat) - Greeted Sathya, noted Jan 20 exam | `3 msgs` (1 sys + 2 chat) - Greeted Sathya, noted Jan 20 exam |
| Turn 2 (Deadlock) | `5 msgs` (1 sys + 4 chat) - Turn 1 still in window | `5 msgs` (1 sys + 4 chat) - Turn 1 still in window |
| Turn 3 (Paging) | `7 msgs` (1 sys + 6 chat) - Turn 1 still in window | `5 msgs` (1 sys + 4 chat) - **Turn 1 evicted here** |
| Turn 4 (Recall test) | `9 msgs` (1 sys + 8 chat) - Recalled: *"Your name is Sathya, and your Operating Systems exam is on January 20."* | `5 msgs` (1 sys + 4 chat) - Forgot: *"I don't have that information."* |

## Key Observations
- **When it starts to forget:** With `max_messages=4` (two user-AI pairs), Turn 1 dropped out immediately after Turn 3 completed. On Turn 4, the model only saw the system message, Turn 2 (deadlock), and Turn 3 (paging)—leaving no trace of the name or exam date.
- **Persona rule held up:** Because `history[0]` remained pinned after trimming, StudyBuddy refused to fabricate an answer on Turn 4 and admitted it did not have the information.
- **Minor behavior note:** The model occasionally asked a check-your-understanding question even after a simple greeting (Turn 1 of `full` mode), and in `trim4` mode it dropped the bold label while still ending explanations with a question.
- **Tradeoff:** Keeping full history preserves recall but grows input tokens, cost, and latency on every turn. Trimming caps context size, at the cost of forgetting older details once they fall outside the window.