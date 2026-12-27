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


def make_flashcards(topic: str, count: int = 5) -> FlashcardSet:
    card_chain = flashcard_prompt | llm.with_structured_output(FlashcardSet)
    return _invoke_with_retry(card_chain, {"topic": topic, "count": count})


def make_quiz(topic: str, count: int = 3) -> QuizSet:
    quiz_chain = quiz_prompt | llm.with_structured_output(QuizSet)
    return _invoke_with_retry(quiz_chain, {"topic": topic, "count": count})