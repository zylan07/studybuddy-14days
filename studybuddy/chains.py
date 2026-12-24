from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

from studybuddy.llm import get_llm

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