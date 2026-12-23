"""Streamlit interface for the Chicago Library FAQ Chatbot.

Run:
    streamlit run app.py
"""

import streamlit as st

from src.chatbot import LibraryFAQChatbot, load_entries

st.set_page_config(
    page_title="Chicago Library FAQ Chatbot",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .stApp {
        background: linear-gradient(180deg, #f4f7fb 0%, #ffffff 320px);
    }
    .hero {
        background: linear-gradient(135deg, #123a6d 0%, #1b6ca8 55%, #2a9d8f 100%);
        border-radius: 20px;
        padding: 2.2rem 2.4rem;
        color: #ffffff;
        margin-bottom: 1.2rem;
        box-shadow: 0 12px 32px rgba(18, 58, 109, 0.25);
    }
    .hero h1 {
        color: #ffffff;
        font-size: 2.4rem;
        margin: 0 0 0.5rem 0;
        line-height: 1.15;
    }
    .hero p {
        color: #e8f2fb;
        font-size: 1.08rem;
        margin: 0;
        max-width: 760px;
    }
    .stat-card {
        background: #ffffff;
        border: 1px solid #dbe6f2;
        border-radius: 16px;
        padding: 1rem 1.1rem;
        text-align: center;
        box-shadow: 0 4px 14px rgba(18, 58, 109, 0.07);
    }
    .stat-number {
        font-size: 1.9rem;
        font-weight: 800;
        color: #123a6d;
        line-height: 1.1;
    }
    .stat-label {
        color: #5b7186;
        font-size: 0.88rem;
        margin-top: 0.2rem;
    }
    .answer-card {
        background: #ffffff;
        border: 1px solid #dbe6f2;
        border-left: 6px solid #2a9d8f;
        border-radius: 16px;
        padding: 1.3rem 1.5rem;
        margin: 0.8rem 0;
        box-shadow: 0 6px 20px rgba(18, 58, 109, 0.09);
    }
    .answer-library {
        color: #123a6d;
        font-size: 1.25rem;
        font-weight: 800;
        margin-bottom: 0.35rem;
    }
    .answer-topic {
        display: inline-block;
        background: #e6f4f1;
        color: #17705f;
        border-radius: 999px;
        padding: 0.15rem 0.7rem;
        font-size: 0.8rem;
        font-weight: 700;
        text-transform: capitalize;
        margin-bottom: 0.7rem;
    }
    .answer-text {
        color: #24384d;
        font-size: 1.05rem;
        line-height: 1.6;
    }
    .match-card {
        background: #f8fbfe;
        border: 1px solid #e2ecf6;
        border-radius: 12px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.55rem;
        color: #33475e;
    }
    .footer-note {
        color: #71869b;
        font-size: 0.88rem;
        text-align: center;
        margin-top: 2rem;
    }
    div[data-testid="stButton"] > button {
        border-radius: 999px;
        border: 1px solid #b9d2e8;
        background: #ffffff;
        color: #123a6d;
        font-weight: 600;
    }
    div[data-testid="stButton"] > button:hover {
        border-color: #1b6ca8;
        color: #1b6ca8;
        background: #eef6fd;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

entries = load_entries()
bot = LibraryFAQChatbot(entries)
all_libraries = sorted({e["library"] for e in entries})
public_count = len({e["library"] for e in entries if e.get("type") == "public"})
academic_count = len({e["library"] for e in entries if e.get("type") == "academic"})

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("## 📚 Libraries covered")
    library_type = st.radio(
        "Library type",
        ["All", "Public", "Academic"],
        horizontal=True,
    )
    if library_type == "All":
        visible_libraries = all_libraries
    else:
        visible_libraries = sorted(
            {e["library"] for e in entries if e.get("type") == library_type.lower()}
        )
    choice = st.selectbox(
        "Choose a library (optional)",
        ["All libraries"] + visible_libraries,
        help="Leave as All libraries and name the library in your question, "
        "or pick one library to search only its FAQs.",
    )
    st.markdown("---")
    for name in visible_libraries:
        count = sum(1 for e in entries if e["library"] == name)
        st.markdown(f"- **{name}** · {count} FAQs")
    st.markdown("---")
    st.caption(
        "Answers come from official library websites and always show the "
        "source link. Hours and policies change — check the source for "
        "current information."
    )

# ---------- Hero ----------
st.markdown(
    """
    <div class="hero">
        <h1>📚 Chicago Library FAQ Chatbot</h1>
        <p>Ask about renewals, library cards, study rooms, research help,
        hours, eBooks, and more — across Chicago's public and academic
        libraries. Every answer cites its official source.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------- Stats ----------
col1, col2, col3, col4 = st.columns(4)
for col, number, label in [
    (col1, len(all_libraries), "Libraries"),
    (col2, public_count, "Public library system"),
    (col3, academic_count, "Academic libraries"),
    (col4, len(entries), "FAQ answers"),
]:
    with col:
        st.markdown(
            f'<div class="stat-card"><div class="stat-number">{number}</div>'
            f'<div class="stat-label">{label}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown("")

# ---------- Example questions ----------
EXAMPLES = [
    "How do I renew my Chicago Public Library books?",
    "How can I chat with a UIC librarian?",
    "Can visitors use the University of Chicago Library?",
    "How do I contact Dominican University's library?",
    "Can I reserve a study room?",
    "How do eBooks work at CPL?",
]

if "question" not in st.session_state:
    st.session_state.question = ""

st.markdown("#### Try an example")
example_cols = st.columns(3)
for i, example in enumerate(EXAMPLES):
    with example_cols[i % 3]:
        if st.button(example, key=f"example-{i}", use_container_width=True):
            st.session_state.question = example

# ---------- Ask ----------
question = st.text_input(
    "Your question",
    key="question",
    placeholder="e.g. How do I renew my books? Name the library for best results.",
)
ask_clicked = st.button("Ask the chatbot", type="primary")

if (ask_clicked or question) and question.strip():
    library = None if choice == "All libraries" else choice
    results = bot.ask(question, library=library, top_k=4)

    if not results or results[0]["confidence"] < 0.05:
        st.warning(
            "No confident match found. Try naming the library in your "
            "question, choose a library in the sidebar, or browse the "
            "FAQs below."
        )
    else:
        best = results[0]
        confidence_pct = round(best["confidence"] * 100)
        st.markdown(
            f"""
            <div class="answer-card">
                <div class="answer-library">{best['library']}</div>
                <span class="answer-topic">{best.get('topic', 'faq')}</span>
                <div class="answer-text">{best['answer']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        meta_col, source_col = st.columns([1, 2])
        with meta_col:
            st.metric("Match confidence", f"{confidence_pct}%")
        with source_col:
            st.markdown("**Official source**")
            st.markdown(f"[{best['source_url']}]({best['source_url']})")
            st.caption("Check the source link for current hours and policies.")

        if len(results) > 1:
            st.markdown("#### Other possible matches")
            for result in results[1:]:
                st.markdown(
                    f'<div class="match-card"><strong>{result["library"]}</strong> — '
                    f'{result["question"]} '
                    f'(<a href="{result["source_url"]}" target="_blank">source</a>)</div>',
                    unsafe_allow_html=True,
                )

# ---------- Browse ----------
st.markdown("---")
with st.expander("Browse all FAQ questions by library"):
    for name in all_libraries:
        st.markdown(f"**{name}**")
        for entry in [e for e in entries if e["library"] == name]:
            st.markdown(
                f"- {entry['question']} "
                f"([source]({entry['source_url']}))"
            )

st.markdown(
    '<div class="footer-note">A learning project by Hassan Zamir · '
    "Not an official service of any library listed · "
    "Answers are retrieved from official library FAQ pages, not generated.</div>",
    unsafe_allow_html=True,
)
