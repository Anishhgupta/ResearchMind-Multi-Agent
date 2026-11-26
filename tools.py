from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os 
from dotenv import load_dotenv
load_dotenv()

tavily = TavilyClient(os.getenv("TAVILY_API_KEY"))


@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic. Return titles, URLs, and snippets."""

    result = tavily.search(query=query, max_results=5)
    out = []

    for r in result.get("results", []):
        title = r.get("title", "No title")
        url = r.get("url", "")
        content = r.get("content") or ""

        out.append(
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Snippet: {content[:300]}\n"
        )

    if not out:
        return "No search results found."

    return "\n".join(out)


@tool
def scrape_url(url: str) -> str:
    """Scrape a webpage and return clean text content from a given URL for deeper reading."""
    try:
        response = requests.get(url , timeout=8 , headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(response.text, 'html.parser')
        for tag in soup(['script', 'style' , 'nav' , 'footer']):
            tag.decompose()
        return soup.get_text(separator="" , strip=True)[:3000]
    except Exception as e:
        return f"could not scrape the url {url} due to error {str(e)}"



    