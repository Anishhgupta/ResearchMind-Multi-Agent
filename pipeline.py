
import re
import time

from groq import APIStatusError, RateLimitError

from agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)


MAX_RETRIES = 4
STAGE_DELAY = 12
MAX_RETRY_DELAY = 120

SEARCH_CONTEXT_LIMIT = 5000
WRITER_SEARCH_LIMIT = 6000
WRITER_READER_LIMIT = 9000
CRITIC_CONTEXT_LIMIT = 11000


def extract_content(result):
    if isinstance(result, dict):
        messages = result.get("messages")

        if messages is not None:
            if not messages:
                raise ValueError("Agent returned no messages.")

            return extract_content(messages[-1])

        if result.get("type") == "text":
            return str(result.get("text", ""))

        return str(result)

    if hasattr(result, "content"):
        return extract_content(result.content)

    if isinstance(result, list):
        parts = [extract_content(item) for item in result]
        return "\n".join(part for part in parts if part)

    if result is None:
        return ""

    return str(result)


def limit_text(text, max_chars):
    if len(text) <= max_chars:
        return text

    shortened = text[:max_chars]

    last_break = shortened.rfind("\n")

    if last_break > max_chars * 0.7:
        shortened = shortened[:last_break]

    return (
        shortened.rstrip()
        + "\n\n[Remaining material omitted due to context limits.]"
    )


def get_retry_delay(error):
    response = getattr(error, "response", None)
    headers = response.headers if response is not None else {}

    retry_after = headers.get("retry-after")

    if retry_after:
        try:
            return max(1.0, float(retry_after) + 2.0)
        except (TypeError, ValueError):
            pass

    message = str(error)

    match = re.search(
        r"Please try again in\s+"
        r"(?:(\d+)h)?"
        r"(?:(\d+)m)?"
        r"(\d+(?:\.\d+)?)s",
        message,
        re.IGNORECASE,
    )

    if match:
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = float(match.group(3))

        return hours * 3600 + minutes * 60 + seconds + 2

    reset = headers.get("x-ratelimit-reset-tokens", "")

    match = re.fullmatch(
        r"(?:(\d+)h)?"
        r"(?:(\d+)m)?"
        r"(\d+(?:\.\d+)?)s",
        reset.strip(),
        re.IGNORECASE,
    )

    if match:
        hours = int(match.group(1) or 0)
        minutes = int(match.group(2) or 0)
        seconds = float(match.group(3))

        return hours * 3600 + minutes * 60 + seconds + 2

    return 60.0


def invoke_with_retry(runnable, payload, stage):
    for attempt in range(MAX_RETRIES + 1):
        try:
            return runnable.invoke(payload)

        except RateLimitError as error:
            if attempt >= MAX_RETRIES:
                raise RuntimeError(
                    f"{stage}: Groq rate limit persisted "
                    f"after {MAX_RETRIES} retries."
                ) from error

            delay = get_retry_delay(error)

            if delay > MAX_RETRY_DELAY:
                raise RuntimeError(
                    f"{stage}: Groq requires approximately "
                    f"{delay:.1f} seconds before retrying. "
                    "Please run the pipeline again after "
                    "the rate-limit window recovers."
                ) from error

            print(
                f"\n{stage}: Rate limit reached. "
                f"Retrying in {delay:.1f} seconds..."
            )

            time.sleep(delay)

        except APIStatusError as error:
            if error.status_code == 413:
                raise RuntimeError(
                    f"{stage}: Groq rejected an oversized "
                    "token request. Reduce the model's "
                    "output budget or input context. "
                    f"Original error: {error}"
                ) from error

            raise


def pause_between_stages():
    if STAGE_DELAY > 0:
        print(
            f"\nPausing {STAGE_DELAY} seconds "
            "before the next agent..."
        )
        time.sleep(STAGE_DELAY)


def run_research(topic: str, on_step=None) -> dict:
    topic = topic.strip()

    if not topic:
        raise ValueError("Research topic cannot be empty.")

    state = {}

    def notify(step, status):
        if on_step is not None:
            on_step(step, status)

    print("\n" + "=" * 50)
    print("Step 1 - Search Agent")
    print("=" * 50)

    notify("search", "running")

    search_agent = build_search_agent()

    search_result = invoke_with_retry(
        search_agent,
        {
            "messages": [
                (
                    "user",
                    f"Research topic: {topic}\n\n"
                    "Find recent, reliable, and detailed information. "
                    "Include source titles, URLs, important facts, "
                    "dates, and supporting evidence. "
                    "Distinguish confirmed facts from estimates. "
                    "Avoid repetition and invented statistics."
                )
            ]
        },
        "Search Agent",
    )

    state["search_result"] = extract_content(search_result)

    notify("search", "done")

    print("\nSearch Result:\n", state["search_result"])

    pause_between_stages()

    print("\n" + "=" * 50)
    print("Step 2 - Reader Agent")
    print("=" * 50)

    notify("reader", "running")

    reader_agent = build_reader_agent()

    reader_input = limit_text(
        state["search_result"],
        SEARCH_CONTEXT_LIMIT,
    )

    reader_result = invoke_with_retry(
        reader_agent,
        {
            "messages": [
                (
                    "user",
                    f"Research topic: {topic}\n\n"
                    "Use the available scraping tool to examine "
                    "the most relevant source URLs. "
                    "Extract detailed factual evidence, statistics, "
                    "dates, explanations, and source URLs. "
                    "Preserve important details and avoid repetition. "
                    "Do not invent missing information.\n\n"
                    f"SEARCH RESULTS:\n{reader_input}"
                )
            ]
        },
        "Reader Agent",
    )

    state["reader_result"] = extract_content(reader_result)

    notify("reader", "done")

    print("\nReader Result:\n", state["reader_result"])

    pause_between_stages()

    print("\n" + "=" * 50)
    print("Step 3 - Writer Agent")
    print("=" * 50)

    notify("writer", "running")

    search_context = limit_text(
        state["search_result"],
        WRITER_SEARCH_LIMIT,
    )

    reader_context = limit_text(
        state["reader_result"],
        WRITER_READER_LIMIT,
    )

    research_combined = (
        f"SEARCH RESULTS:\n{search_context}\n\n"
        f"READER RESULTS:\n{reader_context}\n\n"
    )

    report = invoke_with_retry(
        writer_chain,
        {
            "topic": topic,
            "research": research_combined,
        },
        "Writer Agent",
    )

    state["report"] = extract_content(report)

    notify("writer", "done")

    print("\nFinal Report:\n", state["report"])

    pause_between_stages()

    print("\n" + "=" * 50)
    print("Step 4 - Critic Agent")
    print("=" * 50)

    notify("critic", "running")

    critic_input = limit_text(
        state["report"],
        CRITIC_CONTEXT_LIMIT,
    )

    feedback = invoke_with_retry(
        critic_chain,
        {
            "report": critic_input,
        },
        "Critic Agent",
    )

    state["feedback"] = extract_content(feedback)

    notify("critic", "done")

    print("\nCritic Feedback:\n", state["feedback"])

    return state


if __name__ == "__main__":
    topic = input("\nEnter a research topic: ").strip()

    if topic:
        run_research(topic)
    else:
        print("Please enter a valid research topic.")
