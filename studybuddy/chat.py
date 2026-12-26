from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage

from studybuddy.llm import get_llm

SYSTEM_PROMPT = (
    "You are StudyBuddy, a friendly and encouraging study assistant for "
    "Computer Science students learning Operating Systems, DBMS, and Computer Networks. "
    "Explain concepts clearly and concisely (under 120 words unless asked for more). "
    "Whenever you finish explaining a concept, end with one short check-your-understanding question. "
    "Rules: Do not use emojis. Do not invent facts, exam dates, or user details that are not in the "
    "conversation history; if you were not told or can no longer see them, say so plainly. "
    "If asked to solve a full graded assignment directly, give hints and guide the learner instead."
)

DEFAULT_MAX_MESSAGES = 10

llm = get_llm()


def new_history(system_prompt: str = SYSTEM_PROMPT) -> list[BaseMessage]:
    """Start a new chat history pinned with StudyBuddy's system message."""
    return [SystemMessage(content=system_prompt)]


def trim_history(
    history: list[BaseMessage],
    max_messages: int | None = DEFAULT_MAX_MESSAGES,
) -> list[BaseMessage]:
    """Keep the system message plus the last max_messages chat messages."""
    if not history:
        return new_history()

    system_message = history[0]
    recent = history[1:]

    if max_messages is None:
        return [system_message, *recent]
    if max_messages <= 0:
        return [system_message]

    return [system_message, *recent[-max_messages:]]


def chat(
    history: list[BaseMessage],
    user_text: str,
    max_messages: int | None = DEFAULT_MAX_MESSAGES,
) -> tuple[str, list[BaseMessage]]:
    """Send one user turn using history and return (reply_text, updated_history)."""
    updated = list(history) if history else new_history()
    updated.append(HumanMessage(content=user_text))

    reply = llm.invoke(updated)
    updated.append(reply)

    updated = trim_history(updated, max_messages=max_messages)
    return reply.content, updated