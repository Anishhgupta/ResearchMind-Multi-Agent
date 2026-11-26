
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from tools import web_search, scrape_url

load_dotenv()
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY not found in .env")

search_llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    max_tokens=1200,
    reasoning_effort="low",
    max_retries=0
)

reader_llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    max_tokens=1500,
    reasoning_effort="low",
    max_retries=0
)

writer_llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    max_tokens=2500,
    reasoning_effort="low",
    max_retries=0
)

critic_llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    max_tokens=650,
    reasoning_effort="low",
    max_retries=0
)


def build_search_agent():
    return create_agent(
        model=search_llm,
        tools=[web_search],
        system_prompt=(
            "You are a professional research search agent. "
            "Use web_search to find accurate, relevant, and recent information. "
            "The tool requires a query argument containing a search phrase. "
            "Search for reliable sources and prioritize primary evidence. "
            "Return four to five useful sources with titles, URLs, "
            "publication dates when available, and important findings. "
            "Clearly separate verified information from predictions. "
            "Keep your findings concise, approximately 300 to 450 words. "
            "Avoid repetition, unsupported statistics, and invented citations."
        )
    )


def build_reader_agent():
    return create_agent(
        model=reader_llm,
        tools=[scrape_url],
        system_prompt=(
            "You are an expert research reader agent. "
            "Use scrape_url to examine relevant webpages. "
            "Prioritize the strongest two or three sources. "
            "Extract detailed factual evidence, significant statistics, "
            "important dates, explanations, and source URLs. "
            "Preserve information that will help produce a substantial report. "
            "Distinguish verified facts from forecasts and opinions. "
            "Do not introduce facts missing from the sources. "
            "Avoid duplicating findings across articles. "
            "Organize your findings into clear sections. "
            "Aim for approximately 450 to 650 words."
        )
    )


writer_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert research writer. "
        "Write comprehensive, accurate, well-structured research reports. "
        "Use only the supplied research evidence. "
        "Never fabricate citations, statistics, quotations, or URLs. "
        "Distinguish confirmed facts from predictions and estimates. "
        "Provide meaningful explanations rather than unnecessary repetition."
    ),
    (
        "human",
        """Write a detailed and professional research report.

Topic:
{topic}

Research Evidence:
{research}

Structure the report with these sections:

# Introduction
Explain the topic, its background, and its significance.

# Key Findings
Present at least four important findings when supported by the evidence.
Explain each finding in detail, including supporting examples,
statistics, and relevant context where available.

# Impact and Analysis
Analyze economic, technological, social, or industry implications
where relevant to the topic.

# Limitations and Uncertainties
Identify predictions, missing information, and unverified claims.

# Conclusion
Summarize the major insights and their implications.

# Sources
List only the source URLs actually present in the research.

Aim for approximately 600 to 850 words when the evidence supports it.
Prioritize accuracy and useful detail over reaching a word count."""
    )
])

writer_chain = (
    writer_prompt
    | writer_llm
    | StrOutputParser()
)


critic_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a constructive research critic. "
        "Evaluate factual accuracy, source quality, structure, "
        "clarity, completeness, and unsupported claims. "
        "Do not assume a claim is verified merely because it has a citation. "
        "Be concise, specific, and fair."
    ),
    (
        "human",
        """Review the following research report.

Report:
{report}

Respond in this format:

Score: X/10

Strengths:
- Identify two important strengths.

Areas to Improve:
- Identify two specific improvements.

Source Reliability:
- Explain whether claims are adequately supported.

One-line Verdict:
- Provide an overall assessment.

Keep the evaluation concise and actionable."""
    )
])

critic_chain = (
    critic_prompt
    | critic_llm
    | StrOutputParser()
)
