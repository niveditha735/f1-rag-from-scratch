import rag

TESTS = [
    ("What is the minimum weight of the car and driver?", "724"),
    ("What is the maximum wheelbase?", "340"),
    ("How many points does second place get?", "18 points"),
]

rag.MIN_SCORE = 0  # switch the threshold off so we can see raw scores

for size in (40, 60, 80, 120):
    rag.CHUNK_WORDS = size
    rag.OVERLAP = size // 4
    index = rag.Index(rag.load_chunks("rules.txt"))
    print("\n=== CHUNK_WORDS = %d (%d chunks) ===" % (size, len(index.chunks)))
    for question, answer in TESTS:
        results = index.search(question, k=5)
        rank = None
        for i, (text, score) in enumerate(results):
            if answer in text:
                rank = i + 1
                break
        top_score = results[0][1] if results else 0
        print("  rank of right chunk: %-5s top score: %.3f  | %s"
              % (rank, top_score, question))
