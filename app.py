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
    --canvas: #F7F5EF;
    --sidebar: #EEEAE2;
    --surface: #FFFFFF;
    --surface-soft: #F1EEE7;
    --text: #292824;
    --muted: #74716A;
    --border: #DDD8CE;
    --accent: #C75D3A;
    --accent-soft: #F2DFD6;
    --green: #3F7659;
}

html, body, [class*="css"] {
    font-family: Inter, ui-sans-serif, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

[data-testid="stAppViewContainer"] {
    background: var(--canvas);
}

[data-testid="stHeader"] {
    background: transparent;
}

section.main > div {
    max-width: 980px;
    padding-top: 2.1rem;
    padding-bottom: 7.5rem;
}

[data-testid="stSidebar"] > div:first-child {
    background: var(--sidebar);
    border-right: 1px solid rgba(41, 40, 36, .08);
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
    color: var(--text);
}

.brand {
    display: flex;
    align-items: center;
    gap: .68rem;
    padding: .2rem .1rem 1.35rem;
}
.brand-mark {
    display: grid;
    place-items: center;
    width: 34px;
    height: 34px;
    border-radius: 10px;
    background: var(--accent);
    color: #FFFFFF;
    font-size: .92rem;
    box-shadow: 0 7px 18px rgba(199, 93, 58, .22);
}
.brand-name {
    font-size: .94rem;
    font-weight: 720;
    letter-spacing: -.015em;
}
.brand-sub {
    color: var(--muted);
    font-size: .68rem;
    margin-top: .12rem;
}

.sidebar-label {
    margin: 1.15rem .1rem .55rem;
    color: #8A867D;
    font-size: .66rem;
    font-weight: 720;
    letter-spacing: .105em;
    text-transform: uppercase;
}

.workspace-card {
    margin-top: 1.45rem;
    padding: .85rem;
    border: 1px solid rgba(41, 40, 36, .09);
    border-radius: 14px;
    background: rgba(255, 255, 255, .48);
}
.workspace-card strong {
    display: block;
    color: var(--text);
    font-size: .78rem;
}
.workspace-card span {
    display: block;
    margin-top: .24rem;
    color: var(--muted);
    font-size: .68rem;
    line-height: 1.45;
}

.workspace-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 3.2rem;
    padding-bottom: .85rem;
    border-bottom: 1px solid rgba(41, 40, 36, .08);
    color: var(--muted);
    font-size: .76rem;
}
.topbar-status {
    display: flex;
    align-items: center;
    gap: .42rem;
    color: var(--green);
}
.topbar-status::before {
    content: "";
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: var(--green);
}

.workspace-heading {
    max-width: 760px;
    margin: 0 auto 2.35rem;
    text-align: center;
}
.workspace-kicker {
    margin-bottom: .65rem;
    color: var(--accent);
    font-size: .7rem;
    font-weight: 760;
    letter-spacing: .115em;
    text-transform: uppercase;
}
.workspace-heading h1 {
    margin: 0;
    color: var(--text);
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(2.35rem, 5vw, 3.8rem);
    font-weight: 500;
    letter-spacing: -.045em;
    line-height: 1.04;
}
.workspace-heading p {
    max-width: 590px;
    margin: .85rem auto 0;
    color: var(--muted);
    font-size: .94rem;
    line-height: 1.65;
}

.task-section-label {
    margin: 0 0 .7rem;
    color: #77736B;
    font-size: .68rem;
    font-weight: 720;
    letter-spacing: .095em;
    text-transform: uppercase;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid var(--border);
    border-radius: 17px;
    background: rgba(255, 255, 255, .72);
    box-shadow: 0 8px 24px rgba(55, 49, 40, .045);
}

.task-icon {
    display: grid;
    place-items: center;
    width: 34px;
    height: 34px;
    margin: .1rem 0 .72rem;
    border-radius: 10px;
    background: var(--accent-soft);
    color: var(--accent);
    font-size: .95rem;
}
.task-title {
    color: var(--text);
    font-size: .9rem;
    font-weight: 720;
}
.task-description {
    min-height: 38px;
    margin-top: .32rem;
    color: var(--muted);
    font-size: .76rem;
    line-height: 1.48;
}

[data-testid="stChatMessage"] {
    gap: .72rem;
    padding: .5rem 0;
}
[data-testid="stChatMessage"] > div:nth-child(2) {
    max-width: 780px;
    padding: .95rem 1.05rem;
    border: 1px solid var(--border);
    border-radius: 16px;
    background: var(--surface);
    box-shadow: 0 7px 22px rgba(55, 49, 40, .045);
}

[data-testid="stChatInput"] {
    border: 1px solid #D5D0C6;
    border-radius: 18px;
    background: var(--surface);
    box-shadow: 0 12px 35px rgba(55, 49, 40, .11);
}
[data-testid="stChatInput"] textarea {
    color: var(--text);
}

[data-testid="stSidebar"] div.stButton > button {
    justify-content: flex-start;
    min-height: 38px;
    border: 0;
    border-radius: 10px;
    background: transparent;
    color: #57534D;
    font-size: .78rem;
}
[data-testid="stSidebar"] div.stButton > button:hover {
    background: rgba(255, 255, 255, .68);
    color: var(--text);
}
[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
    justify-content: center;
    margin-bottom: .25rem;
    background: var(--text);
    color: #FFFFFF;
}

section.main div.stButton > button {
    width: 100%;
    min-height: 36px;
    border: 1px solid var(--border);
    border-radius: 10px;
    background: var(--surface-soft);
    color: #57534D;
    font-size: .76rem;
}
section.main div.stButton > button:hover {
    border-color: #C9C2B6;
    background: #FFFFFF;
    color: var(--text);
}

#MainMenu, footer {
    visibility: hidden;
}

@media (max-width: 768px) {
    section.main > div {
        padding-top: 1.35rem;
    }
    .workspace-topbar {
        margin-bottom: 2.25rem;
    }
    .workspace-heading h1 {
        font-size: 2.55rem;
    }
}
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
        ("✎", "Capture a thought", "Save a quick note to your personal workspace.", "Take a note: "),
        ("◎", "Research a topic", "Search the web and open a useful result.", "Search for "),
        ("▣", "Open something", "Launch a supported app or a workspace file.", "Open "),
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
