import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

_api_key = os.environ.get("GROQ_API_KEY", "").strip()
if not _api_key:
    raise SystemExit(
        "Set GROQ_API_KEY: project folder mein `.env` file — GROQ_API_KEY=...\n"
        "(PowerShell: $env:GROQ_API_KEY='...')"
    )

client = Groq(api_key=_api_key)

chat_history = []

print("AI Agent ready hai! (quit likhke band karo)")

while True:
    user_input = input("Tu: ")

    if user_input == "quit":
        print("Agent band ho raha hai!")
        break

    chat_history.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=chat_history,
    )

    reply = response.choices[0].message.content
    chat_history.append({"role": "assistant", "content": reply})

    print("AI:", reply)
