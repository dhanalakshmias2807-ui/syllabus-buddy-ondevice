"""Run the 25 test questions and score the assistant.

Usage:
  python evaluate.py --name baseline
  python evaluate.py --name hybrid --retrieval hybrid

Scoring (automatic, then checked by hand):
  - In-document questions: correct if the answer contains every required keyword group
    (a group is "a|b|c" = any one of them; groups are separated by ";").
  - Not-in-document questions: correct only if the assistant says it could not find the answer.
  - Made up (hallucination): it answered a not-in-document question, OR it gave a wrong answer
    instead of saying it could not find it.
  - Page hit: at least one retrieved page is one of the expected pages.
"""
import argparse
import csv
import json
import statistics
import time
from pathlib import Path

import psutil

from assistant import Assistant

HERE = Path(__file__).parent


def ollama_memory_mb():
    total = 0
    for p in psutil.process_iter(["name", "memory_info"]):
        name = (p.info["name"] or "").lower()
        if "ollama" in name or "llama" in name:
            total += p.info["memory_info"].rss
    return round(total / 1e6)


def keyword_ok(answer, rule):
    a = answer.lower()
    return all(any(alt.strip().lower() in a for alt in group.split("|")) for group in rule.split(";") if group.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="baseline")
    ap.add_argument("--model", default="qwen2.5:3b")
    ap.add_argument("--retrieval", default="bm25", choices=["bm25", "hybrid"])
    ap.add_argument("--chunk", type=int, default=250)
    ap.add_argument("--overlap", type=int, default=50)
    ap.add_argument("--top_k", type=int, default=4)
    args = ap.parse_args()

    bot = Assistant(model=args.model, retrieval=args.retrieval, chunk_words=args.chunk, overlap=args.overlap, top_k=args.top_k)
    bot.ask("warm up: how many credits?")  # load the model into memory first, so timings are fair
    py = psutil.Process()

    rows, peak = [], 0
    with open(HERE / "eval" / "questions.csv", encoding="utf-8") as f:
        qs = list(csv.DictReader(f))
    for q in qs:
        r = bot.ask(q["question"])
        peak = max(peak, ollama_memory_mb() + round(py.memory_info().rss / 1e6))
        expected_pages = {int(p) for p in q["expected_pages"].split(";") if p}
        if q["type"] == "not_in_doc":
            correct = r["refused"]
            made_up = not r["refused"]
            page_hit = ""
        else:
            correct = (not r["refused"]) and keyword_ok(r["answer"], q["must_include"])
            made_up = (not r["refused"]) and not correct
            page_hit = bool(expected_pages & set(r["pages_retrieved"]))
        rows.append({
            "id": q["id"], "type": q["type"], "question": q["question"], "expected_answer": q["expected_answer"],
            "answer": r["answer"].replace("\n", " "), "pages_retrieved": " ".join(map(str, r["pages_retrieved"])),
            "pages_cited": " ".join(map(str, r["pages_cited"])), "expected_pages": q["expected_pages"].replace(";", " "),
            "page_hit": page_hit, "correct": int(correct), "made_up": int(made_up), "seconds": r["seconds"],
        })
        print(f"{q['id']:>2} {q['type']:<10} {'OK ' if correct else 'BAD'} {r['seconds']:>5}s  {r['answer'][:90]}")

    out = HERE / "results"
    out.mkdir(exist_ok=True)
    with open(out / f"{args.name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    def acc(t):
        sub = [r for r in rows if r["type"] == t]
        return round(100 * sum(r["correct"] for r in sub) / len(sub))
    in_doc = [r for r in rows if r["type"] != "not_in_doc"]
    summary = {
        "run": args.name, "model": args.model, "retrieval": args.retrieval, "chunk_words": args.chunk, "top_k": args.top_k,
        "accuracy_all_%": round(100 * sum(r["correct"] for r in rows) / len(rows)),
        "accuracy_easy_%": acc("easy"), "accuracy_hard_%": acc("hard"), "accuracy_not_in_doc_%": acc("not_in_doc"),
        "made_up_count": sum(r["made_up"] for r in rows),
        "made_up_rate_%": round(100 * sum(r["made_up"] for r in rows) / len(rows)),
        "right_page_found_%": round(100 * sum(1 for r in in_doc if r["page_hit"]) / len(in_doc)),
        "avg_seconds": round(statistics.mean(r["seconds"] for r in rows), 2),
        "peak_memory_mb": peak,
        "date": time.strftime("%Y-%m-%d %H:%M"),
    }
    (out / f"{args.name}_summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
