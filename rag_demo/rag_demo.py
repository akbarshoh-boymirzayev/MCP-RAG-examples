"""
RAG — Retrieval-Augmented Generation (full pipeline)
  INDEXING:  document -> chunks -> embeddings -> vector store
  QUERY:     question -> embedding -> similar chunks (top-k) -> prompt -> LLM -> answer

To run without an API key, TF-IDF (scikit-learn) is used as the embedding.
In a real project: sentence-transformers / OpenAI embeddings + Chroma / FAISS / pgvector.
Run:  pip install scikit-learn numpy  &&  python rag_demo.py
"""
import sys

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from chunking import SAMPLE, sentence_chunks


class VectorStore:
    """The simplest vector store: chunks + their vectors."""

    def __init__(self):
        # demo embedding: TF-IDF (char n-gram).  Real: sentence-transformers
        self.embedder = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self.chunks: list[str] = []
        self.vectors = None

    # ---- 1. INDEXING ------------------------------------------------------
    def add_documents(self, text):
        self.chunks = sentence_chunks(text, limit=160)               # chunking
        self.vectors = self.embedder.fit_transform(self.chunks)      # embedding
        print(f"[INDEX] {len(self.chunks)} chunks embedded, "
              f"vector size = {self.vectors.shape[1]}", file=sys.stderr)  # not stdout!

    # ---- 2. RETRIEVAL -----------------------------------------------------
    def search(self, query, k=2):
        q = self.embedder.transform([query])
        scores = (self.vectors @ q.T).toarray().ravel()   # cosine similarity
        top = np.argsort(scores)[::-1][:k]                # k closest
        return [(float(scores[i]), self.chunks[i]) for i in top]


# ---- 3. AUGMENTATION ------------------------------------------------------
def build_prompt(question, contexts):
    ctx = "\n".join(f"- {c}" for c in contexts)
    return ("Answer using ONLY the context below. "
            "If the answer is not in the context, say 'I don't know'.\n\n"
            f"CONTEXT:\n{ctx}\n\nQUESTION: {question}\nANSWER:")


# ---- 4. GENERATION --------------------------------------------------------
def generate(prompt):
    # Real project:  client.messages.create(model=..., messages=[{"role":"user","content":prompt}])
    context = prompt.split("CONTEXT:\n")[1].split("\n\nQUESTION")[0]
    return "(the LLM writes its answer from this context) -> " + context.splitlines()[0][2:]


if __name__ == "__main__":
    store = VectorStore()
    store.add_documents(SAMPLE)

    for question in ["Is the library open on Saturday?",
                     "When is the scholarship paid?",
                     "Can I use my phone during the exam?"]:
        print("\n" + "=" * 78)
        print("[QUESTION]", question)
        hits = store.search(question, k=2)
        for score, chunk in hits:
            print(f"[FOUND] score={score:.3f} | {chunk}")
        prompt = build_prompt(question, [c for _, c in hits])
        print("[PROMPT]\n" + prompt)
        print("[ANSWER]", generate(prompt))
