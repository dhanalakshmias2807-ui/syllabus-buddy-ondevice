"""Teacher tools: for one course in the curriculum, make
  1. a list of important topics,
  2. a teaching plan (week-by-week blueprint),
  3. a question paper with a blueprint (marks per unit).
Everything is made on this laptop by the same small model, using ONLY that course's syllabus text.
The output is a first draft: a teacher should always check it before use.
"""
import json
import re
import time
import urllib.request

import pymupdf

from assistant import DEFAULT_PDF, OLLAMA

MAX_WORDS = 1100  # keeps the prompt inside the model's 4096-token window


def list_courses(pdf_path=DEFAULT_PDF):
    """Find every course block ("Course Code : X  Course Title : Y ...") and the pages it covers."""
    doc = pymupdf.open(pdf_path)
    words, pages = [], []          # all words of the PDF, and the page each word is on
    for i, page in enumerate(doc):
        for w in page.get_text().split():
            words.append(w)
            pages.append(i + 1)
    text = " ".join(words)
    # character offset -> word index, so we can map regex matches back to pages
    starts, pos = [], 0
    for w in words:
        starts.append(pos)
        pos += len(w) + 1

    def word_at(char_pos):
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= char_pos:
                lo = mid
            else:
                hi = mid - 1
        return lo

    marks = list(re.finditer(r"Course Code\s*:\s*(\S+)\s+Course Title\s*:\s*(.+?)\s+Number of Credits", text))
    courses, seen = [], set()
    for n, m in enumerate(marks):
        end = marks[n + 1].start() if n + 1 < len(marks) else len(text)
        block = text[m.start():end].split("*****")[0]
        title = m.group(2).strip()
        block_words = block.split()
        # skip placeholders (Open Elective, Project, Internship) that have no real syllabus
        if len(title) > 90 or "Elective" in title or title in seen or len(block_words) < 150:
            continue
        seen.add(title)
        used = block_words[:MAX_WORDS]
        w0 = word_at(m.start())
        courses.append({
            "code": m.group(1),
            "title": title,
            "pages": sorted(set(pages[w0:w0 + len(used)])),
            "text": " ".join(used),
        })
    return courses


TASKS = {
    "Important topics": (
        "List the 8 to 10 most important topics a student must study in this course, in order of importance. "
        "For each topic write one short line on why it is important. "
        "Use ONLY topics written in the syllabus below. Do not add topics that are not in it."
    ),
    "Teaching plan": (
        "Make a 12-week teaching plan for this course. Cover every topic in the syllabus, simple topics first, "
        "putting 2 or 3 related topics in one week when needed. Week 12 is revision. "
        "Vary the teaching method (lecture, demo, worked examples, lab/coding, group activity, case study) "
        "and the activity (quiz, assignment, mini project, presentation, class test). "
        "Use ONLY topics from the syllabus below.\n"
        "Write EXACTLY 12 lines and nothing else, one per week, in this form:\n"
        "Week 1: <topics> | <teaching method> | <class activity or assessment>\n"
        "Example line (for a different course): Week 3: Stacks and queues | Lecture + coding demo | Quiz on stack operations"
    ),
    "Question paper": (
        "Write 10 exam questions for a 50-mark internal test on this course, covering different topics.\n"
        "Questions 1-5 are short 2-mark questions. Questions 6-10 are long 10-mark questions.\n"
        "Use different levels: Remember, Understand, Apply, Analyse.\n"
        "Every question must come ONLY from topics in the syllabus below.\n"
        "Write EXACTLY 10 numbered lines and nothing else. Each line is: number, the full question, "
        "then the topic and level in square brackets. Example of ONE line (for a different course):\n"
        "1. Define a stack and list two of its operations. [Topic: Stacks | Level: Remember]\n"
        "Now write the 10 real questions for THIS course."
    ),
}


def format_question_paper(course, raw):
    """Turn the model's 10 question lines into a proper paper plus a blueprint table.
    Marks are set by the code (not the model), so the totals are always right."""
    qs = []
    for line in raw.splitlines():
        # the [Topic: .. | Level: ..] tag may come before or after the question
        num = re.match(r"\s*\**(\d+)[.)]\**\s*", line)
        tag = re.search(r"\[\s*Topic:\s*(.+?)\s*\|\s*Level:\s*(.+?)\s*\]", line)
        if num and tag:
            q = (line[num.end():tag.start()] + " " + line[tag.end():]).strip(" *[]-")
            qs.append({"q": q, "topic": tag.group(1).strip(), "level": tag.group(2).strip()})
    if len(qs) < 10 or any(len(q["q"]) < 12 or "<" in q["q"] for q in qs[:10]):
        return raw  # model did not follow the format: show what it wrote
    qs = qs[:10]
    out = [f"## {course['code']} {course['title']}: Internal Test",
           "**Time:** 2 hours  ·  **Maximum marks:** 50", "",
           "### Part A: answer ALL questions (5 × 2 = 10 marks)"]
    out += [f"{i + 1}. {q['q']}" for i, q in enumerate(qs[:5])]
    out += ["", "### Part B: answer ANY FOUR questions (4 × 10 = 40 marks)"]
    out += [f"{i + 6}. {q['q']}" for i, q in enumerate(qs[5:])]
    out += ["", "### Question paper blueprint", "| Q | Topic from syllabus | Marks | Level |", "|---|---|---|---|"]
    out += [f"| {i + 1} | {q['topic']} | {2 if i < 5 else 10} | {q['level']} |" for i, q in enumerate(qs)]
    return "\n".join(out)


def format_teaching_plan(course, raw):
    """Turn the model's 'Week N: topics | method | activity' lines into a clean 12-week table."""
    weeks = {}
    for line in raw.splitlines():
        m = re.match(r"\W*Week\s*(\d+)\W*\s*(.+?)\s*\|\s*(.+?)\s*\|\s*(.+?)\s*$", line, re.I)
        if m and 1 <= int(m.group(1)) <= 12 and "<" not in m.group(2):
            weeks.setdefault(int(m.group(1)), [s.strip(" *|") for s in m.groups()[1:]])
    if len(weeks) < 10:
        return raw  # model did not follow the format: show what it wrote
    out = [f"## {course['code']} {course['title']}: 12-week teaching plan", "",
           "| Week | Topics to teach | Teaching method | Class activity or assessment |", "|---|---|---|---|"]
    out += [f"| {w} | {' | '.join(weeks[w])} |" for w in sorted(weeks)]
    return "\n".join(out)


def format_output(course, task, raw):
    if task == "Question paper":
        return format_question_paper(course, raw)
    if task == "Teaching plan":
        return format_teaching_plan(course, raw)
    return raw


def generate(course, task, model="qwen2.5:3b", stream=False):
    """Make one teacher tool output for one course. With stream=True, yields text pieces as they are written."""
    system = ("You are a helpful assistant for college teachers in India. "
              "You work only from the official AICTE course syllabus that is given to you. "
              "Write clearly and simply.")
    user = (f"Course: {course['code']} {course['title']}\n\n"
            f"Official syllabus (AICTE model curriculum, PDF pages {', '.join(map(str, course['pages']))}):\n"
            f"{course['text']}\n\nTask: {TASKS[task]}")
    payload = {
        "model": model, "stream": stream,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "options": {"temperature": 0.3, "num_ctx": 4096, "num_predict": 900},
    }
    req = urllib.request.Request(OLLAMA + "/api/chat", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    if not stream:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read())["message"]["content"].strip()

    def pieces():
        with urllib.request.urlopen(req, timeout=600) as r:
            for line in r:
                if line.strip():
                    part = json.loads(line)
                    yield part.get("message", {}).get("content", "")
    return pieces()


if __name__ == "__main__":
    import sys
    courses = list_courses()
    print(f"{len(courses)} courses found")
    name = " ".join(sys.argv[2:]) or "Machine Learning"
    task = {"topics": "Important topics", "plan": "Teaching plan", "paper": "Question paper"}.get(
        sys.argv[1] if len(sys.argv) > 1 else "topics", "Important topics")
    course = next(c for c in courses if name.lower() in c["title"].lower())
    t0 = time.perf_counter()
    print(f"\n{task} for {course['code']} {course['title']} (pages {course['pages']})\n")
    out = generate(course, task)
    print(format_output(course, task, out))
    print(f"\n({time.perf_counter() - t0:.0f} s)")
