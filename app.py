# app.py - Career Path Planner (Fully updated with History PDF)
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta, date
import matplotlib.pyplot as plt
from fpdf import FPDF
import os

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="Career Path Planner", page_icon="🎯", layout="wide")

# ------------------ DATA DIR ------------------
HISTORY_DIR = "history_pdfs"
if not os.path.exists(HISTORY_DIR):
    os.makedirs(HISTORY_DIR)

# ------------------ ROLE DB ------------------
ROLE_DB = {
    "Machine Learning Engineer": {
        "core": ["Python","Statistics","Linear Algebra","Machine Learning","Data Preprocessing","Model Evaluation","TensorFlow/PyTorch","Deployment"],
        "extra": ["MLOps","Feature Store","NLP","Computer Vision","Reinforcement Learning","Model Optimization"]
    },
    "Data Scientist": {
        "core": ["Python/R","EDA","Statistics","Machine Learning","Visualization","SQL"],
        "extra": ["Time Series","Big Data","Hypothesis Testing","AI Ethics","Data Storytelling"]
    },
    "Full Stack Developer": {
        "core": ["HTML/CSS/JS","React","Node.js","REST APIs","Database(SQL/NoSQL)"],
        "extra": ["Docker","CI/CD","TypeScript","GraphQL","Testing"]
    },
    "Cloud Engineer": {
        "core": ["Linux","Networking","Docker","Kubernetes","Terraform","Cloud Fundamentals"],
        "extra": ["Security","Serverless","Monitoring","DevOps"]
    },
    "Cybersecurity Analyst": {
        "core": ["Networking","Linux","Vulnerability Assessment","Secure Coding","PenTesting"],
        "extra": ["SIEM","Threat Intelligence","Forensics"]
    },
    "AI Engineer": {
        "core": ["Python","Machine Learning","Deep Learning","NLP","Computer Vision"],
        "extra": ["Reinforcement Learning","Model Optimization","Generative AI"]
    },
    "Blockchain Developer": {
        "core": ["Solidity","Ethereum","Smart Contracts","Python/JS","Cryptography"],
        "extra": ["Web3.js","Node.js","Security","DeFi Concepts"]
    }
}

ALL_SKILLS = sorted({s for r in ROLE_DB.values() for s in (r["core"] + r["extra"])})

# ------------------ SUBTOPICS DB ------------------
SUBTOPICS = {
    "Python": ["Syntax & Basics", "Data Structures", "Functions & OOP", "File I/O", "Libraries", "Testing"],
    "Statistics": ["Descriptive Stats", "Probability", "Distributions", "Hypothesis Testing"],
    "Linear Algebra": ["Vectors & Matrices", "Matrix Ops", "Eigenvalues", "SVD"],
    "Machine Learning": ["Supervised Learning", "Unsupervised Learning", "Feature Engineering", "Model Evaluation"],
    "Data Preprocessing": ["Cleaning", "Scaling/Normalization", "Encoding", "Imputation"],
    "Model Evaluation": ["Metrics", "Cross-validation", "Confusion Matrix", "ROC/AUC"],
    "TensorFlow/PyTorch": ["Tensors", "Autograd", "Model Building", "Training Loop", "Saving/Loading"],
    "Deployment": ["APIs", "Containers", "CI/CD", "Monitoring"],
    "NLP": ["Tokenization", "Word Embeddings", "Seq Models", "Transformers"],
    "Computer Vision": ["Image Ops", "CNNs", "Object Detection", "Segmentation"],
    "Python/R": ["Python Basics", "R Basics", "DataFrames", "Visualization"],
    "EDA": ["Summaries", "Visualization", "Outlier Detection", "Feature Relationships"],
    "Visualization": ["Matplotlib", "Seaborn", "Plotly", "Dashboards"],
    "SQL": ["SELECT/JOIN", "Aggregations", "Indexes", "Optimization"],
    "Time Series": ["Stationarity", "ARIMA", "Seasonality", "Forecasting"],
    "Big Data": ["Hadoop/Spark", "Distributed Storage", "ETL"],
    "HTML/CSS/JS": ["HTML Semantics", "CSS Layouts", "JS Basics", "DOM Manipulation"],
    "React": ["Components", "State/Props", "Hooks", "Routing"],
    "Node.js": ["Express Basics", "Routing", "Middleware", "Databases"],
    "Docker": ["Images", "Containers", "Docker Compose", "Volumes"],
    "Kubernetes": ["Pods", "Services", "Deployments", "ConfigMaps"],
    "Linux": ["Shell Basics", "Permissions", "Processes", "Networking"],
    "Networking": ["OSI Model", "TCP/IP", "Routing", "Firewalls"],
    "PenTesting": ["Recon", "Scanning", "Exploitation", "Reporting"],
    "Cryptography": ["Symmetric", "Asymmetric", "Hashing", "PKI"],
    "Solidity": ["Syntax", "Smart Contracts", "Security", "Testing"],
}

GENERIC_SUBTOPICS = ["Fundamentals", "Core Concepts", "Hands-on Practice", "Projects/Case Studies"]
# ------------------ HELPERS ------------------
def est_months(skill:str)->int:
    base={"python":2,"machine":4,"docker":1,"react":2,"sql":1,"linux":2}
    for k,v in base.items():
        if k in skill.lower(): return v
    return 2

def build_plan(role, known, intensity):
    hrs_month = {"Casual":20,"Focused":50,"Full-time":100}[intensity]
    data=[]
    for s in ROLE_DB[role]["core"] + ROLE_DB[role]["extra"]:
        know = s in known
        m = est_months(s)
        if know: m = max(1, int(m*0.5))
        h = float(m * hrs_month)
        data.append({"Skill": s, "Months": m, "Hours": h, "Priority": "High" if s in ROLE_DB[role]["core"] else "Medium", "Known": know})
    df = pd.DataFrame(data)
    df["Order"] = df["Priority"].map({"High":1,"Medium":2})
    return df.sort_values(["Order","Known","Hours"])

def compress_schedule(df, total_months, intensity):
    hrs_per_m = {"Casual":20,"Focused":50,"Full-time":100}[intensity]
    total = df["Hours"].sum()
    hpm = total / total_months if total_months>0 else total
    months=[]
    remain = df.copy().reset_index(drop=True)
    for m in range(1,total_months+1):
        cap=hpm
        items=[]
        for i,row in remain.iterrows():
            if row["Hours"]<=0: continue
            take = min(row["Hours"], cap)
            items.append((row["Skill"], int(take)))
            remain.at[i,"Hours"] = row["Hours"] - take
            cap -= take
            if cap<=0: break
        months.append({"Month":m,"Total":int(hpm - cap),"Items":items})
    hpw = hpm / 4.3 if hpm>0 else 0
    return months, hpw, total

def timetable(months, start):
    sched=[]
    cur=datetime.combine(start, datetime.min.time())
    for m in months:
        start_m, end_m = cur, cur + timedelta(days=30)
        sched.append({"Month": m["Month"], "Start": start_m, "End": end_m, "Skills": m["Items"], "Total": m["Total"]})
        cur = end_m
    return sched

def get_subtopics_for_skill(skill):
    if skill in SUBTOPICS:
        return SUBTOPICS[skill]
    for k in SUBTOPICS:
        if k.lower() in skill.lower() or skill.lower() in k.lower():
            return SUBTOPICS[k]
    return GENERIC_SUBTOPICS

# ------------------ SIDEBAR ------------------
st.sidebar.title("🎯 Planner Settings")
role = st.sidebar.selectbox("Select Role", list(ROLE_DB.keys()))
intensity = st.sidebar.radio("Intensity", ["Casual","Focused","Full-time"], index=1)
known = st.sidebar.multiselect("Already known skills", ALL_SKILLS, default=ROLE_DB[role]["core"][:2])
months = st.sidebar.slider("Plan duration (months)", 1, 12, 6)
start_date = st.sidebar.date_input("Start Date", date.today())

if st.sidebar.button("Generate Plan"):
    plan = build_plan(role, known, intensity)
    sched, hpw, total_hours = compress_schedule(plan, months, intensity)
    table = timetable(sched, start_date)
    st.session_state["plan"] = plan
    st.session_state["sched"] = sched
    st.session_state["table"] = table
    st.session_state["meta"] = {"role": role, "intensity": intensity, "months": months, "hpw": round(hpw,1), "start": str(start_date), "gen": str(datetime.now())}
    sub_progress = {}
    for s in plan["Skill"].tolist():
        subs = get_subtopics_for_skill(s)
        sub_progress[s] = {sub:0 for sub in subs}
    st.session_state["sub_progress"] = sub_progress
    st.session_state["checks"] = {s:False for s in plan["Skill"].tolist()}
    st.success("Plan Generated Successfully!")

if "plan" not in st.session_state:
    st.info("Configure settings in the sidebar and click **Generate Plan**.")
    st.stop()

plan, sched, table, meta = st.session_state["plan"], st.session_state["sched"], st.session_state["table"], st.session_state["meta"]
sub_progress, checks = st.session_state["sub_progress"], st.session_state["checks"]

# ------------------ HEADER ------------------
st.markdown(f"<h1 style='color:#eaf1fb'>Career Path Planner</h1><h4 style='color:#a0b9e0'>Smart Study Schedule • Checklists • Progress Analytics</h4>", unsafe_allow_html=True)

# ------------------ TABS ------------------
tab_dash, tab_plan, tab_check, tab_perf, tab_hist = st.tabs(
    ["🏠 Dashboard","📘 Study Plan","✅ Checklist & Progress","📊 Performance Analytics","🕘 History"]
)

# ------------------ DASHBOARD ------------------
with tab_dash:
    st.subheader("📍 Plan Overview")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Role", meta["role"])
    c2.metric("Duration (months)", meta["months"])
    c3.metric("Avg hrs/week", meta["hpw"])
    c4.metric("Intensity", meta["intensity"])
    st.write(f"**Start Date:** {meta['start']} | Generated: {meta['gen']}")
    table_df = plan.copy()
    table_df["Type"] = table_df["Priority"].apply(lambda x: "Core" if x=="High" else "Extra")
    st.markdown("### 🧭 Skill Roadmap")
    st.dataframe(table_df[["Skill","Type","Months","Hours","Known"]], use_container_width=True)
    fig, ax = plt.subplots(figsize=(4,4))
    counts = table_df.groupby(["Type","Known"]).size().unstack(fill_value=0)
    labels, sizes = [], []
    for t in ["Core","Extra"]:
        done_count = counts.loc[t, True] if (t in counts.index and True in counts.columns) else 0
        rem_count = counts.loc[t, False] if (t in counts.index and False in counts.columns) else 0
        labels.append(f"{t} Known")
        sizes.append(done_count)
        labels.append(f"{t} To Learn")
        sizes.append(rem_count)
    ax.pie(sizes, labels=labels, autopct="%1.0f%%", startangle=90)
    ax.set_title("Core vs Extra Skill Status")
    st.pyplot(fig)

# ------------------ STUDY PLAN ------------------
with tab_plan:
    st.subheader("📘 Month-by-Month Study Plan")
    for m in table:
        st.markdown(f"**Month {m['Month']}**  ({m['Start'].strftime('%Y-%m-%d')} → {m['End'].strftime('%Y-%m-%d')}) - Target: {m['Total']} hrs")
        dfm = pd.DataFrame(m["Skills"], columns=["Skill","Hours"])
        st.dataframe(dfm, use_container_width=True)
        fig, ax = plt.subplots(figsize=(3,3))
        vals = [h for _,h in m["Skills"]] if m["Skills"] else [1]
        labels = [s for s,_ in m["Skills"]] if m["Skills"] else [""]
        ax.pie(vals, labels=labels, autopct="%1.0f%%", startangle=90)
        ax.axis("equal")
        st.pyplot(fig)

# ------------------ CHECKLIST ------------------
with tab_check:
    st.subheader("✅ Learning Checklist")
    for s in plan["Skill"].tolist():
        st.session_state["checks"][s] = st.checkbox(s, value=st.session_state["checks"][s], key=f"chk-{s}")
        subs = get_subtopics_for_skill(s)
        with st.expander("Subtopics"):
            for sub in subs:
                st.session_state["sub_progress"][s][sub] = st.slider(f"{sub}", 0,100,value=st.session_state["sub_progress"][s][sub], key=f"{s}-{sub}")

# ------------------ PERFORMANCE ------------------
with tab_perf:
    st.subheader("📊 Progress & Analytics")
    skill_progress = {}
    for skill in plan["Skill"].tolist():
        subs = get_subtopics_for_skill(skill)
        total_hours_skill = float(plan.loc[plan["Skill"]==skill,"Hours"].iloc[0])
        submap = st.session_state.get("sub_progress", {}).get(skill, {s:0 for s in subs})
        weighted_sum = sum((submap.get(sub,0)/100.0)*(total_hours_skill/len(subs)) for sub in subs)
        overall_pct = round((weighted_sum / total_hours_skill)*100,1) if total_hours_skill>0 else 0
        skill_progress[skill] = {"percent": overall_pct, "subdetails": submap, "total_hours": total_hours_skill}
    done_vals = [1 if v else 0 for v in st.session_state["checks"].values()]
    dfp = pd.DataFrame({"Skill":list(st.session_state["checks"].keys()), "Done": done_vals})
    fig, ax = plt.subplots(figsize=(4,4))
    done = sum(done_vals)
    todo = len(done_vals)-done
    ax.pie([done,todo], labels=["Completed","Remaining"], autopct="%1.0f%%")
    ax.set_title("Overall Skill Completion")
    st.pyplot(fig)
    st.dataframe(dfp, use_container_width=True)
    st.markdown("### 🔬 Skill Progress Details")
    for skill, info in skill_progress.items():
        st.write(f"**{skill}** — {info['percent']}% complete (allocated {info['total_hours']:.1f} hrs)")
        st.progress(min(100,max(0,info['percent']))/100.0)
        sub_df = pd.DataFrame([{"Subtopic":s,"Progress (%)":p} for s,p in info["subdetails"].items()])
        st.dataframe(sub_df, use_container_width=True)
# ------------------ HISTORY (PDF) ------------------
with tab_hist:
    st.subheader("🕘 Save Study Plan as PDF")
    if st.button("Download PDF of Plan"):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", size=12)

        # Header
        pdf.set_font("Helvetica", size=14, style="B")
        header_text = f"Career Plan for {meta['role']}".replace("—", "-")
        pdf.cell(0, 10, header_text, ln=True)

        pdf.set_font("Helvetica", size=12)
        for info in [f"Generated: {meta['gen']}", f"Intensity: {meta['intensity']}", 
                     f"Duration: {meta['months']} months", f"Start Date: {meta['start']}"]:
            info = info.replace("—","-")
            pdf.cell(0, 8, info, ln=True)

        pdf.ln(5)
        # Month-wise schedule
        for m in table:
            month_line = f"Month {m['Month']} ({m['Start'].strftime('%Y-%m-%d')} -> {m['End'].strftime('%Y-%m-%d')}) - Target: {m['Total']} hrs"
            month_line = month_line.replace("—","-")
            pdf.cell(0, 7, month_line, ln=True)
            for skill,hours in m["Skills"]:
                line = f"  - {skill}: {hours} hrs"
                line = line.replace("—","-")
                pdf.cell(0, 6, line, ln=True)
            pdf.ln(2)

        # Skill -> Subtopics & progress
        pdf.ln(3)
        pdf.set_font("Helvetica", size=12, style="B")
        pdf.cell(0, 8, "Skill Breakdown & Subtopic Progress:", ln=True)
        pdf.set_font("Helvetica", size=11)
        for skill in plan["Skill"].tolist():
            total_hours_skill = float(plan.loc[plan["Skill"]==skill,"Hours"].iloc[0])
            subs = get_subtopics_for_skill(skill)
            skill_info = st.session_state.get("sub_progress", {}).get(skill, {})
            weighted_sum = sum((skill_info.get(sub,0)/100.0)*(total_hours_skill/len(subs)) for sub in subs)
            overall_pct = round((weighted_sum / total_hours_skill) * 100,1) if total_hours_skill>0 else 0.0
            skill_line = f"{skill} - {total_hours_skill:.1f} hrs total - Progress: {overall_pct}%"
            pdf.cell(0,7, skill_line, ln=True)
            for sub in subs:
                pct = skill_info.get(sub,0)
                line = f"    - {sub}: {total_hours_skill/len(subs):.1f} hrs - {pct}% complete"  # <-- replaced bullet with '-'
                pdf.cell(0,6,line,ln=True)
            pdf.ln(1)

        pdf.ln(3)
        pdf.set_font("Helvetica", size=12, style="B")
        pdf.cell(0,8,"Report Generated:", ln=True)
        pdf.set_font("Helvetica", size=11)
        pdf.cell(0,7, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), ln=True)

        fname = os.path.join(HISTORY_DIR, f"CareerPlan_{meta['role']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
        pdf.output(fname)

        st.success(f"PDF saved: {fname}")
        with open(fname,"rb") as f:
            st.download_button("📥 Download PDF", f, file_name=os.path.basename(fname), mime="application/pdf")




# ------------------ FOOTER ------------------
st.markdown("<br><hr><center>Developed by Anil & Team 2025</center>", unsafe_allow_html=True)
