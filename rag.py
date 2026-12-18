import math
import re
from collections import Counter

CHUNK_WORDS = 60
OVERLAP = 15
MIN_SCORE = 0.15

STOPWORDS = set(
    "a an and are as at be by for from has have in is it its of on or that the "
    "to was were what when which who will with if do does how can".split()
)

ORDINALS = {
    "1st": "first", "2nd": "second", "3rd": "third", "4th": "fourth",
    "5th": "fifth", "6th": "sixth", "7th": "seventh", "8th": "eighth",
    "9th": "ninth", "10th": "tenth",
}

# Hand-written fixes for words that mean the same but are spelled differently
SYNONYMS = {
    "weight": "weigh",
    "minimum": "least",
}


def clean(text):
    """Cut the Notes / References / External links sections off the end."""
    for marker in ["\nNotes\n", "\nReferences\n", "\nExternal links\n"]:
        pos = text.find(marker)
        if pos != -1:
            text = text[:pos]
    return text


def stem(word):
    """Crude stemmer: banned -> ban, points -> point, penalties -> penalty."""
    if len(word) <= 3:
        return word
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    for suffix in ("ing", "ed", "s"):
        if word.endswith(suffix) and not word.endswith("ss") and len(word) - len(suffix) >= 3:
            word = word[:-len(suffix)]
            break
    if len(word) >= 4 and word[-1] == word[-2] and word[-1] not in "aeiouls":
        word = word[:-1]
    return word


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    words = [w for w in words if w not in STOPWORDS]
    words = [ORDINALS.get(w, w) for w in words]
    words = [SYNONYMS.get(w, w) for w in words]
    return [stem(w) for w in words]


def load_chunks(path):
    text = clean(open(path, encoding="utf-8").read())
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        chunks.append(" ".join(words[start:start + CHUNK_WORDS]))
        start += CHUNK_WORDS - OVERLAP
    return chunks


class Index:
    def __init__(self, chunks):
        self.chunks = chunks
        self.token_lists = [tokenize(c) for c in chunks]
        n = len(chunks)
        doc_freq = Counter()
        for tokens in self.token_lists:
            doc_freq.update(set(tokens))
        # Inverse document frequency: rare words get higher weight
        self.idf = {w: math.log((n + 1) / (df + 1)) + 1 for w, df in doc_freq.items()}
        self.vectors = [self.vectorize(tokens) for tokens in self.token_lists]

    def vectorize(self, tokens):
        counts = Counter(tokens)
        total = len(tokens) or 1
        vec = {w: (c / total) * self.idf.get(w, 0) for w, c in counts.items()}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1
        return {w: v / norm for w, v in vec.items()}

    def search(self, question, k=5):
        q_vec = self.vectorize(tokenize(question))
        scores = []
        for i, vec in enumerate(self.vectors):
            score = sum(q_vec[w] * vec.get(w, 0) for w in q_vec)
            scores.append((score, i))
        scores.sort(reverse=True)
        return [(self.chunks[i], s) for s, i in scores[:k] if s >= MIN_SCORE]


if __name__ == "__main__":
    chunks = load_chunks("rules.txt")
    index = Index(chunks)
    print("Loaded", len(chunks), "chunks")

    while True:
        question = input("\nAsk a question (or 'quit'): ")
        if not question.strip():
            continue
        if question.lower() == "quit":
            break
        results = index.search(question)
        if not results:
            print("\nNo relevant passage found in the document.")
        for text, score in results:
            print("\n[score %.3f] %s..." % (score, text[:500]))
