#!/usr/bin/env python3
"""Answer a question from one document, and say exactly where the answer came from.

This is retrieval, not generation: it splits the document into passages, ranks them by
how many of the question's terms they contain (rarer terms weigh more), and returns the
best passage with a citation of the file and line range. If nothing matches it says so
instead of answering from nowhere.

The structured prompt it prints is the shape you would send to a model for a RAG answer:
the retrieved passage as context, the question, and an instruction to answer only from
the context and to name the source.

    python3 src/doc_qa.py "what are the earning criteria" README.md
"""

import math
import re
import sys
from collections import Counter

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "of", "to", "in", "on", "for", "and",
    "or", "what", "which", "who", "how", "does", "do", "did", "it", "this", "that",
    "with", "from", "by", "as", "at", "be", "its", "their", "there", "i", "you",
}
WORD = re.compile(r"[a-z0-9]+")


def terms(text):
    return [word for word in WORD.findall(text.lower()) if word not in STOPWORDS]


def passages(text):
    """Split on blank lines, keeping the line range each passage occupies."""
    chunks, start, buffer, last = [], 1, [], 1
    for number, line in enumerate(text.split("\n"), start=1):
        last = number
        if line.strip():
            if not buffer:
                start = number
            buffer.append(line)
        elif buffer:
            chunks.append({"text": "\n".join(buffer), "start": start, "end": number - 1})
            buffer = []
    if buffer:
        chunks.append({"text": "\n".join(buffer), "start": start, "end": last})
    return _merge_headings(chunks)


def _merge_headings(chunks):
    """A heading on its own is a label, not a passage: glue it to the text it introduces."""
    merged = []
    pending = None
    for chunk in chunks:
        is_heading = all(line.lstrip().startswith("#") for line in chunk["text"].split("\n"))
        if is_heading:
            pending = chunk if pending is None else {
                "text": pending["text"] + "\n" + chunk["text"],
                "start": pending["start"], "end": chunk["end"]}
            continue
        if pending is not None:
            merged.append({"text": pending["text"] + "\n\n" + chunk["text"],
                           "start": pending["start"], "end": chunk["end"]})
            pending = None
        else:
            merged.append(chunk)
    if pending is not None:
        merged.append(pending)
    return merged


def rank(question, chunks):
    """Score each passage: a term that appears in few passages counts for more."""
    question_terms = set(terms(question))
    if not question_terms:
        return []
    document_frequency = Counter()
    for chunk in chunks:
        for term in set(terms(chunk["text"])):
            document_frequency[term] += 1
    total = len(chunks)
    scored = []
    for chunk in chunks:
        words = Counter(terms(chunk["text"]))
        score = sum(words[term] * math.log((total + 1) / (document_frequency[term] + 0.5))
                    for term in question_terms if words[term])
        if score > 0:
            scored.append((score, chunk))
    return sorted(scored, key=lambda pair: -pair[0])


def answer(question, path):
    text = open(path, encoding="utf-8").read()
    chunks = passages(text)
    scored = rank(question, chunks)
    if not scored:
        return {"found": False, "reason": "no passage in the document shares a term with the question",
                "citation": None, "passage": None, "score": 0.0}
    score, chunk = scored[0]
    return {"found": True, "citation": f"{path}:{chunk['start']}-{chunk['end']}",
            "passage": chunk["text"], "score": round(score, 4)}


def prompt_for(question, result):
    """The message you would send to a model, with the retrieved passage as its context."""
    context = result["passage"] or "(nothing retrieved)"
    return (
        "You answer only from the context below.\n"
        "If the context does not contain the answer, say that it does not.\n"
        "Always name the source line range you used.\n\n"
        f"Context ({result['citation'] or 'none'}):\n{context}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    question = argv[1]
    path = argv[2] if len(argv) > 2 else "README.md"
    result = answer(question, path)
    if not result["found"]:
        print(f"not found: {result['reason']}")
        return 1
    print(f"source: {result['citation']}  (score {result['score']})")
    print(f"passage: {result['passage']}")
    print("\n--- structured prompt ---")
    print(prompt_for(question, result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
