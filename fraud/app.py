import streamlit as st
import pandas as pd
import os
import pytesseract
from PIL import Image
import networkx as nx
from sklearn.ensemble import RandomForestClassifier

# ===============================
# PAGE CONFIG
# ===============================
st.set_page_config(
    page_title="AI Insurance Fraud Detection",
    page_icon="🛡️",
    layout="wide"
)

# ===============================
# MODERN UI
# ===============================
st.markdown("""
<style>
.stApp { background: linear-gradient(135deg,#020617,#0f172a); color:white; }
.card { background:#020617; padding:20px; border-radius:16px;
        box-shadow:0 0 20px rgba(0,255,255,0.3); margin-bottom:15px; }
input, select { background:#020617 !important; color:white !important; }
.stButton>button { background:linear-gradient(90deg,#00f5ff,#00ffa2);
                   color:black; font-weight:bold; border-radius:10px; }
</style>
""", unsafe_allow_html=True)

st.markdown("<h1 style='text-align:center'>🛡️ AI Insurance Fraud Detection</h1>", unsafe_allow_html=True)

# ===============================
# SIDEBAR
# ===============================
st.sidebar.title("Insurance Types")
insurance = st.sidebar.radio("Select Insurance", ["Accident","Life","Health","Agriculture","Property"])

# ===============================
# CHATBOT
# ===============================
st.sidebar.subheader("🤖 AI Assistant")
if "chat" not in st.session_state:
    st.session_state.chat = []

msg = st.sidebar.text_input("Ask something")
def bot(q):
    q=q.lower()
    if "fraud" in q: return "Fraud happens when claim or documents look abnormal."
    if "accident" in q: return "Accident insurance covers vehicle and injury."
    if "life" in q: return "Life insurance pays nominee after death."
    if "health" in q: return "Health insurance pays hospital bills."
    if "agriculture" in q: return "Agriculture insurance covers crop loss."
    if "property" in q: return "Property insurance covers building damage."
    return "I am your insurance AI assistant."

if st.sidebar.button("Send"):
    if msg:
        st.session_state.chat.append(("You",msg))
        st.session_state.chat.append(("AI",bot(msg)))

for s,m in st.session_state.chat[-6:]:
    st.sidebar.write(f"**{s}:** {m}")

# ===============================
# DATABASE
# ===============================
if not os.path.exists("document_db.csv"):
    pd.DataFrame(columns=["text","type"]).to_csv("document_db.csv", index=False)
doc_db = pd.read_csv("document_db.csv")

# ===============================
# OCR
# ===============================
def extract_text(file):
    return pytesseract.image_to_string(Image.open(file))

# ===============================
# TABS
# ===============================
tab1, tab2, tab3 = st.tabs(["📄 Claim Form","📁 Documents","📊 Result"])

risk = 0
doc_score = 100
reasons = []

# ===============================
# ACCIDENT
# ===============================
if insurance=="Accident":
    with tab1:
        premium=st.number_input("Premium")
        claim=st.number_input("Claim")
        severity=st.selectbox("Severity",["Minor","Major","Critical"])
        police=st.selectbox("Police Report",["Yes","No"])
    with tab2:
        fir=st.file_uploader("Upload FIR")

    if st.sidebar.button("Check Claim"):
        if claim>premium*5:
            risk+=40; reasons.append("Claim much higher than premium")
        if fir:
            t=extract_text(fir)
            if len(t)<10:
                doc_score-=40; reasons.append("FIR looks fake or unreadable")
            if t in doc_db.text.values:
                doc_score-=50; reasons.append("FIR reused earlier")
            else:
                doc_db=pd.concat([doc_db,pd.DataFrame({"text":[t],"type":["FIR"]})])
                doc_db.to_csv("document_db.csv",index=False)

# ===============================
# LIFE
# ===============================
if insurance=="Life":
    with tab1:
        age=st.number_input("Policy Age (months)")
        amount=st.number_input("Insured Amount")
    with tab2:
        cert=st.file_uploader("Upload Death Certificate")

    if st.sidebar.button("Check Claim"):
        if age<6:
            risk+=30; reasons.append("Policy is very new")
        if amount>500000:
            risk+=30; reasons.append("High insured amount")
        if cert:
            t=extract_text(cert)
            if len(t)<10:
                doc_score-=40; reasons.append("Death certificate looks fake")
            if t in doc_db.text.values:
                doc_score-=50; reasons.append("Death certificate reused")
            else:
                doc_db=pd.concat([doc_db,pd.DataFrame({"text":[t],"type":["DEATH"]})])
                doc_db.to_csv("document_db.csv",index=False)

# ===============================
# HEALTH
# ===============================
if insurance=="Health":
    with tab1:
        bill=st.number_input("Hospital Bill")
    with tab2:
        bill_doc=st.file_uploader("Upload Hospital Bill")

    if st.sidebar.button("Check Claim"):
        if bill>200000:
            risk+=50; reasons.append("Hospital bill unusually high")
        if bill_doc:
            t=extract_text(bill_doc)
            if len(t)<10:
                doc_score-=40; reasons.append("Hospital bill unreadable")

# ===============================
# AGRICULTURE
# ===============================
if insurance=="Agriculture":
    with tab1:
        land=st.number_input("Land (acres)")
        loss=st.selectbox("Loss",["Low","Medium","High"])
    with tab2:
        crop_doc=st.file_uploader("Upload Crop Damage Proof")

    if st.sidebar.button("Check Claim"):
        if loss=="High" and land<2:
            risk+=50; reasons.append("High loss on small land")
        if crop_doc:
            t=extract_text(crop_doc)
            if len(t)<10:
                doc_score-=40; reasons.append("Crop report unclear")

# ===============================
# PROPERTY
# ===============================
if insurance=="Property":
    with tab1:
        value=st.number_input("Property Value")
        damage=st.selectbox("Damage",["Low","Medium","High"])
    with tab2:
        prop_doc=st.file_uploader("Upload Damage Proof")

    if st.sidebar.button("Check Claim"):
        if value>1000000 and damage=="High":
            risk+=50; reasons.append("High value & high damage")
        if prop_doc:
            t=extract_text(prop_doc)
            if len(t)<10:
                doc_score-=40; reasons.append("Property document unreadable")

# ===============================
# RESULT
# ===============================
with tab3:
    st.markdown("<div class='card'>",unsafe_allow_html=True)
    if risk>=70:
        st.error(f"🚨 HIGH FRAUD RISK – {risk}%")
    else:
        st.success(f"✅ Claim looks genuine – {risk}%")

    st.metric("Document Validity", f"{doc_score}%")

    if reasons:
        st.subheader("Why this result?")
        for r in reasons:
            st.write("•", r)

    st.markdown("</div>",unsafe_allow_html=True)


