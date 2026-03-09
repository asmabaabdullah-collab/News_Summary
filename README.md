# News Summary Agent

A simple Streamlit AI agent that reads a news URL or pasted news text, then generates:
- a short summary
- a detailed summary
- key points
- a suggested headline

## Files
- `app.py` - Streamlit UI
- `agent_utils.py` - agent logic
- `llm_utils.py` - OpenAI calls and JSON parsing
- `news_utils.py` - URL validation and article extraction
- `rss_utils.py` - RSS feed helper
- `requirements.txt` - dependencies

## Setup
```bash
pip install -r requirements.txt
```

Set your API key:
```bash
export OPENAI_API_KEY="YOUR_KEY"
```

Run the app:
```bash
streamlit run app.py
```

## Streamlit secrets (optional)
You can also add these values in `.streamlit/secrets.toml`:
```toml
OPENAI_API_KEY = "YOUR_KEY"
OPENAI_MODEL = "gpt-4.1-mini"
```
