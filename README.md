# F1 Regulations RAG (from scratch)

A retrieval-augmented generation pipeline built without RAG libraries. It answers questions about the Formula One regulations from a Wikipedia article, cites the passages it used, and refuses when the document has no answer.

## How it works
1. **Clean and chunk:** strip the references section, then split the text into overlapping 60-word chunks.
2. **Index:** TF-IDF vectors written in plain Python, with a crude stemmer, ordinal handling and a small synonym list.
3. **Retrieve:** cosine similarity between the question and every chunk. A minimum score drops weak matches before the model is called.
4. **Generate:** the top passages go to a Gemini model, which must answer only from them and cite passage numbers, or say it can't find the answer.

## Files
| File | Purpose |
|---|---|
| `rag.py` | Chunking, indexing, retrieval |
| `rag_answer.py` | Calls the model with the retrieved passages |
| `evaluate.py` | Runs the test questions and prints scores |
| `eval_results.json` | Every question, reply and score from the last evaluation |
| `debug.py` | Shows which chunks a question retrieves and their scores |
| `experiment.py` | Compares chunk sizes on the questions that failed |
| `cost_tracker.py` | Logs tokens and cost per model call, with a budget limit |
| `rag_with_cost.py` | Runs the RAG with cost tracking turned on |
| `rag_cost_log.json` | Cost log from a sample session |
| `rules.txt` | Source text |

## How to run
Python 3 only, no packages needed.
1. Get a Google AI Studio API key.
2. `python rag_answer.py`, then paste your key at the prompt. Never commit your key.
3. `python evaluate.py` runs the test questions.
4. `python rag_with_cost.py` answers questions and prints a cost report.

## Results
Model: `gemini-3.5-flash-lite`, December 2026.

| Version | Retrieval | Answers | Refusals |
|---|---|---|---|
| Baseline (120-word chunks) | 12/14 | 12/14 | 5/5 |
| 60-word chunks + stemmer + synonyms (tuned on these questions) | 14/14 | 14/14 | 5/5 |
| **Held-out questions (not tuned on)** | **4/5** | **4/5** | **2/2** |

## Cost
`rag_with_cost.py` uses the token counts from each API reply and the model's published prices ($0.30 per 1M input tokens, $2.50 per 1M output tokens). In a sample session of 3 questions, 2 reached the model and the total was $0.000279. Questions that retrieval refuses never reach the model and cost nothing. I used the free tier, so I wasn't charged. Prices are typed in by hand and may go out of date.

## What I learned
- **Ordinals:** "second" vs "2nd" ranked the right chunk second. Fixed by normalising ordinals.
- **Word forms:** "ban" vs "banned" missed the right passage entirely. A simple stemmer fixed it.
- **Chunk size:** bigger chunks diluted scores, and the right chunk for the wheelbase question fell below the score threshold at 120 words.
- **Vocabulary mismatch:** "minimum weight" vs "weigh at least" needed a hand-written synonym. Keyword search can't solve this in general, and embeddings would.
- **Two layers of refusal:** a score threshold blocks weak matches before the model is called, and the model refuses if the passages don't answer the question.

## Limitations
- Small test set (19 answerable, 7 unanswerable), written by me. The first 14 questions were used for tuning, so the held-out score is the more honest one.
- Answers are checked by substring match, which can give false passes.
- Held-out miss: "maximum width of the main body". Probably a vocabulary mismatch ("width" vs "wide"), not yet confirmed.
- One document, one model, one run.
- The synonym list was added after seeing failing questions and will not generalise.

## Next
- Replace TF-IDF with embedding-based retrieval and compare
- A larger held-out set, with repeat runs

## Source
Text from Wikipedia's "Formula One regulations" article, used under CC BY-SA 4.0.
