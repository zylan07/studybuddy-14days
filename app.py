import streamlit as st
from langchain_core.messages import HumanMessage

from studybuddy.chains import make_flashcards, study_chain
from studybuddy.chat import DEFAULT_MAX_MESSAGES, chat, new_history

st.set_page_config(page_title="StudyBuddy", layout="centered")

# Keep conversation and latest tool results alive across Streamlit reruns
if "history" not in st.session_state:
    st.session_state.history = new_history()
if "explain_result" not in st.session_state:
    st.session_state.explain_result = None
if "flashcard_result" not in st.session_state:
    st.session_state.flashcard_result = None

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
    memory_status = st.empty()

    if st.button("Clear Chat & Results"):
        st.session_state.history = new_history()
        st.session_state.explain_result = None
        st.session_state.flashcard_result = None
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
        except Exception as exc:
            st.error(f"Could not generate flashcards for '{cleaned_topic}': {exc}")

# Display Explain or Flashcards output above the chat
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