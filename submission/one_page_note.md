# One-page note: tools, time, and my week one

**Dhanalakshmi AS | AI and Data Science Intern | Reducate.ai / Planto.ai**

## Tools I used, and where

| Tool | Where I used it |
|---|---|
| **Ollama + Qwen2.5 3B Instruct** (open source, local) | The model that writes the answers and the teacher tools, all on my laptop |
| **nomic-embed-text** (open source, local) | Meaning-based search, used in run 2 |
| **Python, PyMuPDF, psutil, Streamlit** | Reading the PDF, measuring memory, the simple web screen |
| **Claude (AI assistant, by Anthropic)** | Helped me write and debug the code, set up the scoring scripts and plan the README. The book allows AI tools, and I can explain every line on a call. |
| **NIRF 2025 website (nirfindia.org)** | Public data for the university scoring (Part C) |
| **AICTE website** | The public 157-page curriculum PDF |

**What Claude drafted and I checked:** the 25 test questions (each checked against the PDF page), the feature weights for the university score, and the pitch outline. **What is only me:** both videos, the idea for the teacher tools and own-PDF upload, and the final decisions on what to submit.

## Time spent (about 6 hours of work on 27 Dec 2026)

| Part | Time |
|---|---|
| Setup (Ollama + models; slow download) | ~45 min |
| Part A: build the assistant + web screen | ~45 min |
| Part B: write 25 questions, 2 test runs (~15 min each), check every answer by hand | ~1 hr 15 min |
| Part C: NIRF data + scoring | ~40 min |
| Extras: teacher tools (topics, teaching plan, question paper) + upload your own PDF | ~45 min |
| README, notes, pitch prep | ~30 min |
| Recording the 2 videos (a few takes) | ~1 hr |

## What I would build in week one with you

1. **Day 1–2:** run the same assistant on **Planto's own product docs** and make a "Planto help bot" that works with no internet, as a demo for CTOs.
2. **Day 3:** grow the test set from 25 to 100 questions and make an automatic report, so every change is measured.
3. **Day 4:** fix the top failure, table questions, by reading PDF tables as rows (PyMuPDF `find_tables`) instead of plain text.
4. **Day 5:** package it as a one-click installer for a university laptop, with a short demo video for the Coding Pro sales team.
