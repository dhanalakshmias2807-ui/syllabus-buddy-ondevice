"""Simple web screen for the assistant. Run:  streamlit run app.py   (everything stays on this laptop)"""
import streamlit as st

from assistant import Assistant
from teacher_tools import TASKS, format_output, generate, list_courses

st.set_page_config(page_title="Syllabus Buddy (on-device)", page_icon="📘")
st.title("📘 Syllabus Buddy")
st.caption("For the AICTE B.Tech AI & Data Science model curriculum. "
           "Runs fully on this laptop: no internet, no cloud AI.")

retrieval = st.sidebar.radio("Search method (Ask tab)", ["hybrid", "bm25"],
                             help="hybrid = keywords + meaning; bm25 = keywords only")


@st.cache_resource
def get_bot(r):
    return Assistant(retrieval=r)


@st.cache_resource
def get_courses():
    return list_courses()


ask_tab, teacher_tab = st.tabs(["💬 Ask a question", "👩‍🏫 Teacher tools"])

with ask_tab:
    bot = get_bot(retrieval)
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
    st.write("Pick a course and what you need. It is made **only from that course's official syllabus**.")
    courses = get_courses()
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
