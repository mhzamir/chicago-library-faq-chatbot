"""Streamlit interface for the Chicago Library FAQ Chatbot.

Run:
    streamlit run app.py
"""

import streamlit as st

from src.chatbot import LibraryFAQChatbot, load_entries

st.set_page_config(page_title="Chicago Library FAQ Chatbot", page_icon="📚")
st.title("📚 Chicago Library FAQ Chatbot")
st.write(
    "Ask a question about Chicago-area public and academic libraries. "
    "Answers come from official library FAQ pages and always show the source."
)

entries = load_entries()
bot = LibraryFAQChatbot(entries)
libraries = ["All libraries"] + sorted({e["library"] for e in entries})
choice = st.selectbox("Library", libraries)
question = st.text_input(
    "Your question",
    placeholder="How do I renew my Chicago Public Library books?",
)

if st.button("Ask") and question.strip():
    library = None if choice == "All libraries" else choice
    results = bot.ask(question, library=library, top_k=3)
    if not results or results[0]["confidence"] < 0.05:
        st.warning(
            "No confident match found. Try naming the library, "
            "or check the library website directly."
        )
    else:
        best = results[0]
        st.subheader(best["library"])
        st.write(best["answer"])
        st.markdown(f"**Source:** [{best['source_url']}]({best['source_url']})")
        st.caption(f"Confidence: {best['confidence']}")
        st.info("Hours and policies change. Check the source link for current information.")

        if len(results) > 1:
            st.markdown("**Other possible matches**")
            for result in results[1:]:
                st.markdown(
                    f"- {result['library']}: {result['question']} "
                    f"([source]({result['source_url']}))"
                )
