import json
import os
import re
from openai import OpenAI

DEFAULT_CHAT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")


def get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is missing. Add it to your environment or Streamlit secrets.")
    return OpenAI(api_key=api_key)


def extract_json_from_text(text: str):
    text = (text or "").strip()

    try:
        return json.loads(text)
    except Exception:
        pass

    fenced = re.search(r"```json\s*(\{.*?\}|\[.*?\])\s*```", text, re.S)
    if fenced:
        return json.loads(fenced.group(1))

    raw = re.search(r"(\{.*\}|\[.*\])", text, re.S)
    if raw:
        return json.loads(raw.group(1))

    raise ValueError("Could not parse JSON from model response.")


def call_llm_text(system_prompt: str, user_prompt: str, model: str | None = None, temperature: float = 0.2) -> str:
    client = get_client()
    model = model or DEFAULT_CHAT_MODEL

    response = client.responses.create(
        model=model,
        temperature=temperature,
        input=[
            {"role": "system", "content": [{"type": "input_text", "text": system_prompt}]},
            {"role": "user", "content": [{"type": "input_text", "text": user_prompt}]},
        ],
    )
    return (response.output_text or "").strip()


def call_llm_json(system_prompt: str, user_prompt: str, model: str | None = None, temperature: float = 0.1):
    text = call_llm_text(system_prompt, user_prompt, model=model, temperature=temperature)
    return extract_json_from_text(text)
