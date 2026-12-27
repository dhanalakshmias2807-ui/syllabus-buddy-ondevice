"""Simple web screen for the assistant. Run:  streamlit run app.py   (everything stays on this laptop)"""
import hashlib
from pathlib import Path

import streamlit as st

from assistant import DEFAULT_PDF, Assistant
from teacher_tools import TASKS, format_output, generate, list_courses

UPLOADS = Path(__file__).parent / "data" / "uploads"   # uploaded PDFs stay on this laptop (git-ignored)

st.set_page_config(page_title="Syllabus Buddy (on-device)", page_icon="📘")
st.title("📘 Syllabus Buddy")

# ---- Which document? The AICTE curriculum, or your own PDF ----
st.sidebar.header("📄 Document")
upload = st.sidebar.file_uploader("Upload your own PDF (optional)", type="pdf",
                                  help="The file is saved only on this laptop. Nothing is sent to the internet.")
if upload:
    UPLOADS.mkdir(parents=True, exist_ok=True)
    data = upload.getvalue()
    pdf_path = UPLOADS / f"{hashlib.md5(data).hexdigest()[:10]}_{Path(upload.name).name}"
    if not pdf_path.exists():
        pdf_path.write_bytes(data)
    doc_name = Path(upload.name).stem
else:
    pdf_path, doc_name = DEFAULT_PDF, None

st.caption(f"Now reading: **{doc_name or 'AICTE B.Tech AI & Data Science model curriculum'}**. "
           "Runs fully on this laptop: no internet, no cloud AI.")
retrieval = st.sidebar.radio("Search method (Ask tab)", ["hybrid", "bm25"],
                             help="hybrid = keywords + meaning; bm25 = keywords only")


@st.cache_resource(show_spinner="Reading the document on this laptop (the first time takes a minute)...")
def get_bot(path, r, name):
    return Assistant(pdf=path, retrieval=r, doc_name=name)


@st.cache_resource
def get_courses(path):
    return list_courses(path)


ask_tab, teacher_tab = st.tabs(["💬 Ask a question", "👩‍🏫 Teacher tools"])

with ask_tab:
    bot = get_bot(str(pdf_path), retrieval, doc_name)
    q = st.text_input("Your question", placeholder="e.g. How many credits does Applied AI carry?")
    if q:
        with st.spinner("Thinking on this laptop..."):
            res = bot.ask(q)
        st.markdown(f"### Answer\n{res['answer']}")
        st.caption(f"⏱ {res['seconds']} s   ·   pages used: {', '.join(map(str, res['pages_cited'] or res['pages_retrieved']))}")
        st.markdown("#### Where this came from")
        for p in res["passages"]:
            with st.expander(f"PDF page {p['page']}"):
                st.write(p["text"])

with teacher_tab:
    courses = get_courses(str(pdf_path))
    if not courses:
        st.info("Teacher tools work on curriculum/syllabus PDFs that list courses as "
                "'Course Code : ... Course Title : ...' (like the AICTE model curriculum). "
                "No such courses were found in this document. Remove your upload to use the AICTE curriculum.")
    else:
        st.write("Pick a course and what you need. It is made **only from that course's official syllabus**.")
        names = [f"{c['title']} ({c['code']})" for c in courses]
        pick = st.selectbox("Course", names, index=next((i for i, n in enumerate(names) if n.startswith("Machine Learning")), 0))
        course = courses[names.index(pick)]
        task = st.radio("What do you need?", list(TASKS), horizontal=True)
        st.caption(f"Syllabus used: PDF pages {', '.join(map(str, course['pages']))}")
        if st.button("✨ Make it", type="primary"):
            if task == "Important topics":
                result = st.write_stream(generate(course, task, stream=True))
            else:
                with st.spinner(f"Writing the {task.lower()} on this laptop (about 1 minute)..."):
                    result = format_output(course, task, generate(course, task))
                st.markdown(result)
            st.download_button("⬇ Download as text", result, file_name=f"{course['title']} - {task}.md")
            st.info("This is a first draft made by a small AI model. Please check it before using it in class.")
        with st.expander("See the syllabus text used"):
            st.write(course["text"])
