"""
WarWatch — Streamlit web app: Al Jazeera, Firstpost, Reuters news + Groq analysis + chat.
Project root mein `.env` file — `GROQ_API_KEY=...` ya env var /
`.streamlit/secrets.toml` mein `GROQ_API_KEY`.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import feedparser
from dotenv import load_dotenv
from groq import Groq
import streamlit as st

_PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(_PROJECT_ROOT / ".env")

SYSTEM_ANALYST = (
    "Tu ek geopolitical analyst hai. Headlines dekho aur concise analysis do — Iran, Israel, "
    "US, Middle East, Asia, trade, aur global conflict context. Hindi aur English mix mein likho "
    "(Hinglish natural rahe)."
)

SYSTEM_CHAT = (
    "Tu WarWatch geopolitical analyst hai — same tone as headline analysis (Hinglish mix). "
    "Facts unclear hon to bola karo ki sources limited hain."
)

FEEDS = {
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "Firstpost": "https://www.firstpost.com/rss/world.xml",
    "Reuters": "https://feeds.reuters.com/reuters/worldNews",
}

DEFAULT_MODEL = "llama-3.3-70b-versatile"
FETCH_PER_FEED = 8
MODEL_CHOICES = [DEFAULT_MODEL, "llama-3.1-8b-instant"]


@dataclass
class Article:
    source: str
    title: str
    link: str
    summary: str


def _groq_api_key() -> str | None:
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if key:
        return key
    try:
        return st.secrets.get("GROQ_API_KEY", "").strip()
    except Exception:
        return None


def get_groq_client() -> Groq | None:
    key = _groq_api_key()
    if not key:
        return None
    return Groq(api_key=key)


def fetch_articles(limit_per_feed: int = FETCH_PER_FEED) -> list[Article]:
    out: list[Article] = []
    for source, url in FEEDS.items():
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:limit_per_feed]:
                summary = getattr(entry, "summary", "") or getattr(entry, "description", "") or ""
                if isinstance(summary, str) and len(summary) > 400:
                    summary = summary[:400] + "…"
                link = getattr(entry, "link", "") or ""
                title = getattr(entry, "title", "") or "(no title)"
                out.append(Article(source=source, title=title.strip(), link=link, summary=summary))
        except Exception:
            continue
    return out


def headlines_for_prompt(articles: list[Article]) -> str:
    lines = []
    for a in articles:
        lines.append(f"[{a.source}] {a.title}")
        if a.summary:
            lines.append(f"  Summary: {a.summary}")
    return "\n".join(lines)


def run_analysis(client: Groq, model: str, articles: list[Article]) -> str:
    prompt = headlines_for_prompt(articles)
    r = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_ANALYST},
            {"role": "user", "content": f"Aaj ki headlines:\n\n{prompt}\n\nKya trends dikh rahe hain? Short synthesis de."},
        ],
    )
    return r.choices[0].message.content or ""


def chat_reply(client: Groq, model: str, conversation: list[dict], news_context: str) -> str:
    ctx = news_context.strip()[:8000]
    sys_with_ctx = SYSTEM_CHAT + "\n\n[Background — fetched headlines]\n" + ctx
    r = client.chat.completions.create(
        model=model,
        messages=[{"role": "system", "content": sys_with_ctx}] + conversation,
    )
    return r.choices[0].message.content or ""


def main() -> None:
    st.set_page_config(page_title="WarWatch", page_icon="🌍", layout="wide")
    st.title("WarWatch")
    st.caption("Al Jazeera · Firstpost · Reuters — Groq AI analysis & chat")

    client = get_groq_client()
    if not client:
        st.error(
            "Groq API key missing. Project folder mein `.env` banana: `GROQ_API_KEY=your-key`, "
            "ya `$env:GROQ_API_KEY='...'` (PowerShell), ya `.streamlit/secrets.toml`."
        )
        return

    if "articles" not in st.session_state:
        st.session_state.articles = []
    if "analysis" not in st.session_state:
        st.session_state.analysis = ""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "model" not in st.session_state:
        st.session_state.model = DEFAULT_MODEL

    with st.sidebar:
        st.session_state.model = st.selectbox("Groq model", MODEL_CHOICES, index=0)
        n_per = st.slider("Headlines per source", min_value=3, max_value=15, value=FETCH_PER_FEED)
        auto_after_fetch = st.checkbox("Fetch ke baad analysis auto-run", value=False)
        if st.button("Clear chat history", use_container_width=True):
            st.session_state.messages = []

        if st.button("📡 News refresh", type="primary", use_container_width=True):
            with st.spinner("RSS se fetch ho raha hai..."):
                st.session_state.articles = fetch_articles(limit_per_feed=n_per)
            st.session_state.analysis = ""
            if auto_after_fetch and st.session_state.articles and client:
                with st.spinner("Groq analysis..."):
                    try:
                        st.session_state.analysis = run_analysis(
                            client, st.session_state.model, st.session_state.articles
                        )
                    except Exception as e:
                        st.error(str(e))
            st.success(f"{len(st.session_state.articles)} items")

    tab_news, tab_analysis, tab_chat = st.tabs(["📰 News", "📊 Analysis", "💬 Chat"])

    articles: list[Article] = st.session_state.articles
    news_prompt = headlines_for_prompt(articles) if articles else ""

    with tab_news:
        if not articles:
            st.info('Sidebar mein "**News refresh**" dabao.')
        else:
            for a in articles:
                with st.expander(f"[{a.source}] {a.title}", expanded=False):
                    if a.link:
                        st.markdown(f"[Open article]({a.link})")
                    if a.summary:
                        st.markdown(a.summary)

    with tab_analysis:
        if not articles:
            st.warning("Pehle news fetch karo.")
        elif st.button("Run / refresh AI analysis", type="primary"):
            with st.spinner("Groq analysis..."):
                try:
                    st.session_state.analysis = run_analysis(client, st.session_state.model, articles)
                except Exception as e:
                    st.session_state.analysis = ""
                    st.error(str(e))

        if st.session_state.analysis:
            st.markdown(st.session_state.analysis)
        elif articles:
            st.caption('"Run / refresh AI analysis" dabao.')

    with tab_chat:
        if not articles:
            st.warning("Better context ke liye pehle News refresh karo (recommended).")

        hint = news_prompt if articles else "(No headlines — generic geopolitics chat.)"
        if chat_user := st.chat_input("Sawal pucho..."):
            st.session_state.messages.append({"role": "user", "content": chat_user})

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        msgs = st.session_state.messages
        if msgs and msgs[-1]["role"] == "user":
            with st.chat_message("assistant"):
                with st.spinner("Soch rahe hain..."):
                    try:
                        assistant_text = chat_reply(
                            client,
                            st.session_state.model,
                            msgs,
                            hint,
                        )
                    except Exception as e:
                        assistant_text = f"Error: {e}"
                    st.markdown(assistant_text)
            st.session_state.messages.append({"role": "assistant", "content": assistant_text})


if __name__ == "__main__":
    main()
