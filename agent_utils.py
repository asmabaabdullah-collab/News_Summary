from __future__ import annotations

import json

from llm_utils import call_llm_json
from news_utils import normalize_news_input


def analyze_news(news_text: str = "", news_url: str = "", preferred_language: str = "Arabic") -> dict:
    article = normalize_news_input(news_text=news_text, news_url=news_url)

    system_prompt = """
You are a practical news assistant.
Analyze the provided news article or news text.
Use only the supplied content.
Do not add facts that are not in the article.
Return valid JSON only.
"""

    user_prompt = f"""
Preferred output language: {preferred_language}

Article metadata:
{json.dumps({"title": article.get("title"), "source": article.get("source"), "source_type": article.get("source_type")}, ensure_ascii=False, indent=2)}

Article text:
{article['text'][:12000]}

Return a JSON object with exactly these keys:
{{
  "title": "",
  "source": "",
  "language": "",
  "short_summary": "",
  "detailed_summary": "",
  "key_points": ["", "", ""],
  "category": "",
  "tone": "",
  "important_entities": ["", ""],
  "recommended_headline": ""
}}
"""

    result = call_llm_json(system_prompt, user_prompt)
    result["article_text"] = article["text"]
    result["article_source_type"] = article["source_type"]
    return result
