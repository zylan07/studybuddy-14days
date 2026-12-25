from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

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
        "You are a Computer Science study assistant. Generate exactly {count} clear, accurate flashcards for a college learner. Keep each answer to one concise line. Return structured output matching the schema.",
    ),
    ("human", "Create {count} flashcards about {topic}."),
])

quiz_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a Computer Science study assistant. Generate exactly {count} multiple-choice quiz questions for a college learner. Each question must have exactly 4 distinct options and a 0-based correct_index (0, 1, 2, or 3). Return structured output matching the schema.",
    ),
    ("human", "Create {count} quiz questions about {topic}."),
])


def make_flashcards(topic: str, count: int = 5) -> FlashcardSet:
    card_chain = flashcard_prompt | llm.with_structured_output(FlashcardSet)
    return card_chain.invoke({"topic": topic, "count": count})


def make_quiz(topic: str, count: int = 3) -> QuizSet:
    quiz_chain = quiz_prompt | llm.with_structured_output(QuizSet)
    return quiz_chain.invoke({"topic": topic, "count": count})