
import re

import streamlit as st

from pipeline import run_research


st.set_page_config(
    page_title="ResearchMind | AI Research Agent",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@400;500;600&display=swap');

    .stApp {
        background:
            radial-gradient(
                ellipse at 20% 0%,
                rgba(255, 140, 50, 0.10),
                transparent 45%
            ),
            #0a0a0f;
        color: #e8e4dc;
        font-family: 'DM Sans', sans-serif;
    }

    .block-container {
        max-width: 1150px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    .hero {
        text-align: center;
        padding: 2.5rem 0 2rem;
    }

    .hero-tag {
        color: #ff8c32;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.25em;
        text-transform: uppercase;
    }

    .hero-title {
        font-family: 'Syne', sans-serif;
        font-size: clamp(3rem, 6vw, 5rem);
        font-weight: 800;
        letter-spacing: -0.04em;
        line-height: 1.1;
        margin: 0.8rem 0;
        color: #f0ebe0;
    }

    .hero-title span {
        color: #ff8c32;
    }

    .hero-subtitle {
        color: #a09890;
        max-width: 560px;
        margin: auto;
        font-size: 1rem;
        line-height: 1.7;
    }

    .section-title {
        font-family: 'Syne', sans-serif;
        font-size: 1.35rem;
        font-weight: 700;
        color: #f0ebe0;
        margin-bottom: 1rem;
    }

    .pipeline-step {
        display: flex;
        align-items: center;
        gap: 1rem;
        padding: 1.1rem 1.3rem;
        margin-bottom: 0.75rem;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        background: rgba(255,255,255,0.025);
    }

    .pipeline-step.running {
        border-color: rgba(255,140,50,0.55);
        background: rgba(255,140,50,0.06);
    }

    .pipeline-step.done {
        border-color: rgba(80,200,120,0.35);
    }

    .step-number {
        color: #ff8c32;
        font-size: 0.8rem;
        font-weight: 700;
    }

    .step-name {
        flex: 1;
        color: #f0ebe0;
        font-size: 0.9rem;
        font-weight: 600;
    }

    .step-state {
        color: #777078;
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.08em;
    }

    .pipeline-step.running .step-state {
        color: #ff8c32;
    }

    .pipeline-step.done .step-state {
        color: #50c878;
    }

    .stTextInput input {
        border: 1px solid rgba(255,140,50,0.25);
        border-radius: 10px;
        background: rgba(255,255,255,0.04);
    }

    .stTextInput input:focus {
        border-color: #ff8c32;
        box-shadow: 0 0 0 2px rgba(255,140,50,0.12);
    }

    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #ff8c32, #ff5a1a);
        color: #0a0a0f;
        border: none;
        border-radius: 10px;
        font-weight: 700;
    }

    div.stButton > button[kind="primary"]:hover {
        color: #0a0a0f;
        border: none;
        background: #ffa04e;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-color: rgba(255,140,50,0.14);
    }

    .footer {
        text-align: center;
        color: #68616a;
        font-size: 0.75rem;
        padding-top: 3rem;
    }

    @media (max-width: 768px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .hero {
            padding-top: 1rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


STEPS = [
    ("search", "Search Agent"),
    ("reader", "Reader Agent"),
    ("writer", "Writer Chain"),
    ("critic", "Critic Chain"),
]


if "results" not in st.session_state:
    st.session_state.results = None

if "topic" not in st.session_state:
    st.session_state.topic = ""

if "step_status" not in st.session_state:
    st.session_state.step_status = {
        name: "waiting" for name, _ in STEPS
    }


def render_pipeline(statuses):
    html = ""

    for index, (name, label) in enumerate(STEPS, start=1):
        status = statuses.get(name, "waiting")

        status_label = {
            "waiting": "WAITING",
            "running": "RUNNING",
            "done": "COMPLETE",
        }.get(status, "WAITING")

        html += f"""
        <div class="pipeline-step {status}">
            <span class="step-number">{index:02d}</span>
            <span class="step-name">{label}</span>
            <span class="step-state">{status_label}</span>
        </div>
        """

    return html


def make_filename(topic):
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", topic.lower())
    slug = slug.strip("_")[:60]

    return f"research_{slug or 'report'}.md"


st.markdown(
    """
    <div class="hero">
        <div class="hero-tag">Multi-Agent Research System</div>
        <div class="hero-title">Research<span>Mind</span></div>
        <p class="hero-subtitle">
            Four specialized AI agents collaborate to search,
            read, write, and evaluate research on any topic.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.divider()


left_col, right_col = st.columns([1.15, 1], gap="large")

with left_col:
    st.markdown(
        '<div class="section-title">Start your research</div>',
        unsafe_allow_html=True,
    )

    with st.form("research_form"):
        topic_input = st.text_input(
            "Research topic",
            value=st.session_state.topic,
            placeholder="e.g. Impact of GTA 6 on the gaming industry",
        )

        run_button = st.form_submit_button(
            "⚡ Run Research Pipeline",
            type="primary",
            use_container_width=True,
        )

    st.caption(
        "Try: AI agents in 2026 · Fusion energy · "
        "Quantum computing · Gaming industry trends"
    )

    st.info(
        "ResearchMind gathers information, analyzes sources, "
        "writes a report, and provides critic feedback."
    )

with right_col:
    st.markdown(
        '<div class="section-title">Research pipeline</div>',
        unsafe_allow_html=True,
    )

    pipeline_placeholder = st.empty()

    pipeline_placeholder.markdown(
        render_pipeline(st.session_state.step_status),
        unsafe_allow_html=True,
    )


if run_button:
    if not topic_input.strip():
        st.warning("Please enter a research topic.")

    else:
        topic = topic_input.strip()

        st.session_state.topic = topic
        st.session_state.results = None
        st.session_state.step_status = {
            name: "waiting" for name, _ in STEPS
        }

        pipeline_placeholder.markdown(
            render_pipeline(st.session_state.step_status),
            unsafe_allow_html=True,
        )

        progress = st.progress(0, text="Preparing research...")
        status_box = st.status(
            "Starting research pipeline...",
            expanded=True,
        )

        completed_steps = 0

        def update_progress(step, status):
            global completed_steps

            st.session_state.step_status[step] = status

            pipeline_placeholder.markdown(
                render_pipeline(st.session_state.step_status),
                unsafe_allow_html=True,
            )

            label = dict(STEPS)[step]

            if status == "running":
                status_box.update(
                    label=f"{label} is working...",
                    state="running",
                )

                status_box.write(f"Running {label}")

            elif status == "done":
                completed_steps += 1

                progress.progress(
                    completed_steps / len(STEPS),
                    text=f"{completed_steps} of {len(STEPS)} stages completed",
                )

                status_box.write(f"Completed {label}")

        try:
            result = run_research(
                topic,
                on_step=update_progress,
            )

            st.session_state.results = result

            status_box.update(
                label="Research completed successfully",
                state="complete",
                expanded=False,
            )

            st.success("Your research report is ready!")

        except Exception as e:
            status_box.update(
                label="Research pipeline failed",
                state="error",
                expanded=True,
            )

            st.error(f"{type(e).__name__}: {e}")


if st.session_state.results:
    result = st.session_state.results

    st.divider()

    st.markdown(
        '<div class="section-title">Research Results</div>',
        unsafe_allow_html=True,
    )

    st.caption(f"Research topic: {st.session_state.topic}")

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Final Report",
            "Critic Feedback",
            "Search Results",
            "Reader Results",
        ]
    )

    with tab1:
        with st.container(border=True):
            st.subheader("Research Report")
            st.markdown(result["report"])

        st.download_button(
            label="⬇ Download Research Report",
            data=result["report"],
            file_name=make_filename(st.session_state.topic),
            mime="text/markdown",
            use_container_width=True,
        )

    with tab2:
        with st.container(border=True):
            st.subheader("Critic Evaluation")
            st.markdown(result["feedback"])

    with tab3:
        with st.container(border=True):
            st.subheader("Search Agent Output")
            st.markdown(result["search_result"])

    with tab4:
        with st.container(border=True):
            st.subheader("Reader Agent Output")
            st.markdown(result["reader_result"])


st.markdown(
    """
    <div class="footer">
        RESEARCHMIND · LANGCHAIN · GROQ · TAVILY · STREAMLIT
    </div>
    """,
    unsafe_allow_html=True,
)
