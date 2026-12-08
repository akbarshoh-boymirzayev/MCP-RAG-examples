"""
CHUNKING — ways to split text into small pieces (chunks).
Run:  python chunking.py
"""
import re


# 1) Fixed-size: cut every N characters, with overlap
def fixed_size_chunks(text, size=200, overlap=40):
    chunks, start = [], 0
    step = size - overlap        # 160
    while start < len(text):
        chunks.append(text[start:start + size])
        start += step
    return chunks


# 2) Sentence-based: collect whole sentences up to a limit
def sentence_chunks(text, limit=250):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks, current = [], ""
    for s in sentences:
        if len(current) + len(s) > limit and current:
            chunks.append(current.strip())
            current = ""
        current += s + " "
    if current.strip():
        chunks.append(current.strip())
    return chunks


# 3) Recursive: paragraphs first, then sentences, then words if still too big
def recursive_chunks(text, limit=250, seps=("\n\n", ". ", " ")):
    if len(text) <= limit:                        # fits -> done
        return [text.strip()] if text.strip() else []
    sep, *rest = seps                             # paragraphs first
    chunks, current = [], ""
    for part in text.split(sep):
        piece = part + (sep if sep != "\n\n" else "")
        if len(current) + len(piece) <= limit:    # keep collecting
            current += piece
            continue
        if current: chunks.append(current.strip())
        if len(piece) > limit and rest:           # too big -> next separator
            chunks.extend(recursive_chunks(piece, limit, tuple(rest)))
            current = ""
        else:
            current = piece
    if current.strip(): chunks.append(current.strip())
    return chunks


SAMPLE = (
    "The university library is open Monday to Friday from 8:00 to 20:00. "
    "On Saturday it is open from 10:00 to 16:00. Sunday is a day off.\n\n"
    "To be admitted to an exam, a student must attend at least 80 percent of classes. "
    "Phones and smart watches are not allowed during the exam.\n\n"
    "Students with excellent grades receive a higher scholarship. "
    "The scholarship is paid to the bank card on the 25th of every month."
)

if __name__ == "__main__":
    for name, fn in [("FIXED-SIZE (200, overlap 40)", fixed_size_chunks),
                     ("SENTENCE (limit 250)", sentence_chunks),
                     ("RECURSIVE (limit 250)", recursive_chunks)]:
        chunks = fn(SAMPLE)
        print(f"\n=== {name}: {len(chunks)} chunks ===")
        for i, c in enumerate(chunks):
            print(f"[{i}] ({len(c)} chars) {c!r}")
