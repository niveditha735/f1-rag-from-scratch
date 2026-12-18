from rag import load_chunks, Index, tokenize

index = Index(load_chunks("rules.txt"))
for q in ["What is the minimum weight of the car and driver?",
          "What is the maximum wheelbase?"]:
    print("\nQUESTION:", q)
    print("Tokens searched:", tokenize(q))
    results = index.search(q, k=5)
    if not results:
        print("  nothing above MIN_SCORE")
    for text, score in results:
        print("  %.3f  %s..." % (score, text[:120]))
