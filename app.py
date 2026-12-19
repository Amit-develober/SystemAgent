"""Streamlit interface for the Gemini desktop agent."""

import streamlit as st
from google import genai
from google.genai import errors, types
from google.genai.chats import Chat

from agent import SYSTEM_INSTRUCTION, TOOLS
from config import MODEL_NAME


PAGE_CSS = """
<style>
:root {
  --canvas:#f6f7fb; --sidebar:#fff; --surface:#fff; --surface-soft:#f8f9fd;
  --text:#171a2b; --muted:#747b91; --border:#e7e9f1;
  --accent:#6657e8; --accent-dark:#5143cf; --accent-soft:#efedff; --success:#15966b;
}
html,body,[class*="css"] {font-family:Inter,ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--text);}
[data-testid="stAppViewContainer"] {background:var(--canvas);}
[data-testid="stHeader"] {background:transparent;}
section.main > div {max-width:1120px;padding:1.65rem 2.25rem 7rem;}
[data-testid="stSidebar"] > div:first-child {background:var(--sidebar);border-right:1px solid var(--border);}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {color:var(--text);}
.brand {display:flex;align-items:center;gap:.75rem;padding:.45rem .25rem 1.55rem;}
.brand-mark {display:grid;place-items:center;width:39px;height:39px;border-radius:13px;background:linear-gradient(145deg,#796bff,#5545d5);color:white;font-size:1.15rem;box-shadow:0 8px 20px #6657e833;}
.brand-name {font-size:1rem;font-weight:780;letter-spacing:-.035em;color:#1b1d30;}
.brand-sub {font-size:.68rem;color:#8b90a2;margin-top:.12rem;}
.sidebar-label {margin:1.25rem .2rem .55rem;color:#969bad;font-size:.64rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;}
.workspace-card {margin-top:1.5rem;padding:1rem;border:1px solid var(--border);border-radius:15px;background:linear-gradient(145deg,#fbfbff,#f3f2ff);}
.workspace-card strong {display:block;color:var(--text);font-size:.76rem;}
.workspace-card span {display:block;margin-top:.35rem;color:var(--muted);font-size:.68rem;line-height:1.5;}
.workspace-card:before {content:"";display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--success);margin-right:7px;}
.workspace-topbar {display:flex;align-items:center;justify-content:space-between;margin-bottom:3.3rem;padding:.25rem 0 1rem;border-bottom:1px solid var(--border);color:var(--muted);font-size:.75rem;}
.topbar-status {display:flex;align-items:center;gap:.45rem;padding:.38rem .7rem;border:1px solid #d9f1e6;border-radius:99px;background:#f1fbf6;color:#16845f;font-size:.68rem;font-weight:700;}
.topbar-status:before {content:"";width:6px;height:6px;border-radius:50%;background:#19a875;box-shadow:0 0 0 3px #19a87520;}
.workspace-heading {max-width:760px;margin:0 0 2.3rem;text-align:left;}
.workspace-kicker {display:inline-flex;align-items:center;gap:.4rem;margin-bottom:.85rem;padding:.38rem .68rem;border:1px solid #e2dfff;border-radius:99px;background:var(--accent-soft);color:var(--accent-dark);font-size:.65rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;}
.workspace-heading h1 {margin:0;color:#191b2e;font-size:clamp(2.25rem,4.6vw,3.35rem);font-weight:760;letter-spacing:-.065em;line-height:1.08;}
.workspace-heading p {max-width:620px;margin:.85rem 0 0;color:var(--muted);font-size:.94rem;line-height:1.7;}
.task-section-label {margin:0 0 .85rem;color:#858ba0;font-size:.66rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;}
[data-testid="stVerticalBlockBorderWrapper"] {border:1px solid var(--border);border-radius:18px;background:var(--surface);box-shadow:0 5px 20px #25294a08;transition:border-color .2s,transform .2s,box-shadow .2s;}
[data-testid="stVerticalBlockBorderWrapper"]:hover {border-color:#d8d4ff;box-shadow:0 12px 28px #4b42a00d;transform:translateY(-2px);}
.task-icon {display:grid;place-items:center;width:40px;height:40px;margin:.1rem 0 .8rem;border:1px solid #e7e4ff;border-radius:13px;background:var(--accent-soft);color:var(--accent);font-size:1.08rem;}
.task-title {color:var(--text);font-size:.91rem;font-weight:760;letter-spacing:-.02em;}
.task-description {min-height:42px;margin-top:.4rem;color:var(--muted);font-size:.75rem;line-height:1.55;}
[data-testid="stChatMessage"] {gap:.8rem;padding:.55rem 0;}
[data-testid="stChatMessage"] > div:nth-child(2) {max-width:820px;padding:1rem 1.15rem;border:1px solid var(--border);border-radius:17px;background:var(--surface);box-shadow:0 5px 18px #25294a08;}
[data-testid="stChatInput"] {border:1px solid #dfe2ed;border-radius:19px;background:white;box-shadow:0 12px 36px #25294a12;}
[data-testid="stChatInput"]:focus-within {border-color:#aaa1ff;box-shadow:0 0 0 3px #6657e815,0 12px 36px #25294a12;}
[data-testid="stChatInput"] textarea {color:var(--text);}
[data-testid="stSidebar"] div.stButton > button {justify-content:flex-start;min-height:40px;border:1px solid transparent;border-radius:11px;background:transparent;color:#626a80;font-size:.78rem;font-weight:600;}
[data-testid="stSidebar"] div.stButton > button:hover {border-color:var(--border);background:#f7f7fc;color:var(--text);}
[data-testid="stSidebar"] div.stButton > button[kind="primary"] {justify-content:center;margin-bottom:.35rem;border:0;background:linear-gradient(120deg,#6c5ce7,#5749d3);color:white;box-shadow:0 7px 16px #6657e82b;}
section.main div.stButton > button {width:100%;min-height:38px;border:1px solid #e4e5ef;border-radius:11px;background:#fafaff;color:#5e5a9a;font-size:.75rem;font-weight:700;transition:all .18s;}
section.main div.stButton > button:hover {border-color:#c9c3ff;background:#f2f0ff;color:#4e40c8;}
#MainMenu,footer {visibility:hidden;}
@media(max-width:768px) {section.main > div {padding:1.1rem 1rem 6rem;}.workspace-topbar {margin-bottom:2.2rem;}.workspace-heading h1 {font-size:2.35rem;}}
</style>
"""


def create_chat() -> tuple[genai.Client, Chat]:
    """Create a Gemini chat with the existing agent tools."""
    client = genai.Client()
    config = types.GenerateContentConfig(
        tools=TOOLS,
        system_instruction=SYSTEM_INSTRUCTION,
    )
    chat = client.chats.create(model=MODEL_NAME, config=config)
    return client, chat


def initialize_session() -> None:
    """Initialize chat history and the Gemini session."""
    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "chat" not in st.session_state:
        try:
            client, chat = create_chat()
            st.session_state.client = client
            st.session_state.chat = chat
        except (ValueError, errors.APIError) as error:
            st.session_state.chat_error = str(error)


def render_sidebar() -> None:
    """Render the conversation rail and task shortcuts."""
    with st.sidebar:
        st.markdown(
            """
            <div class="brand">
                <div class="brand-mark">✦</div>
                <div>
                    <div class="brand-name">SystemAgent</div>
                    <div class="brand-sub">Your personal desktop assistant</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("＋ New task", type="primary", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pop("chat", None)
            st.session_state.pop("client", None)
            st.session_state.pop("chat_error", None)
            st.rerun()

        st.markdown('<div class="sidebar-label">Recent tasks</div>', unsafe_allow_html=True)
        recent_tasks = [
            ("Organize workspace", "List my workspace files"),
            ("Create a note", "Take a note: buy milk"),
            ("Search the web", "Search for Python tutorials"),
            ("Open GitHub", "Open GitHub"),
        ]
        for label, prompt in recent_tasks:
            if st.button(label, use_container_width=True):
                st.session_state.pending_prompt = prompt

        st.markdown(
            """
            <div class="workspace-card">
                <strong>Workspace protected</strong>
                <span>Your files stay inside the workspace. Sensitive actions are handled with safeguards.</span>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_header() -> None:
    """Render the calm Cowork-style workspace header."""
    st.markdown(
        """
        <div class="workspace-topbar">
            <span>SYSTEMAGENT  /  WORKSPACE</span>
            <span class="topbar-status">Agent online</span>
        </div>
        <div class="workspace-heading">
            <div class="workspace-kicker">YOUR AI DESKTOP COMPANION</div>
            <h1>Make your desktop<br>work smarter.</h1>
            <p>Tell SystemAgent what you need. It can work with your files, capture notes, search the web, and open supported apps — while keeping you in control.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_task_cards() -> None:
    """Render compact task starters in a two-column grid."""
    st.markdown(
        '<div class="task-section-label">Start with a task</div>',
        unsafe_allow_html=True,
    )
    tasks = [
        ("⌁", "Explore your files", "See what is in your workspace and find the right file.", "List my workspace files"),
        ("✎", "Capture a thought", "Save a quick note to your personal workspace.", "Take a note: Review my priorities today."),
        ("◎", "Research a topic", "Search the web and open a useful result.",  "Search for Python productivity tips."),
        ("▣", "Open something", "Launch a supported app or a workspace file.",  "Open Notepad"),
    ]

    for row in range(0, len(tasks), 2):
        columns = st.columns(2)
        for column, (icon, title, description, prompt) in zip(columns, tasks[row : row + 2]):
            with column:
                with st.container(border=True):
                    st.markdown(
                        f"""
                        <div class="task-icon">{icon}</div>
                        <div class="task-title">{title}</div>
                        <div class="task-description">{description}</div>
                        """,
                        unsafe_allow_html=True,
                    )
                    if st.button("Use this task", key=f"task-{row}-{title}", use_container_width=True):
                        st.session_state.pending_prompt = prompt


def send_prompt(prompt: str) -> None:
    """Send one prompt and append the response to chat history."""
    st.session_state.messages.append({"role": "user", "content": prompt})

    try:
        response = st.session_state.chat.send_message(prompt)
        answer = response.text or "No response received."
    except errors.APIError as error:
        answer = f"The Gemini API request failed: {error}"

    st.session_state.messages.append({"role": "assistant", "content": answer})


def main() -> None:
    """Run the Streamlit application."""
    st.set_page_config(
        page_title="SystemAgent",
        page_icon="✦",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(PAGE_CSS, unsafe_allow_html=True)

    initialize_session()
    render_sidebar()
    render_header()

    if "chat_error" in st.session_state:
        st.error(
            "Could not start the Gemini client. "
            f"Check your `.env` file. {st.session_state.chat_error}"
        )
        return

    for message in st.session_state.messages:
        avatar = "✦" if message["role"] == "assistant" else "🙂"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    if not st.session_state.messages:
        render_task_cards()

    prompt = st.chat_input("Message SystemAgent…  (e.g. organise my workspace)")
    pending_prompt = st.session_state.pop("pending_prompt", None)
    prompt = prompt or pending_prompt

    if prompt:
        send_prompt(prompt)
        st.rerun()


if __name__ == "__main__":
    main()
