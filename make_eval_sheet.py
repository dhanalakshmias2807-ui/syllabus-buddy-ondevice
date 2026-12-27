"""Build results/evaluation_sheet.xlsx: all 25 questions, both runs, before/after table, worst failures."""
import csv, json
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

HERE = Path(__file__).parent
R = HERE / "results"
runs = ["run1_bm25", "run2_hybrid"]
data = {n: list(csv.DictReader(open(R / f"{n}.csv", encoding="utf-8"))) for n in runs}
summ = {n: json.loads((R / f"{n}_summary.json").read_text()) for n in runs}
HEAD = Font(bold=True, color="FFFFFF"); FILL = PatternFill("solid", fgColor="1E3A2F")
GOOD = PatternFill("solid", fgColor="D9EAD3"); BAD = PatternFill("solid", fgColor="F4CCCC")
wrap = Alignment(wrap_text=True, vertical="top")

wb = Workbook()
ws = wb.active; ws.title = "Before vs after"
rows = [("Metric", "Run 1: keyword search (BM25)", "Run 2: keyword + meaning (hybrid)", "Change")]
def pct(k): return lambda s: s[k]
metrics = [
    ("Accuracy, all 25 (%)", "accuracy_all_%"), ("Accuracy, 10 easy (%)", "accuracy_easy_%"),
    ("Accuracy, 10 hard (%)", "accuracy_hard_%"), ("Said 'not found' for the 5 not-in-document questions (%)", "accuracy_not_in_doc_%"),
    ("Wrong or made-up answers (count of 25)", "made_up_count"), ("Right page found in top 4 passages (%)", "right_page_found_%"),
    ("Average response time (seconds)", "avg_seconds"), ("Peak memory: Ollama + Python (MB)", "peak_memory_mb"),
]
for label, k in metrics:
    a, b = summ[runs[0]][k], summ[runs[1]][k]
    rows.append((label, a, b, round(b - a, 2)))
rows += [(), ("Setup", "Qwen2.5 3B (Q4) via Ollama, 250-word passages, 50 overlap, top 4, temperature 0", "Same, plus nomic-embed-text embeddings merged with BM25 (reciprocal rank fusion)", "")]
rows += [("Laptop", "Intel Core i5-1334U, 16 GB RAM, no GPU used, Windows 11", "", "")]
rows += [("Scoring", "Keyword check against my expected answer, then I checked every answer by hand (see manual_note column)", "", "")]
for r in rows: ws.append(list(r))
for c in ws[1]: c.font, c.fill = HEAD, FILL
for col, w in zip("ABCD", (52, 40, 44, 10)): ws.column_dimensions[col].width = w
for row in ws.iter_rows(): 
    for c in row: c.alignment = wrap

for n in runs:
    s = wb.create_sheet(n)
    cols = ["id", "type", "question", "expected_answer", "answer", "correct", "made_up", "pages_retrieved", "pages_cited", "expected_pages", "page_hit", "seconds", "manual_note"]
    s.append(cols)
    for c in s[1]: c.font, c.fill = HEAD, FILL
    for r in data[n]:
        s.append([r.get(k, "") for k in cols])
        s.cell(s.max_row, 6).fill = GOOD if r["correct"] == "1" else BAD
    for col, w in zip("ABCDEFGHIJKLM", (4, 10, 45, 35, 60, 8, 8, 14, 10, 12, 8, 8, 35)): s.column_dimensions[col].width = w
    for row in s.iter_rows():
        for c in row: c.alignment = wrap

f = wb.create_sheet("3 worst failures")
f.append(["#", "Question", "What went wrong", "Why", "What I would fix next"])
for c in f[1]: c.font, c.fill = HEAD, FILL
fails = [
    (1, "Q12: What grade does a student get for 85 marks?", "Answered '91-100 AA/A+' (run 2) and 'BB/B' (run 1). The right answer is AB/A (81-90).",
     "The right page WAS found, but the grade table becomes one long line of numbers and letters when read as plain text, so the small model picked the wrong row.",
     "Read PDF tables as real rows (PyMuPDF find_tables) and store each row as 'marks 81-90 -> grade AB/A'."),
    (2, "Q11: How many credits does Semester V carry?", "Said 1.5 credits (that's only the internship). Correct: 22 credits.",
     "Search never brought back the Semester V table (page 26). It found the internship page instead, and the model treated that as the semester total.",
     "Make one passage per semester table with a 'Semester V' title, and add the course/section heading to every passage."),
    (3, "Q16: What datasets are used in the Applied AI lab?", "Run 2 answered about a different course (Data Analytics: web search, e-commerce). Run 1 was right.",
     "The meaning-based search pulled in a similar-sounding page (94) above the right one (106). Passages don't say which course they belong to, so the model mixed them up.",
     "Put the course name at the start of every passage, and give the model fewer, more relevant passages (re-rank top 8 down to 3)."),
]
for r in fails: f.append(list(r))
for col, w in zip("ABCDE", (4, 40, 45, 60, 55)): f.column_dimensions[col].width = w
for row in f.iter_rows():
    for c in row: c.alignment = wrap
wb.save(R / "evaluation_sheet.xlsx")
print("saved")
