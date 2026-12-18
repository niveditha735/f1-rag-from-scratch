import json
import time

from rag import load_chunks, Index
import rag_answer  # asks for your API key once when imported

# (question, acceptable answers). Empty list = should be refused.
TESTS = [
    ("How many points does second place get?", ["18"]),
    ("How many penalty points lead to a race ban?", ["twelve", "12"]),
    ("How wide can an F1 car be?", ["190"]),
    ("What is the minimum weight of the car and driver?", ["724"]),
    ("What colour band marks the soft tyre?", ["red"]),
    ("When was refuelling banned?", ["2010"]),
    ("What is the maximum wheelbase?", ["340"]),
    ("How many gear ratios are required since 2014?", ["8", "eight"]),
    ("How many sets of dry tyres are allowed on a race weekend?", ["13", "thirteen"]),
    ("How many seconds are added for a drive-through penalty in the last 5 laps?", ["twenty", "20"]),
    ("What is the maximum power of the MGU-K in 2026?", ["350"]),
    ("Since which year must cars have the halo?", ["2018"]),
    ("Who supplies the tyres?", ["pirelli"]),
    ("Which flag means a driver is disqualified?", ["black"]),
    ("Who is the fastest driver?", []),
    ("What is the capital of France?", []),
    ("Who won the 2023 championship?", []),
    ("How much does a Pirelli tyre cost?", []),
    ("What is the best pizza topping?", []),
    ("How many sets of intermediate tyres are allowed?", ["4", "four"]),
    ("What does a white flag indicate?", ["slow"]),
    ("What is the maximum height of an F1 car?", ["95"]),
    ("How long must a nosebox withstand its force test?", ["30"]),
    ("What is the maximum width of the main body?", ["190"]),
    ("What is the best F1 team of all time?", []),
    ("How many calories are in a banana?", []),
]


def refused(reply):
    return "find that in the document" in reply.lower()


if __name__ == "__main__":
    index = Index(load_chunks("rules.txt"))
    rows = []
    for question, expected in TESTS:
        reply, results, usage = rag_answer.answer(question, index)
        reply_l = reply.lower()
        if expected:
            hit = any(e in text.lower() for text, _ in results for e in expected)
            correct = any(e in reply_l for e in expected)
        else:
            hit = None
            correct = refused(reply)
        rows.append({
            "question": question, "expected": expected, "reply": reply,
            "retrieval_hit": hit, "correct": correct,
            "tokens": usage.get("total_tokens", 0),
        })
        print("%-6s %s" % ("OK" if correct else "WRONG", question))
        time.sleep(4)

    answerable = [r for r in rows if r["expected"]]
    unanswerable = [r for r in rows if not r["expected"]]
    print("\n=== Results ===")
    print("Retrieval hit rate: %d/%d" % (sum(r["retrieval_hit"] for r in answerable), len(answerable)))
    print("Answer accuracy:    %d/%d" % (sum(r["correct"] for r in answerable), len(answerable)))
    print("Correct refusals:   %d/%d" % (sum(r["correct"] for r in unanswerable), len(unanswerable)))
    print("Total tokens:", sum(r["tokens"] for r in rows))

    with open("eval_results.json", "w") as f:
        json.dump(rows, f, indent=2)
