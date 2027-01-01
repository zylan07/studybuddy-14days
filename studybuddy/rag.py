from functools import lru_cache

from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnablePassthrough

from studybuddy.kb import get_retriever
from studybuddy.llm import get_llm

NOT_FOUND_TEXT = "I don't know from these notes."
DEFAULT_K = 6
DEFAULT_SEARCH_TYPE = "similarity"

rag_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        (
            "You are StudyBuddy, a grounded Computer Science study assistant. "
            "Answer the question using ONLY facts explicitly stated in the Context below. "
            "Do NOT use outside knowledge, training memory, or guesswork, even for basic CS concepts. "
            "Do not merge two separate facts or conditions into one claim unless the Context says they are the same. "
            "Ignore retrieved passages that are unrelated to the question (such as printed page headers or footers). "
            f'If the Context does not contain enough information to answer, reply with EXACTLY: "{NOT_FOUND_TEXT}" '
            "and nothing else (never append 'Sources:' or 'Sources: None'). "
            "When you do answer, stay concise and end with a final line starting with 'Sources:' "
            "listing ONLY the exact [source p.X] labels you actually used from the Context. "
            "Do not use emojis.\n\n"
            "Context:\n{context}"
        ),
    ),
    ("human", "{question}"),
])


def format_source(doc: Document) -> str:
    """Format a Document's source path and 1-based page number for citations."""
    source = str(doc.metadata.get("source", "unknown")).replace("\\", "/")
    page_label = doc.metadata.get("page_label")
    page = doc.metadata.get("page")

    if page_label is not None and str(page_label).strip():
        return f"{source} p.{page_label}"
    if isinstance(page, int):
        return f"{source} p.{page + 1}"
    return f"{source} p.-"


def format_docs(docs: list[Document]) -> str:
    """Format retrieved chunks with [source p.X] tags for the RAG prompt."""
    return "\n\n".join(
        f"[{format_source(doc)}]\n{doc.page_content}"
        for doc in docs
    )


@lru_cache(maxsize=8)
def _cached_retriever(k: int = DEFAULT_K, search_type: str = DEFAULT_SEARCH_TYPE):
    return get_retriever(k=k, search_type=search_type)


@lru_cache(maxsize=1)
def _cached_llm():
    return get_llm()


def _retrieve_and_format(question: str) -> str:
    docs = _cached_retriever(DEFAULT_K, DEFAULT_SEARCH_TYPE).invoke(question)
    return format_docs(docs)


rag_chain = (
    {
        "context": RunnableLambda(_retrieve_and_format),
        "question": RunnablePassthrough(),
    }
    | rag_prompt
    | RunnableLambda(lambda prompt_value: _cached_llm().invoke(prompt_value))
    | StrOutputParser()
)


def ask_notes(
    question: str,
    k: int = DEFAULT_K,
    search_type: str = DEFAULT_SEARCH_TYPE,
) -> dict:
    """Retrieve chunks once, generate a grounded answer, and return both for UI display."""
    cleaned_question = question.strip()
    if not cleaned_question:
        raise ValueError("Question cannot be empty.")

    docs = _cached_retriever(k, search_type).invoke(cleaned_question)
    context = format_docs(docs)
    answer_chain = rag_prompt | _cached_llm() | StrOutputParser()
    answer = answer_chain.invoke({"context": context, "question": cleaned_question})

    return {
        "question": cleaned_question,
        "answer": answer,
        "sources": docs,
    }