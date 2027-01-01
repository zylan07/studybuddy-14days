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
from studybuddy.rag import DEFAULT_K, ask_notes, format_source

st.set_page_config(page_title="StudyBuddy v0.2", layout="centered")

# Keep conversation, RAG history, and latest tool outputs alive across reruns
if "history" not in st.session_state:
    st.session_state.history = new_history()
if "rag_history" not in st.session_state:
    st.session_state.rag_history = []
if "explain_result" not in st.session_state:
    st.session_state.explain_result = None
if "flashcard_result" not in st.session_state:
    st.session_state.flashcard_result = None
if "notes_summary_result" not in st.session_state:
    st.session_state.notes_summary_result = None

st.title("StudyBuddy v0.2")
st.caption("Core CS AI Study Assistant — Operating Systems, DBMS, and Computer Networks")

with st.sidebar:
    st.header("Mode")
    mode = st.radio(
        "Choose assistant mode",
        ["Chat", "Ask my notes"],
        horizontal=True,
    )

    rag_k = DEFAULT_K
    rag_search_type = "similarity"
    if mode == "Ask my notes":
        rag_k = st.slider("Chunks to retrieve (k)", min_value=2, max_value=6, value=DEFAULT_K)
        rag_search_type = st.radio(
            "Retrieval method",
            ["similarity", "mmr"],
            horizontal=True,
        )

    st.divider()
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
    status_placeholder = st.empty()

    if st.button("Clear Chat & Results"):
        st.session_state.history = new_history()
        st.session_state.rag_history = []
        st.session_state.explain_result = None
        st.session_state.flashcard_result = None
        st.session_state.notes_summary_result = None
        st.rerun()

    st.caption("Switch between Groq and Ollama using LLM_PROVIDER in .env.")

# Handle sidebar study tools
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
                    {str(doc.metadata.get("source", "unknown")).replace("\\", "/") for doc in docs}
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

# Display active sidebar tool output above the main conversation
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

# Main pane: Chat mode vs Ask my notes (RAG) mode
if mode == "Chat":
    for msg in st.session_state.history[1:]:
        role = "user" if isinstance(msg, HumanMessage) else "assistant"
        with st.chat_message(role):
            st.markdown(msg.content)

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
    status_placeholder.caption(f"Chat memory: {chat_msg_count} / {DEFAULT_MAX_MESSAGES} messages")
else:
    st.caption("Ask my notes mode — answers strictly from data/ via Chroma with source citations.")

    for entry in st.session_state.rag_history:
        with st.chat_message("user"):
            st.markdown(entry["question"])
        with st.chat_message("assistant"):
            st.markdown(entry["answer"])
            with st.expander(f"Sources retrieved ({len(entry['sources'])} chunk(s))"):
                for idx, doc in enumerate(entry["sources"], start=1):
                    st.markdown(f"**[{idx}] {format_source(doc)}**")
                    st.caption(" ".join(doc.page_content.split()))

    if rag_question := st.chat_input("Ask a question covered by your notes in data/"):
        with st.chat_message("user"):
            st.markdown(rag_question)

        try:
            with st.chat_message("assistant"):
                with st.spinner("Searching notes and generating answer..."):
                    result = ask_notes(
                        rag_question,
                        k=rag_k,
                        search_type=rag_search_type,
                    )
                st.markdown(result["answer"])
                with st.expander(f"Sources retrieved ({len(result['sources'])} chunk(s))"):
                    for idx, doc in enumerate(result["sources"], start=1):
                        st.markdown(f"**[{idx}] {format_source(doc)}**")
                        st.caption(" ".join(doc.page_content.split()))
            st.session_state.rag_history.append(result)
        except Exception as exc:
            st.error(f"Could not answer from notes: {exc}")

    status_placeholder.caption(f"Notes questions this session: {len(st.session_state.rag_history)}")