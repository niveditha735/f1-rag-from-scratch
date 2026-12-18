from cost_tracker import CostTracker, PRICES
from rag import load_chunks, Index
import rag_answer  # asks for your API key once

MODEL = "gemini-3.5-flash-lite"
# Dollars per 1 million tokens, from Google's pricing page (December 2026)
PRICES[MODEL] = {"input": 0.30, "output": 2.50}

tracker = CostTracker(budget=0.05)

if __name__ == "__main__":
    index = Index(load_chunks("rules.txt"))
    print("Ready. Budget: $%.2f" % tracker.budget)

    while True:
        question = input("\nAsk a question (or 'quit'): ")
        if not question.strip():
            continue
        if question.lower() == "quit":
            break

        reply, results, usage = rag_answer.answer(question, index)
        print("\nAnswer:", reply)

        if usage:
            try:
                cost = tracker.record(
                    MODEL,
                    usage.get("prompt_tokens", 0),
                    usage.get("completion_tokens", 0),
                    step="answer",
                )
                print("  cost this question: $%.6f" % cost)
            except RuntimeError as e:
                print("\nSTOPPED:", e)
                break

    tracker.report()
    tracker.save("rag_cost_log.json")
