from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda
from pydantic import ValidationError

from studybuddy.llm import get_llm
from studybuddy.schemas import FlashcardSet, QuizSet

llm = get_llm()

explain_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You explain Computer Science topics clearly to a {level} learner in under 120 words.",
    ),
    ("human", "Explain {topic}."),
])

explain_chain = explain_prompt | llm | StrOutputParser()

revision_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You turn technical study explanations into exactly 3 concise revision bullet points. Do not use emojis.",
    ),
    ("human", "Turn this into 3 short revision bullet points:\n\n{text}"),
])

to_revision_input = RunnableLambda(lambda text: {"text": text})

study_chain = (
    explain_chain
    | to_revision_input
    | revision_prompt
    | llm
    | StrOutputParser()
)

summarise_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You are a Computer Science study assistant. Summarise the provided study material "
            "clearly for a college learner in 5 concise bullet points. Stick strictly to the given text "
            "and do not invent extra facts. Do not use emojis."
        ),
    ),
    ("human", "Summarise this material in 5 bullet points:\n\n{text}"),
])

summarise_chain = summarise_prompt | llm | StrOutputParser()

reduce_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You combine section summaries of Computer Science study notes into one unified, "
            "non-redundant summary of 5 to 7 concise bullet points. Stick strictly to the provided "
            "summaries and do not invent extra facts. Do not use emojis."
        ),
    ),
    ("human", "Combine these partial summaries into one final summary:\n\n{text}"),
])

reduce_chain = reduce_prompt | llm | StrOutputParser()

flashcard_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You are a Computer Science study assistant. Generate exactly {count} clear, accurate "
            "flashcards for a college learner. Keep each answer to one concise line. "
            "Every item in cards must be a single object containing both 'question' and 'answer'. "
            "Return structured output matching the schema."
        ),
    ),
    ("human", "Create {count} flashcards about {topic}."),
])

quiz_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You are a Computer Science study assistant. Generate exactly {count} multiple-choice "
            "quiz questions for a college learner. Each question must have exactly 4 distinct options "
            "and a 0-based correct_index (0, 1, 2, or 3). Return structured output matching the schema."
        ),
    ),
    ("human", "Create {count} quiz questions about {topic}."),
])


def _invoke_with_retry(chain, payload: dict, max_attempts: int = 3):
    for attempt in range(1, max_attempts + 1):
        try:
            return chain.invoke(payload)
        except Exception as exc:
            err_text = str(exc)
            is_schema_glitch = isinstance(exc, ValidationError) or (
                "tool_use_failed" in err_text
                or "Tool call validation failed" in err_text
            )
            if not is_schema_glitch or attempt == max_attempts:
                raise


def summarise_stuff(text: str, max_chars: int = 8000) -> str:
    """Stuff method: send up to max_chars of cleaned text in a single prompt."""
    cleaned = " ".join(text.split())[:max_chars]
    if not cleaned:
        raise ValueError("No text content available to summarise.")
    return summarise_chain.invoke({"text": cleaned})


def summarise_map_reduce(
    docs: list[Document],
    max_chunk_chars: int = 6000,
    max_concurrency: int = 2,
) -> tuple[list[str], str]:
    """Map-reduce method: summarise each Document, then merge partial summaries."""
    payloads = []
    for doc in docs:
        cleaned = " ".join(doc.page_content.split())[:max_chunk_chars]
        if cleaned:
            payloads.append({"text": cleaned})

    if not payloads:
        raise ValueError("No readable text found in the provided documents.")

    page_summaries = summarise_chain.batch(
        payloads,
        config={"max_concurrency": max_concurrency},
    )

    if len(page_summaries) == 1:
        return page_summaries, page_summaries[0]

    combined = "\n\n".join(
        f"Section {idx}:\n{summary}"
        for idx, summary in enumerate(page_summaries, start=1)
    )
    final_summary = reduce_chain.invoke({"text": combined})
    return page_summaries, final_summary


def make_flashcards(topic: str, count: int = 5) -> FlashcardSet:
    card_chain = flashcard_prompt | llm.with_structured_output(FlashcardSet)
    return _invoke_with_retry(card_chain, {"topic": topic, "count": count})


def make_quiz(topic: str, count: int = 3) -> QuizSet:
    quiz_chain = quiz_prompt | llm.with_structured_output(QuizSet)
    return _invoke_with_retry(quiz_chain, {"topic": topic, "count": count})