import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

DEFAULT_MODEL = "openai/gpt-oss-20b"


def get_llm(model: str | None = None, temperature: float = 0.3) -> ChatGroq:
    model_name = model or os.getenv("GROQ_MODEL", DEFAULT_MODEL)
    return ChatGroq(model=model_name, temperature=temperature)