# ResearchMind — Multi-Agent AI Research Assistant

A Streamlit research application that coordinates four LangChain stages to **search, read, write, and critically evaluate** research on a topic. Built with **LangChain, LangGraph, Groq (GPT-OSS 20B), Tavily, and Streamlit**.

## 🚀 Live Demo

Experience **ResearchMind**, an AI-powered multi-agent research system built using LangChain, Groq, Tavily, and Streamlit.

**[🔗 Launch ResearchMind — Live App](https://researchmind-multi-agent-anish.streamlit.app/)**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://researchmind-multi-agent-anish.streamlit.app/)

<!-- After deployment, optionally replace the line above with:
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://YOUR-APP.streamlit.app/)
-->

## Screenshots

Screenshots from an actual local Streamlit run, shown in the order a visitor explores the app.

### 1. Research dashboard — four-agent pipeline

![ResearchMind dashboard with completed Search, Reader, Writer, and Critic stages](docs/screenshots/dashboard.png)

### 2. Research report — introduction and key findings

![ResearchMind research report showing the introduction and key findings table](docs/screenshots/report-01-overview.png)

### 3. Research report — analysis and supporting evidence

![ResearchMind report showing supporting examples and impact analysis](docs/screenshots/report-02-analysis.png)

### 4. Research report — limitations, conclusion, and sources

![ResearchMind report showing limitations, conclusion, and cited sources](docs/screenshots/report-03-conclusion.png)

> These screenshots demonstrate the interface and sample AI-generated research. The example report's claims, dates, and sources have **not** been independently verified; check original sources before relying on them.

## Architecture

![ResearchMind system architecture](docs/architecture.svg)

Editable Mermaid definition: [`docs/architecture.mmd`](docs/architecture.mmd)

### Research workflow

1. **Search Agent** — Uses Tavily search to identify sources and gather initial evidence.
2. **Reader Agent** — Scrapes relevant webpages and extracts more detailed findings.
3. **Writer Chain** — Produces a structured research report with findings, limitations, conclusions, and source URLs.
4. **Critic Chain** — Reviews the report and provides a score, strengths, and actionable feedback.
5. **Streamlit** — Shows each pipeline stage, renders results in tabs, and lets users download the report as Markdown.

The critic **reviews** the report; it does not automatically revise the report in the current implementation.

## Tech stack

- Python 3.12 recommended for a close match to the local environment
- Streamlit — user interface
- LangChain and LangGraph — agents and orchestration
- Groq, `openai/gpt-oss-20b` — language model
- Tavily — web search
- Requests / Beautiful Soup — webpage retrieval if used in `scrape_url`
- python-dotenv — local environment configuration

## Project structure

```text
ResearchMind/
├── app.py                    # Streamlit user interface (your existing code)
├── pipeline.py               # Four-stage research workflow (your existing code)
├── agents.py                 # Agent and chain definitions (your existing code)
├── tools.py                  # web_search and scrape_url (your existing code)
├── requirements.txt
├── .env.example
├── .gitignore
├── SECURITY.md
├── README.md
└── docs/
    ├── architecture.svg
    ├── architecture.mmd
    └── screenshots/
        ├── dashboard.png
        ├── report-01-overview.png
        ├── report-02-analysis.png
        └── report-03-conclusion.png
```

## Local setup

```powershell
git clone https://github.com/Anishhgupta/ResearchMind-Multi-Agent.git
cd ResearchMind-Multi-Agent
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with your own keys:

```dotenv
GROQ_API_KEY=your_actual_groq_api_key
TAVILY_API_KEY=your_actual_tavily_api_key
```

Launch the UI:

```powershell
streamlit run app.py
```

For command-line research:

```powershell
python pipeline.py
```

The `app.py`, `agents.py`, `pipeline.py`, and `tools.py` files come from your existing working project. This documentation package does not replace them.

## Streamlit Community Cloud deployment

1. Push the complete project to a GitHub repository, with `app.py` and `requirements.txt` at repository root.
2. At <https://share.streamlit.io/>, create a new app from the GitHub repository.
3. Choose branch `main`, app entrypoint `app.py`, and Python 3.12 in Advanced settings if supported.
4. In **Advanced settings → Secrets**, add the following root-level TOML secrets (replace placeholders):

```toml
GROQ_API_KEY = "your_real_groq_key"
TAVILY_API_KEY = "your_real_tavily_key"
```

5. Deploy, test a research topic, and copy the actual `.streamlit.app` URL.
6. Replace the **Live demo** placeholder at the top of this README with that URL; commit and push the update.

**Never push `.env` or a real `secrets.toml` file.** Root-level Streamlit secrets are available to Python code through environment variables, so your existing `os.getenv()` and `load_dotenv()` configuration works with Community Cloud secrets.

See [DEPLOYMENT.md](DEPLOYMENT.md) for more detailed instructions and troubleshooting.

## Rate limits and responsible use

A single research task may involve several Groq calls. Groq's free/on-demand limits are organization-wide and can include separate tokens-per-minute and tokens-per-day limits. The pipeline retries some temporary 429 responses and pauses between stages; this does not guarantee all executions succeed under load. Public users consume your API quota.

Research content is AI-generated; check original sources before relying on any claim. Never submit private documents or sensitive information to a public deployment. See [SECURITY.md](SECURITY.md).

## Future improvements

- Per-user rate limits and request budget
- Source-grounded evidence extraction and citation validation
- Caching of repeated research topics
- Optional Writer revision using Critic feedback
- Export to PDF and support for multiple research sessions

## Maintainer

[Anishhgupta](https://github.com/Anishhgupta)
