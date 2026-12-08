import html
import os
import tempfile

import streamlit as st
from dotenv import load_dotenv

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarizer import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.ragEngine import build_rag_chain, ask_question

load_dotenv()

# ---------------------------------------------------------------- page setup
st.set_page_config(
    page_title="AI Video Assistant",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------- theme / CSS
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=JetBrains+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap');

    :root {
        --bg: #07070c;
        --panel: #0e0e16;
        --panel-2: #13131d;
        --line: rgba(255,255,255,.07);
        --purple: #a855f7;
        --violet: #8b5cf6;
        --cyan: #22d3ee;
        --green: #34d399;
        --amber: #fbbf24;
        --red: #f87171;
        --text: #f1f0f7;
        --muted: #8b89a3;
    }

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .stApp { background: var(--bg); }
    header[data-testid="stHeader"] { background: transparent; }
    #MainMenu, footer { visibility: hidden; }
    .block-container { padding-top: 2.5rem; max-width: 1200px; }

    /* ---------- sidebar ---------- */
    section[data-testid="stSidebar"] {
        background: var(--bg);
        border-right: 1px solid var(--line);
    }
    .brand { font-family: 'Syne', sans-serif; font-weight: 800; font-size: 1.9rem; line-height: 1;
             color: #fff; letter-spacing: -.01em; }
    .brand-sub { font-family: 'JetBrains Mono', monospace; font-size: .72rem; letter-spacing: .3em;
                 text-transform: uppercase; color: var(--muted); margin-top: .6rem; }

    .chip {
        display: inline-block; font-family: 'JetBrains Mono', monospace; font-size: .68rem; font-weight: 600;
        letter-spacing: .14em; text-transform: uppercase; padding: .3rem .7rem; border-radius: 6px;
        background: rgba(139,92,246,.16); color: #c4b5fd; border: 1px solid rgba(139,92,246,.35);
        margin: .4rem 0 .6rem;
    }
    .chip.green { background: rgba(52,211,153,.12); color: #6ee7b7; border-color: rgba(52,211,153,.3); }

    /* pipeline status list */
    .stage {
        display: flex; align-items: center; gap: .7rem; padding: .75rem 1rem; margin-bottom: .55rem;
        background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
        font-size: .9rem; font-weight: 500; color: var(--text);
    }
    .dot { width: 9px; height: 9px; border-radius: 50%; background: #3a3a4d; flex-shrink: 0; }
    .dot.done  { background: var(--green); box-shadow: 0 0 10px rgba(52,211,153,.7); }
    .dot.running { background: var(--amber); box-shadow: 0 0 10px rgba(251,191,36,.8); animation: pulse 1s infinite; }
    .dot.error { background: var(--red); box-shadow: 0 0 10px rgba(248,113,113,.7); }
    @keyframes pulse { 50% { opacity: .35; } }

    /* ---------- hero title ---------- */
    .app-title {
        font-family: 'Syne', sans-serif; font-weight: 800; letter-spacing: -.02em; line-height: 1.05;
        font-size: clamp(2.4rem, 5.5vw, 4.4rem); margin: 0;
        background: linear-gradient(90deg, #ffffff 0%, #e9d5ff 40%, #a855f7 100%);
        -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
    }
    .app-sub { font-family: 'JetBrains Mono', monospace; font-size: .8rem; letter-spacing: .28em;
               text-transform: uppercase; color: var(--muted); margin: 1rem 0 1.4rem; }
    .rule { border: none; border-top: 1px solid var(--line); margin: 0 0 1.6rem; }

    /* ---------- section cards (left gradient accent) ---------- */
    .sec, .stTabs [data-baseweb="tab-panel"] {
        position: relative; overflow: hidden;
        background: linear-gradient(180deg, var(--panel-2), var(--panel));
        border: 1px solid var(--line); border-radius: 14px;
        padding: 1.4rem 1.7rem;
    }
    .sec::before, .stTabs [data-baseweb="tab-panel"]::before {
        content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px;
        background: linear-gradient(180deg, var(--cyan), var(--purple));
    }
    .sec { margin-bottom: 1.2rem; }
    .sec-label { font-family: 'JetBrains Mono', monospace; font-size: .72rem; letter-spacing: .2em;
                 text-transform: uppercase; color: var(--muted); margin-bottom: .7rem; }
    .sec-title { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.55rem; color: #fff; margin: 0; }
    .src { font-family: 'JetBrains Mono', monospace; font-size: .74rem; color: var(--muted);
           margin-top: .5rem; word-break: break-all; }

    /* metrics row */
    .metrics { display: flex; gap: .8rem; margin-bottom: 1.2rem; flex-wrap: wrap; }
    .metric { flex: 1; min-width: 150px; padding: .9rem 1.1rem; background: var(--panel);
              border: 1px solid var(--line); border-radius: 12px; }
    .metric .k { font-family: 'JetBrains Mono', monospace; font-size: .66rem; letter-spacing: .18em;
                 text-transform: uppercase; color: var(--muted); }
    .metric .v { font-family: 'Syne', sans-serif; font-weight: 700; font-size: 1.5rem; color: #fff; margin-top: .2rem; }

    /* ---------- tabs ---------- */
    .stTabs [data-baseweb="tab-list"] { gap: .2rem; border-bottom: 1px solid var(--line); margin-bottom: 1rem; }
    .stTabs [data-baseweb="tab"] {
        background: transparent; height: 44px; padding: 0 1rem;
        font-family: 'JetBrains Mono', monospace; font-size: .76rem; letter-spacing: .1em;
        text-transform: uppercase; color: var(--muted);
    }
    .stTabs [data-baseweb="tab"]:hover { color: #fff; }
    .stTabs [aria-selected="true"] { color: #fff !important; }
    .stTabs [data-baseweb="tab-highlight"] { background: linear-gradient(90deg, var(--cyan), var(--purple)); height: 2px; }
    .stTabs [data-baseweb="tab-border"] { display: none; }

    /* ---------- inputs / buttons ---------- */
    .stTextInput input, .stTextArea textarea, div[data-baseweb="select"] > div {
        background: var(--panel) !important; border: 1px solid var(--line) !important;
        border-radius: 10px !important; color: var(--text) !important;
        font-family: 'JetBrains Mono', monospace !important; font-size: .85rem !important;
    }
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: var(--purple) !important; box-shadow: 0 0 0 1px var(--purple) !important;
    }
    section[data-testid="stSidebar"] label p { font-weight: 500; color: var(--text); font-size: .86rem; }
    div[data-testid="stFileUploader"] section { background: var(--panel); border: 1px dashed rgba(168,85,247,.5); border-radius: 12px; }
    div[data-testid="stExpander"] { background: var(--panel); border: 1px solid var(--line); border-radius: 10px; }

    .stButton > button, .stDownloadButton > button {
        background: var(--panel); border: 1px solid var(--line); color: var(--text);
        border-radius: 10px; font-family: 'JetBrains Mono', monospace; font-size: .8rem;
        letter-spacing: .12em; text-transform: uppercase; padding: .65rem 1rem; transition: all .2s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover { border-color: var(--purple); color: #fff; }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, var(--violet), var(--purple)); border: none; color: #fff;
        box-shadow: 0 8px 24px -10px rgba(168,85,247,.9);
    }
    .stButton > button[kind="primary"]:hover { filter: brightness(1.12); }
    .stButton > button:disabled { opacity: .45; }

    /* ---------- chat ---------- */
    div[data-testid="stChatMessage"] { background: var(--panel); border: 1px solid var(--line);
        border-radius: 12px; padding: 1rem 1.2rem; margin-bottom: .6rem; }
    div[data-testid="stChatInput"] { border-radius: 12px; border: 1px solid var(--line); }

    div[data-testid="stStatus"] { background: var(--panel); border: 1px solid var(--line); border-radius: 12px; }
    ::-webkit-scrollbar { width: 8px; }
    ::-webkit-scrollbar-thumb { background: #2a2a3d; border-radius: 8px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- pipeline definition
STAGES = [
    ("audio", "🔊", "Audio Processing"),
    ("transcribe", "📝", "Transcription"),
    ("title", "🏷️", "Title Generation"),
    ("summary", "📋", "Summarization"),
    ("extract", "🔍", "Extraction"),
    ("rag", "🧠", "RAG Engine"),
]


def render_pipeline(placeholder, states):
    rows = "".join(
        f'<div class="stage"><span class="dot {states[key]}"></span>{icon} {label}</div>'
        for key, icon, label in STAGES
    )
    placeholder.markdown(rows, unsafe_allow_html=True)


def run_stages(source, language, placeholder):
    """Runs the same pipeline as main.run_pipeline, but reports progress per stage."""
    states = {key: "idle" for key, _, _ in STAGES}
    render_pipeline(placeholder, states)

    def step(key, fn):
        states[key] = "running"
        render_pipeline(placeholder, states)
        try:
            out = fn()
        except Exception:
            states[key] = "error"
            render_pipeline(placeholder, states)
            raise
        states[key] = "done"
        render_pipeline(placeholder, states)
        return out

    chunks = step("audio", lambda: process_input(source))
    transcript = step("transcribe", lambda: transcribe_all(chunks, language))
    title = step("title", lambda: generate_title(transcript))
    summary = step("summary", lambda: summarize(transcript))

    def _extract():
        return (
            extract_action_items(transcript),
            extract_key_decisions(transcript),
            extract_questions(transcript),
        )

    actions, decisions, questions = step("extract", _extract)
    rag_chain = step("rag", lambda: build_rag_chain(transcript))

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "action_items": actions,
        "key_decisions": decisions,
        "open_questions": questions,
        "rag_chain": rag_chain,
    }


# ---------------------------------------------------------------- session state
defaults = {
    "result": None,
    "messages": [],
    "source_label": "",
    "stage_states": {key: "idle" for key, _, _ in STAGES},
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


def reset_session():
    for k, v in defaults.items():
        st.session_state[k] = v if not isinstance(v, (dict, list)) else type(v)(v)


# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown(
        '<div class="brand">🎬 AI<br>Video</div>'
        '<div class="brand-sub">Meeting Intelligence</div>',
        unsafe_allow_html=True,
    )
    st.divider()

    st.markdown('<span class="chip">Input</span>', unsafe_allow_html=True)
    source = st.text_input("YouTube URL or File Path", placeholder="https://www.youtube.com/watch?v=...")
    source = source.strip() if source else None

    uploaded = None
    with st.expander("or upload a file"):
        uploaded = st.file_uploader(
            "Audio / video file",
            type=["mp3", "wav", "m4a", "mp4", "mkv", "webm", "mov"],
            label_visibility="collapsed",
        )
    if uploaded is not None:
        suffix = os.path.splitext(uploaded.name)[1]
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        tmp.write(uploaded.getbuffer())
        tmp.close()
        source = tmp.name  # an uploaded file takes priority over the URL box

    language = st.selectbox("Language", ["english", "hinglish"])

    run_clicked = st.button("⚡ Analyse", type="primary", use_container_width=True, disabled=not source)
    if st.session_state.result:
        st.button("Start over", on_click=reset_session, use_container_width=True)

    st.divider()
    st.markdown('<span class="chip green">Pipeline Status</span>', unsafe_allow_html=True)
    pipeline_ph = st.empty()
    render_pipeline(pipeline_ph, st.session_state.stage_states)

# ---------------------------------------------------------------- run pipeline
if run_clicked and source:
    st.session_state.result = None
    st.session_state.messages = []
    try:
        with st.spinner("Crunching your video..."):
            st.session_state.result = run_stages(source, language, pipeline_ph)
        st.session_state.source_label = uploaded.name if uploaded is not None else source
        st.session_state.stage_states = {key: "done" for key, _, _ in STAGES}
    except Exception as e:
        st.session_state.stage_states = {
            key: ("done" if st.session_state.stage_states.get(key) == "done" else "idle") for key, _, _ in STAGES
        }
        st.error(f"{type(e).__name__}: {e}")

# ---------------------------------------------------------------- main area
st.markdown('<h1 class="app-title">AI Video Assistant</h1>', unsafe_allow_html=True)
st.markdown(
    '<div class="app-sub">Transcribe · Summarise · Chat with your meetings</div><hr class="rule">',
    unsafe_allow_html=True,
)

result = st.session_state.result

if not result:
    c1, c2, c3 = st.columns(3)
    cards = [
        ("01", "Add a source", "Paste a YouTube link or file path, or upload a file from the sidebar."),
        ("02", "Analyse", "Watch the pipeline run live: transcript, summary, decisions and more."),
        ("03", "Ask anything", "Chat with the full transcript using retrieval-augmented answers."),
    ]
    for col, (n, t, d) in zip((c1, c2, c3), cards):
        col.markdown(
            f'<div class="sec"><div class="sec-label">Step {n}</div>'
            f'<div class="sec-title" style="font-size:1.2rem">{t}</div>'
            f'<div class="src" style="font-family:Inter;font-size:.9rem;margin-top:.6rem">{d}</div></div>',
            unsafe_allow_html=True,
        )
else:
    st.markdown(
        f'<div class="sec"><div class="sec-label">📌 Session Title</div>'
        f'<div class="sec-title">{html.escape(result["title"])}</div>'
        f'<div class="src">{html.escape(st.session_state.source_label)}</div></div>',
        unsafe_allow_html=True,
    )

    words = len(result["transcript"].split())
    st.markdown(
        f'<div class="metrics">'
        f'<div class="metric"><div class="k">Words</div><div class="v">{words:,}</div></div>'
        f'<div class="metric"><div class="k">Read time</div><div class="v">{max(1, words // 200)} min</div></div>'
        f'<div class="metric"><div class="k">Language</div><div class="v">{language.title()}</div></div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    tab_sum, tab_act, tab_dec, tab_q, tab_tr, tab_chat = st.tabs(
        ["📋 Summary", "✅ Actions", "🔑 Decisions", "❓ Questions", "📝 Transcript", "💬 Chat"]
    )

    with tab_sum:
        st.markdown(result["summary"])
        st.download_button("Download summary", result["summary"], file_name="summary.md")

    with tab_act:
        st.markdown(result["action_items"])

    with tab_dec:
        st.markdown(result["key_decisions"])

    with tab_q:
        st.markdown(result["open_questions"])

    with tab_tr:
        st.text_area("Full transcript", result["transcript"], height=380, label_visibility="collapsed")
        st.download_button("Download transcript", result["transcript"], file_name="transcript.txt")

    with tab_chat:
        if not st.session_state.messages:
            st.info("Ask anything about the video, e.g. *What were the main topics discussed?*")

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if prompt := st.chat_input("Ask a question about the video..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        answer = ask_question(result["rag_chain"], prompt)
                    except Exception as e:
                        answer = f"⚠️ Error: {e}"
                st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
           
           
            # https://youtu.be/lY5l81clbgU?si=L37BzOlixvWejNnM