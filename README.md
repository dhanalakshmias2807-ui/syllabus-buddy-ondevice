# Syllabus Buddy: an AI assistant that runs fully on your laptop

**Reducate.ai / Planto.ai internship, Assignment 1 (AI and Data Science Intern): Dhanalakshmi AS**

Ask questions about the **AICTE Model Curriculum for B.Tech CSE (AI & Data Science)**, a 157-page public PDF. Every answer shows the **PDF page** it came from.

- No paid API, no cloud model, no internet needed after setup.
- The model is **Qwen2.5 3B Instruct** (3 billion parameters, open source, Apache 2.0) running locally through Ollama.

```
Question ─► find the best 4 passages in the PDF ─► small local model writes the answer ─► answer + page numbers
            (keyword search, or keyword + meaning)    from those passages ONLY
```

## Run it in under 10 minutes

You need **Windows, macOS or Linux** with 8 GB+ RAM, Python 3.10+, and about 3 GB of free disk space.

1. **Install Ollama:** https://ollama.com/download (one installer, then it runs in the background).
2. **Get the models.** This is about 2.3 GB, the only download.
   ```
   ollama pull qwen2.5:3b
   ollama pull nomic-embed-text
   ```
3. **Get the code and the Python packages:**
   ```
   git clone https://github.com/dhanalakshmias2807-ui/syllabus-buddy-ondevice.git
   cd syllabus-buddy-ondevice
   pip install -r requirements.txt
   ```
4. **Ask a question:**
   ```
   python assistant.py "How many credits does Applied AI carry?"
   ```
   **Or open the simple web screen.** It runs on your own machine at localhost:
   ```
   streamlit run app.py
   ```

The PDF is already in `data/` (public, from [aicte.gov.in](https://aicte.gov.in/sites/default/files/CS%20(AIDS).pdf)).

## Extra: use your own PDF

In the web screen's left sidebar, **Upload your own PDF** (for example a college's rule book or exam notice). It is saved only in `data/uploads/` on your laptop (git-ignored) and read the same way; nothing goes to the internet. Remove the upload to go back to the AICTE curriculum. I tested it with another PDF: it answered a deadline question with the right page and said "not found" for something the PDF did not contain. Teacher tools need a syllabus PDF with "Course Code / Course Title" blocks.

## Extra: Teacher tools (added after the evaluation)

The web screen has a second tab, **👩‍🏫 Teacher tools**. A teacher picks one of the 46 courses in the curriculum and gets:

1. **Important topics**: the 8 to 10 topics that matter most, with one line on why.
2. **Teaching plan**: a 12-week blueprint (topics, teaching method, class activity) with a revision week.
3. **Question paper**: a 50-mark internal test (Part A 5 × 2, Part B any 4 of 5 × 10) plus a blueprint table (topic, marks, level).

The code finds each course's own syllabus block in the PDF (and its pages), and the model works **only from that text**. For the plan and the paper, the code (not the model) builds the tables and sets the marks, so the totals are always right. Each one takes about 45 to 60 seconds on my laptop. From the command line: `python teacher_tools.py paper Machine Learning` (or `topics` / `plan`).

These are **first drafts** for a teacher to check: I checked them by reading the outputs for a few courses, and they are not part of the 25-question score below.

## Results (Part B)

Tested on my laptop (Intel Core i5-1334U, 16 GB RAM, **no GPU**) with **25 test questions**: 10 easy, 10 hard, and 5 whose answer is **not** in the document. Every answer was checked by a keyword rule and then **by hand** (`eval/manual_review.csv`).

**The one change:** keyword search (BM25) → keyword **+ meaning** search (hybrid, with a local embedding model).

| | Run 1: keyword (BM25) | Run 2: hybrid | Change |
|---|---|---|---|
| **Accuracy, all 25** | 72% | **80%** | +8 pts |
| Easy (10) | 70% | **90%** | +20 pts |
| Hard (10) | 60% | 60% | same |
| Said "not found" for the 5 not-in-document questions | **100%** | **100%** | same |
| Wrong or made-up answers (of 25) | 7 | **5** | −2 |
| Right page found in top 4 passages | 85% | **90%** | +5 pts |
| Average response time | 39.8 s | **34.1 s** | −5.7 s |
| Peak memory (Ollama + Python) | **3.3 GB** | 4.2 GB | +0.8 GB (the embedding model) |

**Made-up answers:** the assistant **never** invented an answer for the 5 trick questions (fees, JEE cut-off, salary, seats, dates). Its wrong answers happen on in-document questions, mostly when it misreads a **table**.

**The 3 worst failures and what I'd fix** (details in `results/evaluation_sheet.xlsx`, sheet "3 worst failures"):

1. **Grade for 85 marks (Q12).** It found the right page but misread the grade table, because tables turn into one long line of text. *Fix: read tables as rows with PyMuPDF `find_tables`.*
2. **Semester V total credits (Q11).** Search never found the Semester V table. *Fix: one passage per semester table, with its heading attached.*
3. **Applied AI lab datasets (Q16).** Hybrid search pulled in a similar page from another course, so the answer mixed up courses (run 1 was right). *Fix: put the course name at the start of every passage, and re-rank.*

**Honest limits:** about 35 seconds per answer on a laptop CPU, which is fine for a demo but slow for many users. A laptop with a GPU, or a smaller model, would be faster. I scored only 25 questions, so each one is worth 4%.

Re-run it yourself: `python evaluate.py --name run1_bm25 --retrieval bm25` and `python evaluate.py --name run2_hybrid --retrieval hybrid` (about 15 min each on a CPU), then `python rescore.py run1_bm25 run2_hybrid` and `python make_eval_sheet.py`.

## What is in this repo

| File | What it does |
|---|---|
| `assistant.py` | The whole assistant: reads the PDF, splits it into passages, searches, asks the local model, returns the answer + pages |
| `app.py` | Simple Streamlit web screen: "Ask a question" (with "where this came from" boxes) and "Teacher tools" |
| `teacher_tools.py` | Finds each course's syllabus and makes important topics, a 12-week teaching plan and a question paper |
| `evaluate.py` | Runs the 25 test questions and measures accuracy, time, memory and made-up answers |
| `rescore.py`, `make_eval_sheet.py` | Apply my hand check and build `results/evaluation_sheet.xlsx` |
| `eval/questions.csv` | My 25 test questions (10 easy, 10 hard, 5 not in the document) with expected answers and pages |
| `results/` | The scored answers for each run (`*.csv`) and the summaries (`*_summary.json`) |
| `universities/` | Part C: scored list of 25 private universities (`university_scoring_sheet.xlsx`, method in its own README) |
| `submission/` | Notes on tools and time, the pitch outline and video talking points |

## How it works (simple version)

1. **Read:** PyMuPDF takes the text out of each PDF page.
2. **Split:** each page is cut into passages of about 250 words (50 words overlap), and each passage remembers its page number.
3. **Search:**
   - **v1, BM25:** classic keyword search, the same idea as a search engine.
   - **v2, hybrid:** BM25 plus meaning-based search with a small local embedding model (`nomic-embed-text`). The two rankings are merged with reciprocal rank fusion.
4. **Answer:** the best 4 passages go to Qwen2.5 3B with a strict rule:
   - "Use ONLY these passages, cite the page."
   - "If the answer is not here, say you could not find it."
   - Temperature 0, so the same question always gets the same answer.

## Why on-device AI matters

The syllabus is public, but the same assistant could run on a university's **private** documents (exam papers, student records, internal policies) or a company's code. Because the model runs on the laptop, **none of that text is sent to any outside server**.
