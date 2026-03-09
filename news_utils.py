from __future__ import annotations

import re
from typing import Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36"
)


class NewsExtractionError(Exception):
    pass


class UnsupportedInputError(Exception):
    pass


def is_url(value: str) -> bool:
    try:
        parsed = urlparse(value.strip())
        return parsed.scheme in {"http", "https"} and bool(parsed.netloc)
    except Exception:
        return False


def fetch_url(url: str, timeout: int = 20) -> str:
    response = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    response.raise_for_status()
    return response.text


def _clean_paragraphs(paragraphs: list[str]) -> str:
    cleaned = []
    for item in paragraphs:
        text = re.sub(r"\s+", " ", item).strip()
        if len(text) >= 40:
            cleaned.append(text)
    return "\n\n".join(cleaned)


def extract_article_from_url(url: str) -> dict:
    html = fetch_url(url)
    soup = BeautifulSoup(html, "html.parser")

    title = ""
    if soup.title and soup.title.get_text(strip=True):
        title = soup.title.get_text(" ", strip=True)

    og_title = soup.find("meta", attrs={"property": "og:title"})
    if og_title and og_title.get("content"):
        title = og_title["content"].strip()

    paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
    article_text = _clean_paragraphs(paragraphs)

    if len(article_text) < 180:
        raise NewsExtractionError("Could not extract enough readable article text from the URL.")

    return {
        "source_type": "url",
        "source": url,
        "title": title or "Untitled article",
        "text": article_text,
    }


def normalize_news_input(news_text: str = "", news_url: str = "") -> dict:
    text_value = (news_text or "").strip()
    url_value = (news_url or "").strip()

    if url_value:
        if not is_url(url_value):
            raise UnsupportedInputError("The provided link is not a valid URL.")
        return extract_article_from_url(url_value)

    if text_value:
        return {
            "source_type": "text",
            "source": "Pasted text",
            "title": "User provided text",
            "text": text_value,
        }

    raise UnsupportedInputError("Provide either a news URL or the news text.")
