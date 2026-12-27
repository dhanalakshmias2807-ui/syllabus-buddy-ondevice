"""On-device question answering over one PDF.

Everything runs on this laptop:
  - the PDF is read with PyMuPDF
  - the best passages are found with BM25 keyword search (or BM25 + local embeddings)
  - a small open model (Qwen2.5 3B, via Ollama) writes the answer from those passages only
Every answer shows the PDF page(s) it used.
"""
import json
import math
import re
import time
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import pymupdf

OLLAMA = "http://localhost:11434"
DEFAULT_PDF = Path(__file__).parent / "data" / "aicte_cs_aids.pdf"
NOT_FOUND = "Sorry, I could not find this in the document."

STOP = set("""a an the of and or to in on for is are was were be by with as at from that this these those it its
which what who whom how when where why do does did can could should would will shall may might must about into
than then there their them they i you we he she his her our your not no yes if so such all any each other also
has have had being been per vs etc""".split())


def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]


@dataclass
class Chunk:
    page: int          # PDF page number, starting at 1
    text: str
    tokens: list = field(default_factory=list)
    vector: list = None


def load_chunks(pdf_path=DEFAULT_PDF, chunk_words=250, overlap=50):
    """Split every page into overlapping word windows. Each chunk remembers its page."""
    doc = pymupdf.open(pdf_path)
    chunks = []
    for i, page in enumerate(doc):
        words = " ".join(page.get_text().split()).split(" ")
        if len(words) < 5:
            continue
        step = max(1, chunk_words - overlap)
        for start in range(0, len(words), step):
            piece = " ".join(words[start:start + chunk_words])
            chunks.append(Chunk(page=i + 1, text=piece, tokens=tokenize(piece)))
            if start + chunk_words >= len(words):
                break
    return chunks


class BM25:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks, self.k1, self.b = chunks, k1, b
        self.avg = sum(len(c.tokens) for c in chunks) / len(chunks)
        df = Counter()
        for c in chunks:
            df.update(set(c.tokens))
        n = len(chunks)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}
        self.tf = [Counter(c.tokens) for c in chunks]

    def scores(self, query):
        q = tokenize(query)
        out = []
        for c, tf in zip(self.chunks, self.tf):
            s = 0.0
            for w in q:
                if w in tf:
                    f = tf[w]
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(c.tokens) / self.avg))
            out.append(s)
        return out


def _post(path, payload, timeout=300):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def embed(texts, model="nomic-embed-text"):
    vecs = []
    for i in range(0, len(texts), 32):
        vecs += _post("/api/embed", {"model": model, "input": texts[i:i + 32]})["embeddings"]
    return vecs


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) + 1e-9)


class Assistant:
    def __init__(self, pdf=DEFAULT_PDF, model="qwen2.5:3b", retrieval="bm25", top_k=4, chunk_words=250, overlap=50,
                 doc_name=None):
        self.model, self.retrieval, self.top_k = model, retrieval, top_k
        # doc_name: a short name for an uploaded document; None = the AICTE curriculum (used in the evaluation)
        self.about = f"the document '{doc_name}'" if doc_name else \
            "the AICTE Model Curriculum for B.Tech CSE (AI & Data Science)"
        self.chunks = load_chunks(pdf, chunk_words, overlap)
        self.bm25 = BM25(self.chunks)
        if retrieval == "hybrid":
            cache = Path(pdf).with_suffix(f".emb{chunk_words}_{overlap}.json")
            if cache.exists():
                vecs = json.loads(cache.read_text())
            else:
                vecs = embed(["search_document: " + c.text for c in self.chunks])
                cache.write_text(json.dumps(vecs))
            for c, v in zip(self.chunks, vecs):
                c.vector = v

    def search(self, question):
        bm = self.bm25.scores(question)
        if self.retrieval == "bm25":
            order = sorted(range(len(bm)), key=lambda i: -bm[i])
        else:  # hybrid: reciprocal rank fusion of keyword rank and meaning (embedding) rank
            qv = embed(["search_query: " + question])[0]
            em = [cosine(qv, c.vector) for c in self.chunks]
            r1 = {i: r for r, i in enumerate(sorted(range(len(bm)), key=lambda i: -bm[i]))}
            r2 = {i: r for r, i in enumerate(sorted(range(len(em)), key=lambda i: -em[i]))}
            fused = {i: 1 / (60 + r1[i]) + 1 / (60 + r2[i]) for i in range(len(self.chunks))}
            order = sorted(fused, key=lambda i: -fused[i])
        return [self.chunks[i] for i in order[: self.top_k]]

    def ask(self, question):
        t0 = time.perf_counter()
        hits = self.search(question)
        context = "\n\n".join(f"[Page {c.page}]\n{c.text}" for c in hits)
        system = (
            f"You answer questions about {self.about}. "
            "Use ONLY the passages given. Keep the answer short (1-4 sentences). "
            "After each fact, write the page in brackets, like (Page 23). "
            f"If the passages do not contain the answer, reply exactly: {NOT_FOUND}"
        )
        user = f"Passages:\n{context}\n\nQuestion: {question}"
        r = _post("/api/chat", {
            "model": self.model, "stream": False,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "options": {"temperature": 0, "num_ctx": 4096},
        })
        answer = r["message"]["content"].strip()
        cited = sorted({int(p) for p in re.findall(r"[Pp]age\s*(\d+)", answer)})
        return {
            "question": question,
            "answer": answer,
            "pages_cited": cited,
            "pages_retrieved": [c.page for c in hits],
            "passages": [{"page": c.page, "text": c.text} for c in hits],
            "seconds": round(time.perf_counter() - t0, 2),
            "refused": NOT_FOUND.lower()[:30] in answer.lower(),
        }


if __name__ == "__main__":
    import sys
    a = Assistant()
    q = " ".join(sys.argv[1:]) or "How many total credits does the programme have?"
    res = a.ask(q)
    print(res["answer"])
    print(f"\nPages used: {res['pages_cited'] or res['pages_retrieved']}   ({res['seconds']} s)")
    for p in res["passages"]:
        print(f"\n--- Page {p['page']} ---\n{p['text'][:300]}...")
