"""Re-score saved runs with the current rules in eval/questions.csv (no model needed).
Usage: python rescore.py run1_bm25 run2_hybrid"""
import csv, json, sys
from pathlib import Path
from evaluate import keyword_ok

HERE = Path(__file__).parent
rules = {q["id"]: q for q in csv.DictReader(open(HERE / "eval" / "questions.csv", encoding="utf-8"))}
# my own hand check overrides the keyword check where it was wrong
manual = {(m["run"], m["id"]): m for m in csv.DictReader(open(HERE / "eval" / "manual_review.csv", encoding="utf-8"))}
for name in sys.argv[1:]:
    path = HERE / "results" / f"{name}.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    for r in rows:
        refused = "could not find" in r["answer"].lower()
        if r["type"] == "not_in_doc":
            ok = refused
        else:
            ok = (not refused) and keyword_ok(r["answer"], rules[r["id"]]["must_include"])
        r["manual_note"] = ""
        if (name, r["id"]) in manual:
            ok = bool(int(manual[(name, r["id"])]["correct"]))
            r["manual_note"] = manual[(name, r["id"])]["note"]
        r["correct"], r["made_up"] = int(ok), int(not ok and not refused)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    sp = HERE / "results" / f"{name}_summary.json"
    s = json.loads(sp.read_text())
    acc = lambda t: round(100 * sum(int(r["correct"]) for r in rows if r["type"] == t) / sum(1 for r in rows if r["type"] == t))
    s.update({"accuracy_all_%": round(100 * sum(int(r["correct"]) for r in rows) / len(rows)),
              "accuracy_easy_%": acc("easy"), "accuracy_hard_%": acc("hard"), "accuracy_not_in_doc_%": acc("not_in_doc"),
              "made_up_count": sum(int(r["made_up"]) for r in rows),
              "made_up_rate_%": round(100 * sum(int(r["made_up"]) for r in rows) / len(rows))})
    sp.write_text(json.dumps(s, indent=2))
    print(name, {k: s[k] for k in ("accuracy_all_%", "accuracy_easy_%", "accuracy_hard_%", "made_up_count")})
