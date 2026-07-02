import os
import json
from datetime import datetime
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

claude = Anthropic()
CURRENT_DATE = datetime.now().strftime("%B %d, %Y")

CANDIDATE_PROFILE = """
Name: Justin Pierson
Location: San Diego, California (open to remote)
Experience: 10 years in product management

Key Roles:
- Digital Product Owner at Vail Resorts (2023-2025): Launched My Epic Gear,
  the company's first new line of business in over a decade. Led cross-functional
  teams, defined product strategy, managed roadmap for a B2C platform.
- Lead PM / Founding PM at SnapStyle (2022-2023): Built a B2C platform with
  AI-powered workflow automation using Make. First PM at an early stage startup.
- Founder & Lead Product Consultant at JPDigital (2018-2021): Consulting work
  across multiple clients, product strategy and execution.
- Content Product Owner at ClutchPoints (2015-2016): Content and product work
  for a sports media platform.

Current Skills Being Developed:
- Agentic AI development (Anthropic API, multi-agent systems)
- RAG pipelines, vector databases, prompt engineering
- Python, asyncio, Streamlit
- Tool use, orchestration, human-in-the-loop patterns
- Prompt caching, cost optimization

Strengths:
- Launching new products and lines of business from scratch
- B2C consumer product experience
- AI-powered workflow automation
- Cross-functional leadership
- Early stage startup experience

Preferences:
- Remote or San Diego based
- B2C or consumer-facing products preferred
- AI-adjacent or AI-native companies preferred
- Series A through public company
- Avoid: pure enterprise SaaS with no consumer element
"""


# --- SCORE JOB ---
def score_job(job):
    response = claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        system="""You are a career advisor scoring job fit for a candidate.

Score the job on these criteria (each 0-10):
1. Experience Match: Does their background match requirements?
2. Location Fit: Remote or San Diego?
3. Product Type Fit: B2C preferred?
4. AI Relevance: Is the role AI-adjacent or AI-native?
5. Company Stage Fit: Matches their startup/growth experience?
6. Growth Potential: Strong career growth opportunity?

Return JSON:
{
  "scores": {
    "experience_match": 0-10,
    "location_fit": 0-10,
    "product_type_fit": 0-10,
    "ai_relevance": 0-10,
    "company_stage_fit": 0-10,
    "growth_potential": 0-10
  },
  "overall_score": 0-10,
  "recommendation": "strong fit|good fit|possible fit|poor fit",
  "key_strengths": "why this is a good match",
  "key_concerns": "potential gaps or concerns",
  "apply": true|false
}

Return only valid JSON, nothing else.""",
        messages=[{
            "role": "user",
            "content": f"""Candidate Profile:
{CANDIDATE_PROFILE}

Job Listing:
{json.dumps(job, indent=2)}

Score this job for this candidate."""
        }]
    )

    try:
        text = response.content[0].text
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except json.JSONDecodeError:
        return {"overall_score": 5, "recommendation": "unknown", "apply": False}


# --- DRAFT COVER LETTER BULLETS ---
def draft_cover_letter_bullets(job, scoring):
    response = claude.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        system="""You are an expert career coach writing targeted cover letter bullets.

Write 4-5 punchy, specific bullet points that:
- Lead with a strong action verb
- Include specific metrics or outcomes where possible
- Directly address the job's key requirements
- Draw from the candidate's actual experience
- Sound natural and confident, not generic

Format as a bulleted list. No preamble or closing.""",
        messages=[{
            "role": "user",
            "content": f"""Candidate Profile:
{CANDIDATE_PROFILE}

Job:
{json.dumps(job, indent=2)}

Scoring notes:
Strengths: {scoring.get('key_strengths', '')}
Concerns to address: {scoring.get('key_concerns', '')}

Write targeted cover letter bullets."""
        }]
    )

    return response.content[0].text


# --- PROCESS JOBS ---
def process_jobs(jobs):
    scored_jobs = []

    for job in jobs:
        print(f"  Scoring: {job.get('title')} at {job.get('company')}")
        scoring = score_job(job)

        bullets = None
        if scoring.get("apply", False):
            print(f"  Drafting bullets for: {job.get('title')}")
            bullets = draft_cover_letter_bullets(job, scoring)

        scored_jobs.append({
            "job": job,
            "scoring": scoring,
            "cover_letter_bullets": bullets
        })

    scored_jobs.sort(
        key=lambda x: x["scoring"].get("overall_score", 0),
        reverse=True
    )

    return scored_jobs