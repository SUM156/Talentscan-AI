"""
main.py
=======
The Streamlit web app — the visual front-end people actually click around in.
Run with:  streamlit run src/main.py

The page is split into TABS, each one a self-contained mini-app:
  1. Parse Resume   -> upload + view + save a resume
  2. Browse Resumes  -> see everything saved in the database
  3. Job Matching    -> paste a job description, rank saved resumes against it
  4. Analytics       -> charts and stats across the whole resume database
  5. Webhooks        -> register URLs to get notified about events
"""

import streamlit as st

from src.parser import ResumeParser
from src.matcher import JobMatcher
from src.database import DatabaseService
from src.export import ExportService
from src.analytics import AnalyticsEngine
from src.webhooks import webhook_service, SUPPORTED_EVENTS

st.set_page_config(page_title="TalentScan AI", page_icon="🧠", layout="wide")

# Create ONE instance of each service and reuse them across the whole page
parser = ResumeParser()
matcher = JobMatcher()
db = DatabaseService()
exporter = ExportService()
analytics = AnalyticsEngine(db)

st.title("🧠 TalentScan AI — Resume Parser & Candidate Matcher")

tab_parse, tab_browse, tab_match, tab_analytics, tab_webhooks = st.tabs(
    ["📄 Parse Resume", "📂 Browse Resumes", "🎯 Job Matching", "📊 Analytics", "🔗 Webhooks"]
)

# ===========================================================================
# TAB 1: PARSE RESUME
# ===========================================================================
with tab_parse:
    uploaded = st.file_uploader("Upload a resume", type=["pdf", "docx", "txt"])

    if uploaded:
        with st.spinner("Parsing..."):
            try:
                result = parser.parse_resume(uploaded, uploaded.name)
            except Exception as e:
                st.error(f"Failed to parse: {e}")
                result = None

        if result:
            col1, col2 = st.columns(2)

            with col1:
                st.subheader("Contact Info")
                st.write(f"**Name:** {result['name']}")
                st.write(f"**Email:** {result['email']}")
                st.write(f"**Phone:** {result['phone']}")

                st.subheader("Skills")
                for category, skills in result["skills_categorized"].items():
                    st.write(f"**{category}:** {', '.join(skills)}")

            with col2:
                st.subheader("Experience")
                for exp in result["experience"]:
                    st.write(f"- {exp.get('raw', '')}")

                st.subheader("Education")
                st.json(result["education"])

            if st.button("💾 Save to database"):
                saved = dict(result)
                saved.pop("raw_text", None)
                resume_id = db.save_resume(saved)
                webhook_service.trigger("resume_parsed", {"id": resume_id, "name": saved["name"]})
                st.success(f"Saved with ID {resume_id}")

            st.download_button(
                "Export as JSON",
                data=exporter.to_json({k: v for k, v in result.items() if k != "raw_text"}),
                file_name=f"{result['name']}_parsed.json",
            )

# ===========================================================================
# TAB 2: BROWSE RESUMES
# ===========================================================================
with tab_browse:
    resumes = db.get_resumes(limit=100)
    if not resumes:
        st.info("No resumes saved yet. Parse and save one from the first tab.")
    else:
        for r in resumes:
            with st.expander(f"{r['name']} ({r['email']})"):
                st.write(f"**Skills:** {', '.join(r['skills'])}")
                st.write(f"**Parsed at:** {r['parsed_at']}")
                if st.button("Delete", key=f"del_{r['id']}"):
                    db.delete_resume(r["id"])
                    st.rerun()

# ===========================================================================
# TAB 3: JOB MATCHING
# ===========================================================================
with tab_match:
    job_desc = st.text_area("Paste a job description")
    if job_desc:
        resumes = db.get_resumes(limit=200)
        ranked = matcher.rank_resumes(resumes, job_desc)
        for r in ranked:
            st.write(f"**{r['name']}** — Match: {r['match']['match_score']}%")
            st.write(f"Matched: {', '.join(r['match']['matched_skills']) or '—'}")
            st.write(f"Missing: {', '.join(r['match']['missing_skills']) or '—'}")
            st.divider()

# ===========================================================================
# TAB 4: ANALYTICS
# ===========================================================================
with tab_analytics:
    metrics = analytics.get_dashboard_metrics()

    col1, col2 = st.columns(2)
    col1.metric("Total Resumes", metrics["total_resumes"])
    col2.metric("Unique Skills", metrics["total_unique_skills"])

    if metrics["top_skills"]:
        st.subheader("Top Skills")
        st.bar_chart({s["skill"]: s["count"] for s in metrics["top_skills"]})

    if metrics["timeline"]:
        st.subheader("Resumes Parsed Over Time")
        st.line_chart({t["month"]: t["count"] for t in metrics["timeline"]})

    talent_pool = analytics.get_talent_pool_summary()
    if talent_pool["total_candidates"]:
        st.subheader("Education Breakdown")
        st.bar_chart(talent_pool["education_breakdown"])

# ===========================================================================
# TAB 5: WEBHOOKS
# ===========================================================================
with tab_webhooks:
    st.write("Register a URL to be automatically notified when something happens (e.g. a new resume is parsed).")
    event = st.selectbox("Event type", sorted(SUPPORTED_EVENTS))
    url = st.text_input("Webhook URL (e.g. https://your-server.com/webhook)")
    if st.button("Register Webhook"):
        if url:
            webhook_service.register(event, url)
            st.success(f"Registered for '{event}' events.")
        else:
            st.warning("Please enter a URL first.")
