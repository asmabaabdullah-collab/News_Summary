import os
import pandas as pd
import streamlit as st

from agent_utils import analyze_news
from rss_utils import DEFAULT_RSS_FEEDS, load_rss_entries

st.set_page_config(page_title="News Summary Agent", layout="wide")

try:
    if "OPENAI_API_KEY" in st.secrets:
        os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
    if "OPENAI_MODEL" in st.secrets:
        os.environ["OPENAI_MODEL"] = st.secrets["OPENAI_MODEL"]
except Exception:
    pass

if "analysis" not in st.session_state:
    st.session_state.analysis = None

st.title("🗞️ News Summary Agent")
st.caption("Paste a news link or the news text, then get a clear summary and key points.")

with st.sidebar:
    st.header("Agent Settings")
    output_language = st.selectbox("Output language", ["Arabic", "English"], index=0)
    st.markdown("---")
    st.subheader("RSS quick start")
    selected_feed_name = st.selectbox("Choose RSS feed", list(DEFAULT_RSS_FEEDS.keys()))
    feed_url = DEFAULT_RSS_FEEDS[selected_feed_name]
    rss_entries = load_rss_entries(feed_url)
    article_options = {
        f"{idx + 1}. {entry['title']}": entry["link"]
        for idx, entry in enumerate(rss_entries)
        if entry.get("link")
    }
    selected_rss_label = st.selectbox(
        "Pick an article from RSS (optional)",
        ["None"] + list(article_options.keys()),
        index=0,
    )

col1, col2 = st.columns(2)
with col1:
    news_url = st.text_input(
        "News URL",
        value="" if selected_rss_label == "None" else article_options[selected_rss_label],
        placeholder="https://example.com/news-story",
    )
with col2:
    analyze_btn = st.button("Analyze News", use_container_width=True)

news_text = st.text_area(
    "Or paste the news text",
    height=260,
    placeholder="Paste the full news text here if you do not want to use a URL.",
)

if analyze_btn:
    if not news_url.strip() and not news_text.strip():
        st.warning("Please provide a news URL or paste the news text.")
    else:
        with st.spinner("Reading and summarizing the news..."):
            try:
                st.session_state.analysis = analyze_news(
                    news_text=news_text,
                    news_url=news_url,
                    preferred_language=output_language,
                )
                st.success("News analyzed successfully.")
            except Exception as exc:
                st.session_state.analysis = None
                st.error(f"Could not analyze the news: {exc}")

if st.session_state.analysis:
    analysis = st.session_state.analysis

    tab1, tab2, tab3, tab4 = st.tabs([
        "Summary",
        "Key Points",
        "Article Details",
        "Export",
    ])

    with tab1:
        st.subheader(analysis.get("title", "Untitled"))
        st.write(analysis.get("short_summary", ""))
        st.markdown("### Detailed Summary")
        st.write(analysis.get("detailed_summary", ""))

    with tab2:
        st.subheader("Important Points")
        for point in analysis.get("key_points", []):
            if point:
                st.markdown(f"- {point}")
        st.markdown("### Suggested Headline")
        st.write(analysis.get("recommended_headline", ""))

    with tab3:
        meta_df = pd.DataFrame(
            [
                {"Field": "Source", "Value": analysis.get("source", "")},
                {"Field": "Language", "Value": analysis.get("language", "")},
                {"Field": "Category", "Value": analysis.get("category", "")},
                {"Field": "Tone", "Value": analysis.get("tone", "")},
                {
                    "Field": "Important Entities",
                    "Value": ", ".join(analysis.get("important_entities", [])),
                },
            ]
        )
        st.dataframe(meta_df, use_container_width=True, hide_index=True)
        with st.expander("Show extracted article text"):
            st.text_area("Article text", value=analysis.get("article_text", ""), height=320)

    with tab4:
        export_text = "\n".join(
            [
                f"Title: {analysis.get('title', '')}",
                f"Source: {analysis.get('source', '')}",
                "",
                "Short Summary:",
                analysis.get("short_summary", ""),
                "",
                "Detailed Summary:",
                analysis.get("detailed_summary", ""),
                "",
                "Key Points:",
                *[f"- {item}" for item in analysis.get("key_points", []) if item],
            ]
        )
        st.download_button(
            "Download result as TXT",
            data=export_text.encode("utf-8"),
            file_name="news_summary.txt",
            mime="text/plain",
        )
