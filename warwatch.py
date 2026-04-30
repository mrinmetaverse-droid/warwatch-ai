"""CLI WarWatch — same feeds as warwatch_app.py. Set GROQ_API_KEY; never commit keys."""

import os

from dotenv import load_dotenv

load_dotenv()

try:
    import feedparser
except ModuleNotFoundError:
    raise SystemExit(
        "feedparser module nahi mila. Install karo:\n"
        "python -m pip install feedparser groq streamlit"
    )
from groq import Groq

FEEDS = {
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "Firstpost": "https://www.firstpost.com/rss/world.xml",
    "Reuters": "https://feeds.reuters.com/reuters/worldNews",
}


def get_news(limit: int = 5) -> list[str]:
    all_news: list[str] = []
    for source, url in FEEDS.items():
        feed = feedparser.parse(url)
        for entry in feed.entries[:limit]:
            title = getattr(entry, "title", "") or "(no title)"
            all_news.append(f"[{source}] {title.strip()}")
    return all_news


def analyze(news: list[str], api_key: str) -> str:
    client = Groq(api_key=api_key)
    news_text = "\n".join(news)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "Tu ek geopolitical analyst hai. News headlines dekh ke analysis de — especially "
                    "Iran, Israel, US, Middle East, India situation pe. Hindi aur English mix mein baat kar."
                ),
            },
            {"role": "user", "content": f"Aaj ki headlines:\n{news_text}\n\nKya chal raha hai duniya mein?"},
        ],
    )
    return response.choices[0].message.content or ""


def main() -> None:
    api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "Set GROQ_API_KEY: `.env` mein ya PowerShell `$env:GROQ_API_KEY='...'`"
        )

    print("=== WarWatch AI CLI ===")
    print("📡 3 sources se news fetch ho rahi hai...")
    news = get_news()

    print("\n📰 Headlines:")
    for i, n in enumerate(news, 1):
        print(i, "-", n)

    print("\n🤖 AI Analysis:")
    analysis_out = analyze(news, api_key)
    print(analysis_out)

    client = Groq(api_key=api_key)
    chat_history: list = []

    print("\n💬 Questions (quit / exit)")
    while True:
        user = input("\nTu: ").strip()
        if user.lower() in ("quit", "exit"):
            break
        chat_history.append({"role": "user", "content": user})
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Tu geopolitical analyst hai — Hindi English mix."},
                *chat_history,
            ],
        )
        reply = response.choices[0].message.content
        chat_history.append({"role": "assistant", "content": reply})
        print("\nAI:", reply)


if __name__ == "__main__":
    main()
