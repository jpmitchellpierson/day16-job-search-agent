import streamlit as st
import json
from agent import process_jobs

st.set_page_config(
    page_title="PM Job Search Agent",
    page_icon="💼",
    layout="wide"
)

st.title("💼 PM Job Search Agent")
st.caption("Paste in job listings, get scored matches and cover letter bullets instantly.")

st.divider()

# --- Job Input ---
st.subheader("📋 Add Jobs to Evaluate")
st.write("Paste job details below — one job per entry. Include title, company, location, and description.")

# Default example jobs
default_jobs = json.dumps([
    {
        "title": "Senior Product Manager",
        "company": "Acme AI",
        "location": "Remote",
        "product_type": "B2C",
        "company_stage": "Series B",
        "ai_related": True,
        "key_requirements": [
            "5+ years PM experience",
            "Experience with AI/ML products",
            "B2C consumer product background",
            "Strong data analysis skills"
        ],
        "description_summary": "Leading PM for our consumer AI assistant product. Will own the full product roadmap and work closely with engineering and design."
    },
    {
        "title": "Product Manager, Growth",
        "company": "TechCorp",
        "location": "San Diego, CA",
        "product_type": "B2B2C",
        "company_stage": "public",
        "ai_related": False,
        "key_requirements": [
            "3+ years PM experience",
            "Growth and experimentation background",
            "SQL and data analysis",
            "Consumer product experience"
        ],
        "description_summary": "PM role focused on user acquisition and retention for our consumer-facing platform. Will run A/B tests and own growth metrics."
    }
], indent=2)

jobs_input = st.text_area(
    "Job Listings (JSON format)",
    value=default_jobs,
    height=300
)

st.caption("You can edit the JSON directly or replace it entirely with jobs you've found on LinkedIn, Indeed, etc.")

col1, col2 = st.columns([1, 3])
with col1:
    run_btn = st.button("🚀 Score These Jobs", type="primary", use_container_width=True)

if run_btn:
    try:
        jobs = json.loads(jobs_input)

        if not isinstance(jobs, list):
            jobs = [jobs]

        st.divider()

        with st.spinner(f"Scoring {len(jobs)} jobs and drafting cover letter bullets..."):
            scored_jobs = process_jobs(jobs)

        # Summary
        total = len(scored_jobs)
        strong = sum(1 for j in scored_jobs if j["scoring"].get("overall_score", 0) >= 8)
        good = sum(1 for j in scored_jobs if 6 <= j["scoring"].get("overall_score", 0) < 8)
        apply_count = sum(1 for j in scored_jobs if j["scoring"].get("apply", False))

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Evaluated", total)
        col2.metric("Strong Matches", strong)
        col3.metric("Good Matches", good)
        col4.metric("Recommended to Apply", apply_count)

        st.divider()
        st.subheader("📊 Ranked Results")

        rec_colors = {
            "strong fit": "🟢",
            "good fit": "🟡",
            "possible fit": "🟠",
            "poor fit": "🔴"
        }

        for i, item in enumerate(scored_jobs):
            job = item["job"]
            scoring = item["scoring"]
            bullets = item.get("cover_letter_bullets")

            score = scoring.get("overall_score", 0)
            rec = scoring.get("recommendation", "unknown")
            rec_emoji = rec_colors.get(rec, "⚪")

            with st.expander(
                f"{rec_emoji} #{i+1} — {job.get('title')} at {job.get('company')} | Score: {score}/10",
                expanded=(i < 2)
            ):
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**📋 Job Details**")
                    st.write(f"**Title:** {job.get('title', 'N/A')}")
                    st.write(f"**Company:** {job.get('company', 'N/A')}")
                    st.write(f"**Location:** {job.get('location', 'N/A')}")
                    st.write(f"**Type:** {job.get('product_type', 'N/A')} | Stage: {job.get('company_stage', 'N/A')}")
                    st.write(f"**AI Related:** {'Yes' if job.get('ai_related') else 'No'}")
                    st.write(f"\n**Summary:** {job.get('description_summary', 'N/A')}")

                with col2:
                    st.write("**📊 Fit Scores**")
                    scores = scoring.get("scores", {})
                    for criterion, s in scores.items():
                        color = "🟢" if s >= 7 else "🟡" if s >= 5 else "🔴"
                        st.write(f"{color} **{criterion.replace('_', ' ').title()}:** {s}/10")

                    st.write(f"\n**Overall: {score}/10 — {rec.upper()}**")
                    st.write(f"\n✅ **Strengths:** {scoring.get('key_strengths', 'N/A')}")
                    st.write(f"\n⚠️ **Concerns:** {scoring.get('key_concerns', 'N/A')}")

                if bullets:
                    st.divider()
                    st.write("**✍️ Cover Letter Bullets**")
                    st.write(bullets)

    except json.JSONDecodeError:
        st.error("Invalid JSON. Please check the format and try again.")