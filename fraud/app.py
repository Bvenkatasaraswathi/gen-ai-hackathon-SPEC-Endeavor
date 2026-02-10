import streamlit as st
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pytesseract
from PIL import Image
import os
import networkx as nx
import datetime

# -------------------------------
# Configure Tesseract
# -------------------------------
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

st.set_page_config(layout="wide")
st.title("🚨 AI Insurance Fraud Detection Platform")

# -------------------------------
# Shared Databases
# -------------------------------
if not os.path.exists("document_db.csv"):
    pd.DataFrame(columns=["text","type"]).to_csv("document_db.csv", index=False)

doc_db = pd.read_csv("document_db.csv")

G = nx.Graph()

# -------------------------------
# OCR Function
# -------------------------------
def extract_text(file):
    img = Image.open(file)
    return pytesseract.image_to_string(img)

# -------------------------------
# Tabs
# -------------------------------
tab1, tab2 = st.tabs(["🚗 Accident Insurance", "⚰️ Life Insurance (Death Claim)"])

# ===============================
# TAB 1 — ACCIDENT
# ===============================
with tab1:
    st.subheader("Accident Claim Fraud Detection")

    premium = st.number_input("Premium Amount", min_value=0)
    claim = st.number_input("Claim Amount", min_value=0)
    severity = st.selectbox("Incident Severity", ["Minor", "Major", "Critical"])
    police = st.selectbox("Police Report Available?", ["Yes", "No"])
    hospital = st.text_input("Hospital Name")
    garage = st.text_input("Garage Name")
    fir = st.file_uploader("Upload FIR", type=["png","jpg","jpeg"])

    severity_map = {"Minor":0,"Major":1,"Critical":2}
    police_map = {"Yes":1,"No":0}

    data = {
        "premium":[10000,20000,5000,30000,15000],
        "claim":[50000,100000,20000,200000,60000],
        "severity":[0,1,0,2,1],
        "report":[1,0,1,0,1],
        "fraud":[0,1,0,1,0]
    }

    df = pd.DataFrame(data)
    model = RandomForestClassifier()
    model.fit(df[["premium","claim","severity","report"]], df["fraud"])

    if st.button("🔍 Check Accident Fraud"):
        base_pred = model.predict([[premium, claim, severity_map[severity], police_map[police]]])[0]

        doc_score = 100
        fir_text = ""

        if fir:
            fir_text = extract_text(fir)
            if len(fir_text.strip()) < 10:
                doc_score -= 40
            if fir_text in doc_db["text"].values:
                doc_score -= 50
                st.warning("⚠ FIR reused – possible fraud ring")

        if fir_text and fir_text not in doc_db["text"].values:
            doc_db = pd.concat([doc_db, pd.DataFrame({"text":[fir_text],"type":["FIR"]})])
            doc_db.to_csv("document_db.csv", index=False)

        G.add_edge(hospital, fir_text)
        G.add_edge(garage, fir_text)
        connections = len(list(G.neighbors(fir_text))) if fir_text in G else 0

        risk = 0
        if base_pred == 1: risk += 40
        if doc_score < 60: risk += 40
        if connections > 2: risk += 20

        st.subheader("Results")
        st.write("Fraud Risk:", risk, "%")
        st.write("Document Validity:", doc_score, "%")

        st.subheader("AI Explanation")
        if base_pred == 1: st.write("- Claim pattern is suspicious")
        if doc_score < 60: st.write("- Documents look fake or reused")
        if connections > 2: st.write("- Connected to fraud network")

        if risk >= 70:
            st.error("🚨 High Risk Accident Fraud")
        else:
            st.success("✅ Claim Looks Genuine")

# ===============================
# TAB 2 — LIFE INSURANCE
# ===============================
with tab2:
    st.subheader("Life Insurance (Death Claim) Fraud Detection")

    name = st.text_input("Deceased Person Name")
    policy_age = st.number_input("Policy Age (Months)", min_value=0)
    insured = st.number_input("Insured Amount", min_value=0)
    nominee = st.text_input("Nominee Name")
    death_cert = st.file_uploader("Upload Death Certificate", type=["png","jpg","jpeg"])

    if st.button("🔍 Check Death Claim Fraud"):
        doc_score = 100
        death_text = ""

        if death_cert:
            death_text = extract_text(death_cert)
            if len(death_text.strip()) < 10:
                doc_score -= 40
            if death_text in doc_db["text"].values:
                doc_score -= 50
                st.warning("⚠ Death certificate reused")

        if death_text and death_text not in doc_db["text"].values:
            doc_db = pd.concat([doc_db, pd.DataFrame({"text":[death_text],"type":["DEATH"]})])
            doc_db.to_csv("document_db.csv", index=False)

        risk = 0
        if policy_age < 6: risk += 30
        if insured > 500000: risk += 30
        if doc_score < 60: risk += 40

        st.subheader("Results")
        st.write("Death Claim Risk:", risk, "%")
        st.write("Certificate Validity:", doc_score, "%")

        if risk >= 70:
            st.error("🚨 High Risk Death Fraud")
        else:
            st.success("✅ Death Claim Looks Genuine")
