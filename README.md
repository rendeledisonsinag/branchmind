═══════════════════════════════════════════════════════════════
 BRANCHMIND — Branch Health Intelligence Dashboard
 MBAN626 · AI and Data Analytics Strategy
═══════════════════════════════════════════════════════════════

OVERVIEW
────────
BranchMind is an AI-powered Branch Health Intelligence Dashboard
that monitors and evaluates gym branch performance using a
composite scoring model called the Branch Health Index (BHI).

Built as a subject prototype for MBAN626, this dashboard
demonstrates how descriptive analytics and AI-generated insights
can support data-driven decision-making in fitness branch
management.

BRANCH HEALTH INDEX (BHI)
──────────────────────────
The BHI is a weighted composite score (0–100) across 4 pillars:

  Pillar 1 · Member Profile          (Weight: 20%)
  Pillar 2 · Attendance & Engagement (Weight: 30%)
  Pillar 3 · PT Engagement           (Weight: 20%)
  Pillar 4 · Retention & Churn       (Weight: 30%)

Score Guide:
  75–100 → OPTIMAL
  50–74  → MODERATE
  0–49   → CRITICAL

DASHBOARD PAGES
───────────────
  🏆 BHI Overview          — Gauge chart, pillar scores, bar chart
  👥 Member Profile        — Age, gender, membership distribution
  📅 Attendance            — Visit frequency, time in gym
  💪 PT Engagement         — PT usage rate, trainer workload
  🔄 Retention & Churn     — Churn status, at-risk member table

Each page includes an AI-generated insight and recommendation
powered by Groq API (llama-3.1-8b-instant).

DATASET
───────
Kaggle Gym Membership Dataset
  · 1,000 members · 17 columns
  · Source: kaggle.com/datasets/ka66ledata/gym-membership-dataset
  · Note: Generic dataset used for prototype demonstration.
    Full capstone will use real Anytime Fitness San Pedro data.

TECH STACK
──────────
  · Python 3.11
  · Streamlit       — Dashboard framework
  · Plotly          — Interactive visualizations
  · Pandas / NumPy  — Data processing
  · Groq API        — AI insight generation (llama-3.1-8b-instant)

HOW TO RUN LOCALLY
──────────────────
1. Clone the repository
   git clone https://github.com/YOUR_USERNAME/branchmind.git
   cd branchmind

2. Install dependencies
   pip install -r requirements.txt

3. Add your Groq API key
   Create .streamlit/secrets.toml and add:
   GROQ_API_KEY = "your-groq-api-key-here"

4. Run the app
   streamlit run app.py

5. Open browser at localhost:8501

REQUIREMENTS
────────────
  streamlit
  pandas
  numpy
  plotly
  groq

LIVE DEMO
─────────
  https://YOUR_USERNAME-branchmind-app-xxxxx.streamlit.app

PROJECT CONTEXT
───────────────
This dashboard is a subject prototype built for MBAN626
(AI and Data Analytics Strategy) under the supervision of
Dr. Ramachandra C. Torres at Mapúa University.

It serves as the descriptive analytics foundation for a
larger capstone research project titled:

  "From Lead to Loyal: An AI-Powered Branch Health Intelligence
   Framework for Member Lifecycle Management at Anytime Fitness
   San Pedro"

The full capstone will extend this prototype with predictive
(ML) and prescriptive (Agentic AI) analytics layers using
real operational data from Anytime Fitness San Pedro, Laguna.

AUTHOR
──────
  Rendel Edison Sinag
  MAN · Mapúa University
  MBAN626 · March 2026

═══════════════════════════════════════════════════════════════
