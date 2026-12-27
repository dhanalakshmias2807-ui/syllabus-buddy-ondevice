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

## Results (Part B)

RESULTS_PLACEHOLDER

## What is in this repo

| File | What it does |
|---|---|
| `assistant.py` | The whole assistant: reads the PDF, splits it into passages, searches, asks the local model, returns the answer + pages |
| `app.py` | Simple Streamlit web screen with "where this came from" boxes |
| `evaluate.py` | Runs the 25 test questions and measures accuracy, time, memory and made-up answers |
| `eval/questions.csv` | My 25 test questions (10 easy, 10 hard, 5 not in the document) with expected answers and pages |
| `results/` | The scored answers for each run (`*.csv`) and the summaries (`*_summary.json`) |
| `universities/` | Part C: scored list of 25 private universities (see its own README) |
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
