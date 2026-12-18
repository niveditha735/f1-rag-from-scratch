import json
import time
import urllib.request
import urllib.error

from rag import load_chunks, Index

API_KEY = input("Paste your Google AI Studio key: ").strip()
MODEL = "gemini-3.5-flash-lite"
URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"

INSTRUCTIONS = (
    "You answer questions using ONLY the numbered passages provided. "
    "If the passages do not contain the answer, reply exactly: "
    "\"I can't find that in the document.\" "
    "Keep answers short, and cite the passage numbers you used, like [1]."
)


def ask_model(question, passages):
    numbered = "\n\n".join("[%d] %s" % (i + 1, p) for i, p in enumerate(passages))
    user_message = "Passages:\n" + numbered + "\n\nQuestion: " + question
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system", "content": INSTRUCTIONS},
            {"role": "user", "content": user_message},
        ],
    }).encode()
    request = urllib.request.Request(
        URL,
        data=body,
        headers={
            "Authorization": "Bearer " + API_KEY,
            "Content-Type": "application/json",
            "User-Agent": "rag-tool",
        },
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request) as response:
                data = json.load(response)
            return data["choices"][0]["message"]["content"], data.get("usage", {})
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                print("  busy (%d), waiting 20s..." % e.code)
                time.sleep(20)
            else:
                return "[ERROR %d] %s" % (e.code, e.read().decode()[:200]), {}
    return "[ERROR] model busy, try again later", {}


def answer(question, index):
    results = index.search(question)
    if not results:
        return "I can't find that in the document.", [], {}
    passages = [text for text, score in results]
    reply, usage = ask_model(question, passages)
    return reply, results, usage


if __name__ == "__main__":
    index = Index(load_chunks("rules.txt"))
    print("Ready.")
    while True:
        question = input("\nAsk a question (or 'quit'): ")
        if not question.strip():
            continue
        
        if question.lower() == "quit":
            break
        reply, results, usage = answer(question, index)
        print("\nAnswer:", reply)
        for i, (text, score) in enumerate(results):
            print("  [%d] score %.3f: %s..." % (i + 1, score, text[:100]))
        if usage:
            print("  tokens:", usage)
