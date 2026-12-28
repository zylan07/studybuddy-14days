import time

import streamlit as st
from langchain_core.messages import HumanMessage

from studybuddy.chains import (
    make_flashcards,
    study_chain,
    summarise_map_reduce,
    summarise_stuff,
)
from studybuddy.chat import DEFAULT_MAX_MESSAGES, chat, new_history
from studybuddy.loaders import load_all

st.set_page_config(page_title="StudyBuddy", layout="centered")

# Keep conversation and latest tool results alive across Streamlit reruns
if "history" not in st.session_state:
    st.session_state.history = new_history()
if "explain_result" not in st.session_state:
    st.session_state.explain_result = None
if "flashcard_result" not in st.session_state:
    st.session_state.flashcard_result = None
if "notes_summary_result" not in st.session_state:
    st.session_state.notes_summary_result = None

st.title("StudyBuddy")
st.caption("Core CS AI Study Assistant — Operating Systems, DBMS, and Computer Networks")

with st.sidebar:
    st.header("Study Tools")
    topic = st.text_input(
        "Topic",
        placeholder="e.g., Virtual Memory, ACID, DNS",
    )
    level = st.selectbox(
        "Level (for Explain)",
        ["school", "college", "professional"],
        index=1,
    )

    col1, col2 = st.columns(2)
    explain_clicked = col1.button("Explain")
    flashcards_clicked = col2.button("Flashcards")

    st.divider()
    st.subheader("My Notes (data/)")
    summary_method = st.radio(
        "Summary method",
        ["map-reduce", "stuff"],
        horizontal=True,
    )
    summarise_clicked = st.button("Summarise my notes")

    st.divider()
    memory_status = st.empty()

    if st.button("Clear Chat & Results"):
        st.session_state.history = new_history()
        st.session_state.explain_result = None
        st.session_state.flashcard_result = None
        st.session_state.notes_summary_result = None
        st.rerun()

    st.caption("Switch between Groq and Ollama using LLM_PROVIDER in .env.")

# Handle sidebar buttons
if explain_clicked:
    cleaned_topic = topic.strip()
    if not cleaned_topic:
        st.warning("Enter a topic in the sidebar before clicking Explain.")
    else:
        try:
            with st.spinner(f"Explaining {cleaned_topic}..."):
                points = study_chain.invoke({"level": level, "topic": cleaned_topic})
            st.session_state.explain_result = {
                "topic": cleaned_topic,
                "level": level,
                "points": points,
            }
            st.session_state.flashcard_result = None
            st.session_state.notes_summary_result = None
        except Exception as exc:
            st.error(f"Could not explain '{cleaned_topic}': {exc}")

if flashcards_clicked:
    cleaned_topic = topic.strip()
    if not cleaned_topic:
        st.warning("Enter a topic in the sidebar before clicking Flashcards.")
    else:
        try:
            with st.spinner(f"Generating 5 flashcards for {cleaned_topic}..."):
                card_set = make_flashcards(cleaned_topic, count=5)
            st.session_state.flashcard_result = card_set
            st.session_state.explain_result = None
            st.session_state.notes_summary_result = None
        except Exception as exc:
            st.error(f"Could not generate flashcards for '{cleaned_topic}': {exc}")

if summarise_clicked:
    try:
        with st.spinner(f"Loading data/ and summarising ({summary_method})..."):
            started = time.perf_counter()
            docs = load_all("data")
            if not docs:
                st.warning("No PDF or TXT files with readable text were found in data/.")
            else:
                sources = sorted(
                    {str(doc.metadata.get("source", "unknown")) for doc in docs}
                )
                if summary_method == "stuff":
                    combined_text = "\n\n".join(doc.page_content for doc in docs)
                    summary = summarise_stuff(combined_text)
                else:
                    _, summary = summarise_map_reduce(docs)
                elapsed = time.perf_counter() - started
                st.session_state.notes_summary_result = {
                    "method": summary_method,
                    "doc_count": len(docs),
                    "sources": sources,
                    "elapsed": elapsed,
                    "summary": summary,
                }
                st.session_state.explain_result = None
                st.session_state.flashcard_result = None
    except Exception as exc:
        st.error(f"Could not summarise notes in data/: {exc}")

# Display Explain, Flashcards, or Notes Summary output above the chat
if st.session_state.explain_result is not None:
    data = st.session_state.explain_result
    with st.container(border=True):
        st.subheader(f"Revision Points: {data['topic']} ({data['level']})")
        st.markdown(data["points"])

if st.session_state.flashcard_result is not None:
    card_set = st.session_state.flashcard_result
    with st.container(border=True):
        st.subheader(f"Flashcards: {card_set.topic}")
        for idx, card in enumerate(card_set.cards, start=1):
            with st.expander(f"Card {idx}: {card.question}"):
                st.write(card.answer)

if st.session_state.notes_summary_result is not None:
    data = st.session_state.notes_summary_result
    with st.container(border=True):
        st.subheader(f"Notes Summary ({data['method']})")
        st.caption(
            f"Loaded {data['doc_count']} document(s) from {', '.join(data['sources'])} "
            f"in {data['elapsed']:.2f}s"
        )
        st.markdown(data["summary"])

# Render chat history (skip index 0, which holds the pinned SystemMessage)
for msg in st.session_state.history[1:]:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(msg.content)

# Bottom chat box using Day 6 persona and sliding-window memory
if user_prompt := st.chat_input("Ask a question about OS, DBMS, or Computer Networks"):
    with st.chat_message("user"):
        st.markdown(user_prompt)

    try:
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                reply_text, updated_history = chat(st.session_state.history, user_prompt)
            st.markdown(reply_text)
        st.session_state.history = updated_history
    except Exception as exc:
        st.error(f"Could not get a reply: {exc}")

chat_msg_count = max(len(st.session_state.history) - 1, 0)
memory_status.caption(f"Chat memory: {chat_msg_count} / {DEFAULT_MAX_MESSAGES} messages")