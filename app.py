"""Simple web screen for the assistant. Run:  streamlit run app.py   (everything stays on this laptop)"""
import streamlit as st

from assistant import Assistant

st.set_page_config(page_title="Syllabus Buddy (on-device)", page_icon="📘")
st.title("📘 Syllabus Buddy")
st.caption("Ask anything about the AICTE B.Tech AI & Data Science model curriculum. "
           "Runs fully on this laptop: no internet, no cloud AI.")

retrieval = st.sidebar.radio("Search method", ["hybrid", "bm25"], help="hybrid = keywords + meaning; bm25 = keywords only")


@st.cache_resource
def get_bot(r):
    return Assistant(retrieval=r)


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
