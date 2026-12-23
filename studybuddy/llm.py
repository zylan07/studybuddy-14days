import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama

load_dotenv()

DEFAULT_GROQ_MODEL = "openai/gpt-oss-20b"
DEFAULT_OLLAMA_MODEL = "llama3.2:1b-instruct-q4_K_M"


def get_llm(
    provider: str | None = None,
    model: str | None = None,
    temperature: float = 0.3,
):
    selected_provider = (provider or os.getenv("LLM_PROVIDER", "groq")).strip().lower()

    if selected_provider == "groq":
        model_name = model or os.getenv("GROQ_MODEL", DEFAULT_GROQ_MODEL)
        return ChatGroq(model=model_name, temperature=temperature)

    if selected_provider == "ollama":
        model_name = model or os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL)
        return ChatOllama(model=model_name, temperature=temperature)

    raise ValueError(
        f"Unsupported LLM_PROVIDER: '{selected_provider}'. Use 'groq' or 'ollama'."
    )