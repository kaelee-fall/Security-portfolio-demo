"""Interactive demo for two security portfolio projects.

1. GRC risk assessment and control mapping (fictional company: Northwind Cloud Analytics)
2. AWS account hardening simulator (NO real AWS calls: everything is simulated)
"""

from datetime import datetime, timezone

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Security Portfolio Demo", page_icon="🛡️", layout="wide")

# ---------------------------------------------------------------------------
# Data (matches the GitHub project files)
# ---------------------------------------------------------------------------
RISKS = [
    ("R1", "Phishing leads to employee credential compromise", 4, 4,
     "Phishing-resistant MFA, awareness training, email filtering"),
    ("R2", "Excessive or stale access (ex-employee accounts)", 4, 3,
     "Automated offboarding, quarterly access reviews, least privilege"),
    ("R3", "Misconfigured cloud storage exposes customer data", 3, 5,
     "Block public access by default, config monitoring, peer review"),
    ("R4", "Unpatched vulnerabilities in production", 3, 4,
     "Vulnerability scanning, patch SLAs, tracked remediation"),
    ("R5", "Ransomware on corporate endpoints", 2, 5,
     "EDR, backups, least privilege, patching"),
    ("R6", "Third-party vendor or subprocessor breach", 3, 4,
     "Vendor risk reviews, questionnaires, contract clauses"),
    ("R7", "Insufficient logging delays breach detection", 3, 4,
     "Centralize logs, enable CloudTrail, alerting, 12-month retention"),
    ("R8", "Lost or stolen unencrypted laptop", 3, 3,
     "Full-disk encryption, MDM, remote wipe"),
    ("R9", "Backups fail or cannot be restored", 2, 5,
     "Automated backups, quarterly restore tests"),
    ("R10", "Insider misuse of customer data", 2, 4,
     "Role-based access, audit logging, background checks"),
]

CONTROLS = [
    (1, "Security roles and leadership oversight defined", "GV.RR, GV.OC", "CC1.2, CC1.3", "Partial", "Medium"),
    (2, "Annual risk assessment performed", "GV.RM, ID.RA", "CC3.2, CC3.3", "Partial", "High"),
    (3, "Asset inventory (systems, data, SaaS)", "ID.AM", "CC6.1", "Partial", "Medium"),
    (4, "MFA enforced for all users and admins", "PR.AA", "CC6.1", "Partial", "High"),
    (5, "Joiner/mover/leaver process", "PR.AA", "CC6.2", "Partial", "High"),
    (6, "Least-privilege, role-based access", "PR.AA", "CC6.3", "Partial", "High"),
    (7, "Quarterly user access reviews", "PR.AA", "CC6.2, CC6.3", "Not implemented", "High"),
    (8, "Security awareness and phishing training", "PR.AT", "CC1.4, CC2.2", "Partial", "Medium"),
    (9, "Encryption at rest and in transit", "PR.DS", "CC6.1, CC6.7", "Implemented", "Low"),
    (10, "Full-disk encryption and MDM on laptops", "PR.DS, PR.PS", "CC6.7", "Partial", "Medium"),
    (11, "Vulnerability scanning and patch SLAs", "ID.RA, PR.PS", "CC7.1", "Not implemented", "High"),
    (12, "Change management with peer review", "PR.PS", "CC8.1", "Implemented", "Low"),
    (13, "Centralized logging and alerting", "DE.CM, DE.AE", "CC7.2", "Not implemented", "High"),
    (14, "Documented and tested incident response plan", "RS.MA, RS.CO", "CC7.3, CC7.4", "Not implemented", "High"),
    (15, "Backups and tested recovery", "PR.IR, RC.RP", "A1.2, A1.3", "Partial", "Medium"),
    (16, "Third-party / vendor risk management", "GV.SC", "CC9.2", "Not implemented", "Medium"),
]

CSF_FUNCTIONS = {
    "GV": "Govern", "ID": "Identify", "PR": "Protect",
    "DE": "Detect", "RS": "Respond", "RC": "Recover",
}
STATUS_SCORE = {"Implemented": 1.0, "Partial": 0.5, "Not implemented": 0.0}


def rating(score: int) -> str:
    if score >= 20:
        return "Critical"
    if score >= 12:
        return "High"
    if score >= 6:
        return "Medium"
    return "Low"


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
st.sidebar.title("🛡️ Security Portfolio Demo")
page = st.sidebar.radio(
    "Choose a demo",
    ["Project 1: GRC Risk Dashboard", "Project 1: Control Gap Explorer", "Project 2: AWS Hardening Simulator"],
)
st.sidebar.caption(
    "Northwind Cloud Analytics is a fictional company. The AWS demo is a "
    "simulation and makes no real AWS calls."
)

# ---------------------------------------------------------------------------
# Page 1: GRC risk dashboard
# ---------------------------------------------------------------------------
if page == "Project 1: GRC Risk Dashboard":
    st.title("GRC Risk Dashboard")
    st.write(
        "Edit **Likelihood** and **Impact** in the table (1-5) and tick **Apply treatment** "
        "to see how planned controls lower risk. Everything updates live."
    )

    base = pd.DataFrame(
        RISKS, columns=["ID", "Risk", "Likelihood", "Impact", "Planned treatment"]
    )
    base["Apply treatment"] = False

    edited = st.data_editor(
        base,
        hide_index=True,
        width="stretch",
        disabled=["ID", "Risk", "Planned treatment"],
        column_config={
            "Likelihood": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
            "Impact": st.column_config.NumberColumn(min_value=1, max_value=5, step=1),
            "Apply treatment": st.column_config.CheckboxColumn(
                help="Assumes the treatment lowers likelihood by 2 (minimum 1)"
            ),
        },
        key="risk_editor",
    )

    df = edited.copy()
    df["Inherent score"] = df["Likelihood"] * df["Impact"]
    df["Inherent rating"] = df["Inherent score"].apply(rating)
    df["Residual likelihood"] = df.apply(
        lambda r: max(1, r["Likelihood"] - 2) if r["Apply treatment"] else r["Likelihood"], axis=1
    )
    df["Residual score"] = df["Residual likelihood"] * df["Impact"]
    df["Residual rating"] = df["Residual score"].apply(rating)

    c1, c2, c3, c4 = st.columns(4)
    high_before = int(df["Inherent rating"].isin(["High", "Critical"]).sum())
    high_after = int(df["Residual rating"].isin(["High", "Critical"]).sum())
    c1.metric("High/Critical risks (before)", high_before)
    c2.metric("High/Critical risks (after)", high_after, delta=high_after - high_before,
              delta_color="inverse")
    c3.metric("Total risk score (before)", int(df["Inherent score"].sum()))
    c4.metric("Total risk score (after)", int(df["Residual score"].sum()),
              delta=int(df["Residual score"].sum() - df["Inherent score"].sum()),
              delta_color="inverse")

    view = st.radio("Heat map view", ["Inherent (before treatment)", "Residual (after treatment)"],
                    horizontal=True)
    use_res = view.startswith("Residual")
    like_col = "Residual likelihood" if use_res else "Likelihood"

    z = [[l * i for i in range(1, 6)] for l in range(1, 6)]
    text = [["" for _ in range(5)] for _ in range(5)]
    for _, r in df.iterrows():
        text[int(r[like_col]) - 1][int(r["Impact"]) - 1] += (
            ("<br>" if text[int(r[like_col]) - 1][int(r["Impact"]) - 1] else "") + r["ID"]
        )

    fig = go.Figure(
        go.Heatmap(
            z=z,
            x=[1, 2, 3, 4, 5],
            y=[1, 2, 3, 4, 5],
            text=text,
            texttemplate="%{text}",
            colorscale=[
                [0.0, "#2e7d32"], [0.2, "#9ccc65"], [0.4, "#fdd835"],
                [0.6, "#fb8c00"], [1.0, "#c62828"],
            ],
            showscale=False,
            hovertemplate="Likelihood %{y} x Impact %{x} = %{z}<extra></extra>",
        )
    )
    fig.update_layout(
        xaxis_title="Impact", yaxis_title="Likelihood", height=450,
        xaxis=dict(dtick=1), yaxis=dict(dtick=1), margin=dict(l=10, r=10, t=10, b=10),
    )
    st.plotly_chart(fig, width="stretch")

    st.subheader("Risk register (scored)")
    st.dataframe(
        df[["ID", "Risk", "Inherent score", "Inherent rating", "Residual score", "Residual rating"]],
        hide_index=True, width="stretch",
    )
    st.caption("Rating bands: 1-5 Low, 6-11 Medium, 12-19 High, 20-25 Critical.")

# ---------------------------------------------------------------------------
# Page 2: control gap explorer
# ---------------------------------------------------------------------------
elif page == "Project 1: Control Gap Explorer":
    st.title("Control Gap Explorer: NIST CSF 2.0 to SOC 2")
    st.write(
        "Change a control's **status** and watch the readiness scores move. "
        "Implemented = 100%, Partial = 50%, Not implemented = 0%."
    )

    cdf = pd.DataFrame(
        CONTROLS, columns=["#", "Control", "NIST CSF 2.0", "SOC 2", "Status", "Priority"]
    )
    edited = st.data_editor(
        cdf,
        hide_index=True,
        width="stretch",
        disabled=["#", "Control", "NIST CSF 2.0", "SOC 2", "Priority"],
        column_config={
            "Status": st.column_config.SelectboxColumn(
                options=list(STATUS_SCORE.keys()), required=True
            )
        },
        key="control_editor",
    )

    edited["Score"] = edited["Status"].map(STATUS_SCORE)
    edited["Function"] = edited["NIST CSF 2.0"].apply(
        lambda s: sorted({CSF_FUNCTIONS[c.strip()[:2]] for c in s.split(",")})
    )
    overall = edited["Score"].mean() * 100

    a, b, c = st.columns(3)
    a.metric("Overall readiness", f"{overall:.0f}%")
    b.metric("Controls not implemented", int((edited["Status"] == "Not implemented").sum()))
    c.metric(
        "High-priority gaps",
        int(((edited["Priority"] == "High") & (edited["Status"] != "Implemented")).sum()),
    )

    by_fn = (
        edited.explode("Function").groupby("Function")["Score"].mean().mul(100).reset_index(name="Readiness %")
    )
    order = [CSF_FUNCTIONS[k] for k in CSF_FUNCTIONS]
    by_fn["Function"] = pd.Categorical(by_fn["Function"], categories=order, ordered=True)
    by_fn = by_fn.sort_values("Function")

    fig = go.Figure(
        go.Bar(
            x=by_fn["Function"].astype(str), y=by_fn["Readiness %"],
            marker_color="#1976d2", text=by_fn["Readiness %"].round(0).astype(int).astype(str) + "%",
            textposition="outside",
        )
    )
    fig.update_layout(
        yaxis=dict(range=[0, 115], title="Readiness %"), xaxis_title="NIST CSF 2.0 function",
        height=400, margin=dict(l=10, r=10, t=10, b=10),
    )
    st.plotly_chart(fig, width="stretch")

    st.subheader("Top gaps to fix first")
    gaps = edited[(edited["Priority"] == "High") & (edited["Status"] != "Implemented")]
    if gaps.empty:
        st.success("No open high-priority gaps.")
    else:
        st.dataframe(
            gaps[["#", "Control", "SOC 2", "Status"]], hide_index=True, width="stretch"
        )

# ---------------------------------------------------------------------------
# Page 3: AWS hardening simulator (simulation only)
# ---------------------------------------------------------------------------
else:
    st.title("AWS Account Hardening Simulator")
    st.warning(
        "SIMULATION ONLY. This demo makes no real AWS calls. It models what happens "
        "in a new AWS account with and without each security control.",
        icon="⚠️",
    )

    CONTROLS_AWS = {
        "root_mfa": ("Root account MFA enabled", 25),
        "iam_admin": ("Daily work uses an IAM admin user, not root", 15),
        "cloudtrail": ("CloudTrail logging enabled (all regions)", 20),
        "s3_bpa": ("S3 Block Public Access (account level)", 20),
        "analyzer": ("IAM Access Analyzer enabled", 10),
        "budget": ("Budget alert configured", 10),
    }

    if "events" not in st.session_state:
        st.session_state.events = []

    left, right = st.columns([1, 2])

    with left:
        st.subheader("1. Configure the account")
        state = {}
        for key, (label, _) in CONTROLS_AWS.items():
            state[key] = st.toggle(label, value=False, key=f"tg_{key}")

        score = sum(w for k, (_, w) in CONTROLS_AWS.items() if state[k])
        st.metric("Security posture score", f"{score}/100")
        st.progress(score / 100)
        if score < 40:
            st.error("Weak: many attacks would succeed unnoticed.")
        elif score < 80:
            st.warning("Improving: some gaps remain.")
        else:
            st.success("Strong baseline.")

    def log(scenario: str, outcome: str, detected: str):
        st.session_state.events.insert(
            0,
            {
                "Time (UTC)": datetime.now(timezone.utc).strftime("%H:%M:%S"),
                "Scenario": scenario,
                "Outcome": outcome,
                "Detected / recorded?": detected,
            },
        )

    with right:
        st.subheader("2. Run a scenario")
        b1, b2, b3 = st.columns(3)
        b4, b5, b6 = st.columns(3)

        if b1.button("Attacker guesses root password", width="stretch"):
            if state["root_mfa"]:
                log("Root password attack", "BLOCKED: MFA challenge failed", "Yes" if state["cloudtrail"] else "No record")
            else:
                log("Root password attack", "ACCOUNT TAKEOVER: full control gained", "Yes" if state["cloudtrail"] else "No record")

        if b2.button("Bucket set to public", width="stretch"):
            if state["s3_bpa"]:
                log("S3 bucket made public", "BLOCKED: Block Public Access denied the change", "Yes" if state["cloudtrail"] else "No record")
            else:
                log("S3 bucket made public", "DATA EXPOSED to the internet", "Yes" if state["cloudtrail"] else "No record")

        if b3.button("Unknown IAM user created", width="stretch"):
            if state["cloudtrail"]:
                log("CreateUser by unknown actor", "User created, but the event is on the audit trail", "Yes: CreateUser logged")
            else:
                log("CreateUser by unknown actor", "User created silently", "No record")

        if b4.button("Crypto-mining spend spike", width="stretch"):
            if state["budget"]:
                log("Cost spike (mining)", "Budget alert emailed owner within hours", "Yes: alert sent")
            else:
                log("Cost spike (mining)", "Unnoticed until the monthly bill arrives", "No")

        if b5.button("Role shared with outside account", width="stretch"):
            if state["analyzer"]:
                log("External access granted", "Access Analyzer raised a finding", "Yes: finding created")
            else:
                log("External access granted", "Exposure goes unnoticed", "No")

        if b6.button("Use root for daily admin work", width="stretch"):
            if state["iam_admin"]:
                log("Daily admin work", "Done as named IAM user: actions are attributable", "Yes" if state["cloudtrail"] else "No record")
            else:
                log("Daily admin work", "Done as root: no accountability, high blast radius", "Yes" if state["cloudtrail"] else "No record")

        st.subheader("3. Simulated audit trail")
        if st.session_state.events:
            st.dataframe(pd.DataFrame(st.session_state.events), hide_index=True, width="stretch")
            if st.button("Clear log"):
                st.session_state.events = []
                st.rerun()
        else:
            st.info("Run a scenario to see what happens. Then change the toggles and run it again.")

    with st.expander("Why each control matters"):
        st.markdown(
            "- **Root MFA:** root is the most powerful identity; a stolen password alone should not be enough.\n"
            "- **IAM admin user:** named, least-privilege identities make actions attributable.\n"
            "- **CloudTrail:** the audit trail used to investigate what happened.\n"
            "- **S3 Block Public Access:** stops accidental public exposure of data.\n"
            "- **Access Analyzer:** finds resources shared outside the account.\n"
            "- **Budget alert:** an early warning for abuse such as crypto-mining."
        )
