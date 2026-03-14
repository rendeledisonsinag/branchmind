# ── BRANCHMIND DASHBOARD ────────────────────────────────────
# app.py — Evolt-inspired UI

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from groq import Groq

# ── PAGE CONFIG ─────────────────────────────────────────────
st.set_page_config(
    page_title="BranchMind — Branch Health Dashboard",
    page_icon="🏋️",
    layout="wide"
)

# ── CUSTOM CSS ───────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Exo+2:wght@300;400;600;700;800&family=DM+Mono:wght@300;400&display=swap');

    * { font-family: 'Exo 2', sans-serif !important; }

    .stApp { background-color: #060d14; color: #e0f0f8; }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #091520 0%, #060d14 100%);
        border-right: 1px solid #0d3a4a;
    }

    [data-testid="stMetric"] {
        background: linear-gradient(135deg, #0a1e2e 0%, #0d2538 100%);
        border: 1px solid #0d3a4a;
        border-top: 2px solid #00c8c8;
        border-radius: 6px;
        padding: 14px 18px;
    }
    [data-testid="stMetricLabel"] { color: #4a8fa8 !important; font-size: 11px !important; letter-spacing: 0.1em; text-transform: uppercase; }
    [data-testid="stMetricValue"] { color: #00e5e5 !important; font-size: 22px !important; font-weight: 700 !important; }
    [data-testid="stMetricDelta"] { font-size: 11px !important; color: #4a8fa8 !important; }

    h1 { color: #00e5e5 !important; font-size: 1.8rem !important; font-weight: 800 !important; letter-spacing: 0.05em; text-transform: uppercase; }
    h2 { color: #e0f0f8 !important; }
    h3 { color: #00c8c8 !important; font-size: 0.95rem !important; font-weight: 600 !important; letter-spacing: 0.08em; text-transform: uppercase; }

    [data-testid="stSidebar"] h2 { color: #00e5e5 !important; }
    [data-testid="stSidebar"] p  { color: #4a8fa8 !important; font-size: 12px; }
    [data-testid="stRadio"] label { color: #4a8fa8 !important; font-size: 13px; }
    [data-testid="stRadio"] label:hover { color: #00e5e5 !important; }

    [data-testid="stMultiSelect"] span[data-baseweb="tag"] {
        background-color: rgba(0,200,200,0.15) !important;
        color: #00e5e5 !important;
        border: 1px solid rgba(0,200,200,0.3) !important;
    }

    [data-testid="stAlert"] {
        background: linear-gradient(135deg, #061820 0%, #091e2a 100%) !important;
        border: 1px solid #0d3a4a !important;
        border-left: 3px solid #00c8c8 !important;
        border-radius: 6px !important;
        color: #7ac8d8 !important;
        font-size: 13px !important;
    }

    .stSpinner > div { border-top-color: #00c8c8 !important; }
    hr { border-color: #0d3a4a !important; }
    [data-testid="stDataFrame"] { border: 1px solid #0d3a4a !important; border-radius: 6px; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    ::-webkit-scrollbar { width: 4px; }
    ::-webkit-scrollbar-track { background: #060d14; }
    ::-webkit-scrollbar-thumb { background: #0d3a4a; border-radius: 2px; }
</style>
""", unsafe_allow_html=True)

# ── GROQ CLIENT ──────────────────────────────────────────────
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

def get_ai_insight(pillar_name, metrics_summary):
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a gym branch analytics assistant. Be concise and actionable."},
            {"role": "user", "content": f"For the {pillar_name} pillar of a gym branch with these metrics: {metrics_summary}. Give ONE key insight (1 sentence) and ONE specific recommendation (1 sentence). Format as: 💡 Insight: ... | 🎯 Recommendation: ..."}
        ],
        max_tokens=150
    )
    return response.choices[0].message.content

# ── SCORING FUNCTIONS ────────────────────────────────────────
def compute_pillar_scores(df):
    age_range = df['age'].max() - df['age'].min()
    age_score = min((age_range / 42) * 100, 100)
    gender_ratio = df['gender'].value_counts(normalize=True)
    gender_score = 100 - (abs(gender_ratio.max() - 0.5) * 200)
    membership_counts = df['membership_type'].value_counts(normalize=True) * 100
    premium_pct = membership_counts.get('Premium', 0)
    membership_score = min((premium_pct / 30) * 100, 100)
    p1_score = (age_score * 0.30) + (gender_score * 0.30) + (membership_score * 0.40)

    avg_visits = df['visit_per_week'].mean()
    visit_score = min((avg_visits / 3) * 100, 100)
    avg_days = df['days_per_week'].apply(lambda x: len(x.split(', '))).mean()
    days_score = min((avg_days / 3) * 100, 100)
    avg_time = df['avg_time_in_gym'].mean()
    time_score = min((avg_time / 60) * 100, 100)
    group_rate = df['attends_group_lesson'].mean() * 100
    group_score = min((group_rate / 50) * 100, 100)
    p2_score = (visit_score * 0.30) + (days_score * 0.25) + (time_score * 0.25) + (group_score * 0.20)

    pt_rate = df['has_pt'].mean() * 100
    pt_score = min((pt_rate / 40) * 100, 100)
    trainer_counts = df[df['trainer_name'].notna()]['trainer_name'].value_counts()
    if len(trainer_counts) > 1:
        utilization_score = 100 - (trainer_counts.std() / trainer_counts.mean() * 100)
        utilization_score = max(min(utilization_score, 100), 0)
    else:
        utilization_score = 50
    p3_score = (pt_score * 0.60) + (utilization_score * 0.40)

    active_rate = (df['churn_status'] == 'active').mean() * 100
    active_score = min(active_rate, 100)
    at_risk_rate = (df['churn_status'] == 'at_risk').mean() * 100
    atrisk_score = max(100 - (at_risk_rate * 2), 0)
    consistency_score = min((df['days_per_week'].apply(lambda x: len(x.split(', '))).mean() / 3) * 100, 100)
    p4_score = (active_score * 0.40) + (atrisk_score * 0.40) + (consistency_score * 0.20)

    return {
        'p1': round(p1_score, 1),
        'p2': round(p2_score, 1),
        'p3': round(p3_score, 1),
        'p4': round(p4_score, 1),
    }

def compute_bhi(df):
    scores = compute_pillar_scores(df)
    bhi = (scores['p1'] * 0.20) + (scores['p2'] * 0.30) + (scores['p3'] * 0.20) + (scores['p4'] * 0.30)
    scores['bhi'] = round(bhi, 1)
    return scores

def score_label(score):
    if score >= 75:   return "OPTIMAL"
    elif score >= 50: return "MODERATE"
    else:             return "CRITICAL"

def score_color(score):
    if score >= 75:   return "#00e5e5"
    elif score >= 50: return "#f0a500"
    else:             return "#ff4444"

def score_emoji(score):
    if score >= 75:   return "🟢"
    elif score >= 50: return "🟡"
    else:             return "🔴"

# ── LOAD DATA ────────────────────────────────────────────────
@st.cache_data
def load_data():
    df = pd.read_csv('gym_membership.csv')
    df = df.rename(columns={
        'id'                   : 'member_id',
        'Age'                  : 'age',
        'abonoment_type'       : 'membership_type',
        'visit_per_week'       : 'visit_per_week',
        'days_per_week'        : 'days_per_week',
        'attend_group_lesson'  : 'attends_group_lesson',
        'avg_time_in_gym'      : 'avg_time_in_gym',
        'personal_training'    : 'has_pt',
        'name_personal_trainer': 'trainer_name',
        'gender'               : 'gender',
    })
    def label_churn(row):
        if row['visit_per_week'] == 0: return 'churned'
        elif row['visit_per_week'] <= 1 and row['avg_time_in_gym'] < 30: return 'at_risk'
        else: return 'active'
    df['churn_status'] = df.apply(label_churn, axis=1)
    return df

df = load_data()

# ── CHART DEFAULTS ───────────────────────────────────────────
CHART_BG = dict(
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(6,13,20,0.8)',
    font_color='#4a8fa8',
    font_size=11,
    margin=dict(t=40, b=20, l=20, r=20),
)
CYAN  = '#00e5e5'
TEAL  = '#00c8c8'
NAVY  = '#0a1e2e'
AMBER = '#f0a500'
RED   = '#ff4444'
MUTED = '#4a8fa8'

# ── HELPERS ──────────────────────────────────────────────────
def section_header(text):
    st.markdown(f"<div style='font-size:10px;letter-spacing:0.2em;color:{MUTED};text-transform:uppercase;margin:20px 0 10px;border-bottom:1px solid #0d3a4a;padding-bottom:6px;'>{text}</div>", unsafe_allow_html=True)

def pillar_badge(label, score):
    color = score_color(score)
    st.markdown(f"""
    <div style='background:linear-gradient(135deg,{NAVY} 0%,#0d2538 100%);
                border:1px solid #0d3a4a;border-left:3px solid {color};
                border-radius:6px;padding:14px 20px;margin:12px 0;
                display:flex;align-items:center;justify-content:space-between;'>
        <div>
            <div style='font-size:10px;letter-spacing:0.15em;color:{MUTED};text-transform:uppercase;'>{label}</div>
            <div style='font-size:24px;font-weight:800;color:{color};margin-top:2px;'>{score} / 100</div>
        </div>
        <div style='font-size:13px;color:{color};font-weight:700;letter-spacing:0.1em;'>{score_emoji(score)} {score_label(score)}</div>
    </div>
    """, unsafe_allow_html=True)

# ── SIDEBAR ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style='padding:16px 0 8px;'>
        <div style='font-size:10px;letter-spacing:0.25em;color:{MUTED};text-transform:uppercase;margin-bottom:4px;'>AI-Powered</div>
        <div style='font-size:22px;font-weight:800;color:{CYAN};letter-spacing:0.1em;'>BRANCHMIND</div>
        <div style='font-size:11px;color:{MUTED};margin-top:2px;'>Branch Health Dashboard</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")
    st.markdown(f"<div style='font-size:10px;letter-spacing:0.2em;color:{MUTED};text-transform:uppercase;margin-bottom:8px;'>Filter Members</div>", unsafe_allow_html=True)
    membership_filter = st.multiselect(
        "", options=df['membership_type'].unique().tolist(),
        default=df['membership_type'].unique().tolist(),
        label_visibility="collapsed"
    )
    st.markdown("---")
    st.markdown(f"<div style='font-size:10px;letter-spacing:0.2em;color:{MUTED};text-transform:uppercase;margin-bottom:8px;'>Navigate</div>", unsafe_allow_html=True)
    page = st.radio("", [
        "🏆 BHI Overview",
        "👥 Member Profile",
        "📅 Attendance & Engagement",
        "💪 PT Engagement",
        "🔄 Retention & Churn"
    ], label_visibility="collapsed")
    st.markdown("---")
    st.markdown(f"<div style='font-size:10px;color:{MUTED};line-height:2;'>MBAN626 · Mapúa University<br>Data: Kaggle Gym Dataset<br>AI: Groq · llama-3.1-8b</div>", unsafe_allow_html=True)

# ── FILTERED DATA ────────────────────────────────────────────
dff = df[df['membership_type'].isin(membership_filter)]


# ════════════════════════════════════════════════════════════
# PAGE: BHI OVERVIEW
# ════════════════════════════════════════════════════════════
if page == "🏆 BHI Overview":
    scores = compute_bhi(dff)
    color  = score_color(scores['bhi'])

    st.title("BRANCH HEALTH INDEX")
    st.markdown(f"<div style='color:{MUTED};font-size:13px;margin-top:-12px;margin-bottom:16px;'>{len(dff)} members · {', '.join(membership_filter)}</div>", unsafe_allow_html=True)
    st.markdown("---")

    col_gauge, col_status = st.columns([1.3, 1])
    with col_gauge:
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=scores['bhi'],
            number={'suffix': " / 100", 'font': {'size': 52, 'color': color, 'family': 'Exo 2'}},
            title={'text': "OVERALL BRANCH HEALTH", 'font': {'size': 12, 'color': MUTED, 'family': 'Exo 2'}},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': '#0d3a4a', 'tickfont': {'color': MUTED, 'size': 10}},
                'bar': {'color': color, 'thickness': 0.25},
                'bgcolor': '#0a1e2e',
                'borderwidth': 1,
                'bordercolor': '#0d3a4a',
                'steps': [
                    {'range': [0,  49],  'color': 'rgba(255,68,68,0.12)'},
                    {'range': [50, 74],  'color': 'rgba(240,165,0,0.12)'},
                    {'range': [75, 100], 'color': 'rgba(0,229,229,0.12)'},
                ],
                'threshold': {'line': {'color': color, 'width': 3}, 'thickness': 0.8, 'value': scores['bhi']}
            }
        ))
        fig_gauge.update_layout(height=300, **CHART_BG)
        st.plotly_chart(fig_gauge, use_container_width=True)

    with col_status:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style='background:linear-gradient(135deg,{NAVY},#0d2538);border:1px solid #0d3a4a;
                    border-left:4px solid {color};border-radius:8px;padding:24px;margin-bottom:12px;'>
            <div style='font-size:10px;letter-spacing:0.2em;color:{MUTED};text-transform:uppercase;margin-bottom:8px;'>Branch Status</div>
            <div style='font-size:36px;font-weight:800;color:{color};letter-spacing:0.05em;'>{score_label(scores['bhi'])}</div>
            <div style='font-size:13px;color:{MUTED};margin-top:6px;'>BHI Score: <span style='color:{color};font-weight:700;'>{scores['bhi']}</span> out of 100</div>
        </div>
        <div style='background:{NAVY};border:1px solid #0d3a4a;border-radius:8px;padding:18px 20px;'>
            <div style='font-size:10px;letter-spacing:0.2em;color:{MUTED};text-transform:uppercase;margin-bottom:10px;'>Score Guide</div>
            <div style='font-size:12px;color:{MUTED};line-height:2.2;'>
                <span style='color:{CYAN};'>●</span> 75–100 &nbsp; OPTIMAL<br>
                <span style='color:{AMBER};'>●</span> 50–74 &nbsp; MODERATE<br>
                <span style='color:{RED};'>●</span> 0–49 &nbsp;&nbsp; CRITICAL
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    section_header("Pillar Breakdown")
    c1, c2, c3, c4 = st.columns(4)
    for col, key, label in zip([c1,c2,c3,c4], ['p1','p2','p3','p4'],
        ['👥 Member Profile','📅 Attendance','💪 PT Engagement','🔄 Retention']):
        col.metric(label, f"{scores[key]}", f"{score_emoji(scores[key])} {score_label(scores[key])}")

    st.markdown("<br>", unsafe_allow_html=True)
    pillar_df = pd.DataFrame({
        'Pillar': ['Member Profile','Attendance & Engagement','PT Engagement','Retention & Churn'],
        'Score':  [scores['p1'], scores['p2'], scores['p3'], scores['p4']],
        'Weight': ['20%','30%','20%','30%'],
    })
    fig_bar = px.bar(pillar_df, x='Score', y='Pillar', orientation='h',
                     color='Score', color_continuous_scale=[[0,RED],[0.5,AMBER],[1,CYAN]],
                     range_x=[0,100], text='Score', hover_data=['Weight'])
    fig_bar.update_traces(textposition='outside', textfont_color=MUTED, textfont_size=11)
    fig_bar.update_layout(height=240, coloraxis_showscale=False,
                          xaxis=dict(gridcolor='#0d3a4a', title='Score (0–100)'),
                          yaxis=dict(gridcolor='#0d3a4a', title=''), **CHART_BG)
    st.plotly_chart(fig_bar, use_container_width=True)


# ════════════════════════════════════════════════════════════
# PAGE: MEMBER PROFILE
# ════════════════════════════════════════════════════════════
elif page == "👥 Member Profile":
    scores = compute_bhi(dff)
    st.title("MEMBER PROFILE")
    st.markdown(f"<div style='color:{MUTED};font-size:13px;margin-top:-12px;margin-bottom:16px;'>{len(dff)} members</div>", unsafe_allow_html=True)
    st.markdown("---")

    fig_age = px.histogram(dff, x='age', nbins=20, title='AGE DISTRIBUTION',
                           color_discrete_sequence=[CYAN])
    fig_age.update_layout(xaxis=dict(title='Age', gridcolor='#0d3a4a'),
                          yaxis=dict(title='Count', gridcolor='#0d3a4a'), **CHART_BG)
    st.plotly_chart(fig_age, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        fig_gender = px.pie(dff, names='gender', title='GENDER SPLIT',
                            color_discrete_sequence=[CYAN, '#0066aa', '#a78bfa'])
        fig_gender.update_traces(textinfo='percent+label', textfont_color='white',
                                  marker=dict(line=dict(color='#060d14', width=2)))
        fig_gender.update_layout(**CHART_BG)
        st.plotly_chart(fig_gender, use_container_width=True)
    with col2:
        mem_counts = dff['membership_type'].value_counts().reset_index()
        fig_mem = px.bar(mem_counts, x='membership_type', y='count', title='MEMBERSHIP TYPE',
                         color='membership_type', color_discrete_sequence=[CYAN, '#0066aa', AMBER])
        fig_mem.update_layout(xaxis=dict(title='Type', gridcolor='#0d3a4a'),
                               yaxis=dict(title='Count', gridcolor='#0d3a4a'),
                               showlegend=False, **CHART_BG)
        st.plotly_chart(fig_mem, use_container_width=True)

    st.markdown("---")
    pillar_badge("PILLAR 1 — MEMBER PROFILE", scores['p1'])
    metrics = f"avg age {dff['age'].mean():.0f}, gender ratio {dff['gender'].value_counts(normalize=True).to_dict()}, premium members {(dff['membership_type']=='Premium').mean()*100:.1f}%"
    with st.spinner("Generating AI insight..."):
        insight = get_ai_insight("Member Profile", metrics)
    st.success(insight)


# ════════════════════════════════════════════════════════════
# PAGE: ATTENDANCE & ENGAGEMENT
# ════════════════════════════════════════════════════════════
elif page == "📅 Attendance & Engagement":
    scores = compute_bhi(dff)
    st.title("ATTENDANCE & ENGAGEMENT")
    st.markdown(f"<div style='color:{MUTED};font-size:13px;margin-top:-12px;margin-bottom:16px;'>{len(dff)} members</div>", unsafe_allow_html=True)
    st.markdown("---")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg Visits / Week", f"{dff['visit_per_week'].mean():.1f}")
    c2.metric("Avg Days / Week",   f"{dff['days_per_week'].apply(lambda x: len(x.split(', '))).mean():.1f}")
    c3.metric("Avg Time in Gym",   f"{dff['avg_time_in_gym'].mean():.0f} mins")
    c4.metric("Group Lesson Rate", f"{dff['attends_group_lesson'].mean()*100:.1f}%")

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        fig_visits = px.histogram(dff, x='visit_per_week', title='VISIT FREQUENCY',
                                  color_discrete_sequence=[CYAN])
        fig_visits.update_layout(xaxis=dict(title='Visits per Week', gridcolor='#0d3a4a'),
                                  yaxis=dict(title='Count', gridcolor='#0d3a4a'), **CHART_BG)
        st.plotly_chart(fig_visits, use_container_width=True)
    with col2:
        fig_time = px.histogram(dff, x='avg_time_in_gym', title='TIME IN GYM',
                                color_discrete_sequence=[AMBER])
        fig_time.update_layout(xaxis=dict(title='Minutes', gridcolor='#0d3a4a'),
                                yaxis=dict(title='Count', gridcolor='#0d3a4a'), **CHART_BG)
        st.plotly_chart(fig_time, use_container_width=True)

    st.markdown("---")
    pillar_badge("PILLAR 2 — ATTENDANCE & ENGAGEMENT", scores['p2'])
    metrics = f"avg visits/week {dff['visit_per_week'].mean():.1f}, avg time in gym {dff['avg_time_in_gym'].mean():.0f} mins, group lesson rate {dff['attends_group_lesson'].mean()*100:.1f}%"
    with st.spinner("Generating AI insight..."):
        insight = get_ai_insight("Attendance & Engagement", metrics)
    st.success(insight)


# ════════════════════════════════════════════════════════════
# PAGE: PT ENGAGEMENT
# ════════════════════════════════════════════════════════════
elif page == "💪 PT Engagement":
    scores = compute_bhi(dff)
    st.title("PT ENGAGEMENT")
    st.markdown(f"<div style='color:{MUTED};font-size:13px;margin-top:-12px;margin-bottom:16px;'>{len(dff)} members</div>", unsafe_allow_html=True)
    st.markdown("---")

    pt_rate    = dff['has_pt'].mean() * 100
    no_pt_rate = 100 - pt_rate
    c1, c2 = st.columns(2)
    c1.metric("PT Penetration Rate", f"{pt_rate:.1f}%")
    c2.metric("Members Without PT",  f"{no_pt_rate:.1f}%")

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        pt_counts = dff['has_pt'].value_counts().reset_index()
        pt_counts['has_pt'] = pt_counts['has_pt'].map({1:'Has PT', 0:'No PT'})
        fig_pt = px.pie(pt_counts, names='has_pt', values='count', title='PT USAGE',
                        color_discrete_sequence=[CYAN, '#0d3a4a'])
        fig_pt.update_traces(textinfo='percent+label', textfont_color='white',
                              marker=dict(line=dict(color='#060d14', width=2)))
        fig_pt.update_layout(**CHART_BG)
        st.plotly_chart(fig_pt, use_container_width=True)
    with col2:
        trainer_load = dff[dff['trainer_name'].notna()]['trainer_name'].value_counts().reset_index()
        fig_trainer = px.bar(trainer_load, x='trainer_name', y='count', title='TRAINER WORKLOAD',
                             color_discrete_sequence=[TEAL])
        fig_trainer.update_layout(xaxis=dict(title='Trainer', gridcolor='#0d3a4a'),
                                   yaxis=dict(title='Members', gridcolor='#0d3a4a'), **CHART_BG)
        st.plotly_chart(fig_trainer, use_container_width=True)

    st.markdown("---")
    pillar_badge("PILLAR 3 — PT ENGAGEMENT", scores['p3'])
    metrics = f"PT penetration rate {pt_rate:.1f}%, members without PT {no_pt_rate:.1f}%"
    with st.spinner("Generating AI insight..."):
        insight = get_ai_insight("PT Engagement", metrics)
    st.success(insight)


# ════════════════════════════════════════════════════════════
# PAGE: RETENTION & CHURN
# ════════════════════════════════════════════════════════════
elif page == "🔄 Retention & Churn":
    scores = compute_bhi(dff)
    st.title("RETENTION & CHURN")
    st.markdown(f"<div style='color:{MUTED};font-size:13px;margin-top:-12px;margin-bottom:16px;'>{len(dff)} members</div>", unsafe_allow_html=True)
    st.markdown("---")

    active  = (dff['churn_status'] == 'active').mean()  * 100
    at_risk = (dff['churn_status'] == 'at_risk').mean() * 100
    churned = (dff['churn_status'] == 'churned').mean() * 100

    c1, c2, c3 = st.columns(3)
    c1.metric("🟢 Active Members",  f"{active:.1f}%")
    c2.metric("🟡 At-Risk Members", f"{at_risk:.1f}%")
    c3.metric("🔴 Churned Members", f"{churned:.1f}%")

    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        churn_counts = dff['churn_status'].value_counts().reset_index()
        fig_churn = px.pie(churn_counts, names='churn_status', values='count', title='CHURN STATUS',
                           color='churn_status',
                           color_discrete_map={'active': CYAN, 'at_risk': AMBER, 'churned': RED})
        fig_churn.update_traces(textinfo='percent+label', textfont_color='white',
                                 marker=dict(line=dict(color='#060d14', width=2)))
        fig_churn.update_layout(**CHART_BG)
        st.plotly_chart(fig_churn, use_container_width=True)
    with col2:
        fig_box = px.box(dff, x='churn_status', y='visit_per_week', title='VISITS BY CHURN STATUS',
                         color='churn_status',
                         color_discrete_map={'active': CYAN, 'at_risk': AMBER, 'churned': RED})
        fig_box.update_layout(xaxis=dict(title='Status', gridcolor='#0d3a4a'),
                               yaxis=dict(title='Visits/Week', gridcolor='#0d3a4a'),
                               showlegend=False, **CHART_BG)
        st.plotly_chart(fig_box, use_container_width=True)

    section_header("⚠️ At-Risk Member List")
    at_risk_df = dff[dff['churn_status'] == 'at_risk'][
        ['member_id', 'age', 'membership_type', 'visit_per_week', 'avg_time_in_gym']
    ].reset_index(drop=True)
    st.dataframe(at_risk_df, use_container_width=True)

    st.markdown("---")
    pillar_badge("PILLAR 4 — RETENTION & CHURN", scores['p4'])
    metrics = f"active {active:.1f}%, at-risk {at_risk:.1f}%, churned {churned:.1f}%"
    with st.spinner("Generating AI insight..."):
        insight = get_ai_insight("Retention & Churn", metrics)
    st.success(insight)