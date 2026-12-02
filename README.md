# Security Portfolio Demo (Streamlit)

An interactive demo of two security projects:

**Live demo:** https://kaelee-security-demo.streamlit.app

1. **GRC Risk Assessment and Control Mapping** for a fictional SaaS company (NIST CSF 2.0 and SOC 2)
2. **AWS Account Hardening**, shown as a simulator

> Northwind Cloud Analytics is fictional. The AWS page is a **simulation**: it makes no real AWS calls and uses no credentials.

## What you can do in the app

- **GRC Risk Dashboard:** edit likelihood and impact, apply treatments, and watch the heat map and scores change live.
- **Control Gap Explorer:** change a control's status and see readiness by NIST CSF function update.
- **AWS Hardening Simulator:** toggle security controls on and off, run attack scenarios (root password attack, public bucket, unknown IAM user, cost spike), and see the simulated audit trail.

## Run it on your computer

1. Install Python 3.10 or newer.
2. In a terminal, go to this folder and run:

```
pip install -r requirements.txt
streamlit run app.py
```

3. Your browser opens at http://localhost:8501.

## Put it online for free (Streamlit Community Cloud)

1. Create a new public GitHub repo, for example `security-portfolio-demo`, and upload `app.py`, `requirements.txt` and `README.md`.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **Create app**, pick the repo, set the main file to `app.py`, and click **Deploy**.
4. In a few minutes you get a public link to put on your resume and in the other repos' READMEs.

## Files

| File | Purpose |
|---|---|
| `app.py` | The whole app |
| `requirements.txt` | Python packages Streamlit Cloud installs |
