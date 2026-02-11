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
# USER AUTH DATABASE
# ===============================
if not os.path.exists("users.csv"):
    pd.DataFrame(columns=["username","password"]).to_csv("users.csv", index=False)

users = pd.read_csv("users.csv")

# ===============================
# SESSION
# ===============================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

# ===============================
# LOGIN PAGE
# ===============================
if not st.session_state.logged_in:
    st.markdown("""
    <style>
    .login-box {
        width:400px;
        margin:auto;
        margin-top:120px;
        padding:30px;
        background:#020617;
        border-radius:15px;
        box-shadow:0 0 20px cyan;
        text-align:center;
        color:white;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("<div class='login-box'><h2>🛡️ AI Insurance System Login</h2>", unsafe_allow_html=True)

    login_tab, signup_tab = st.tabs(["🔐 Login", "📝 Signup"])

    with login_tab:
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")

        if st.button("Login"):
            if ((users["username"]==u) & (users["password"]==p)).any():
                st.session_state.logged_in = True
                st.success("Login successful")
                st.rerun()
            else:
                st.error("Invalid username or password")

    with signup_tab:
        new_u = st.text_input("Create Username")
        new_p = st.text_input("Create Password", type="password")

        if st.button("Create Account"):
            if new_u in users["username"].values:
                st.warning("Username already exists")
            else:
                users = pd.concat([users, pd.DataFrame({"username":[new_u],"password":[new_p]})])
                users.to_csv("users.csv", index=False)
                st.success("Account created! Please login")

    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# ===============================
# LOGOUT BUTTON
# ===============================
st.sidebar.button("🚪 Logout", on_click=lambda: st.session_state.update({"logged_in":False}))

# ===============================
# YOUR ORIGINAL UI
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

def extract_text(file):
    return pytesseract.image_to_string(Image.open(file))

tab1, tab2, tab3 = st.tabs(["📄 Claim Form","📁 Documents","📊 Result"])

risk=0
doc_score=100
reasons=[]

# ===============================
# ALL INSURANCE LOGIC (UNCHANGED)
# ===============================
# Accident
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
                doc_score-=40; reasons.append("FIR unreadable")

# Life
if insurance=="Life":
    with tab1:
        age=st.number_input("Policy Age")
        amount=st.number_input("Amount")
    with tab2:
        cert=st.file_uploader("Upload Death Certificate")
    if st.sidebar.button("Check Claim"):
        if age<6: risk+=30; reasons.append("Policy is new")
        if amount>500000: risk+=30; reasons.append("High insured amount")

# Health
if insurance=="Health":
    with tab1:
        bill=st.number_input("Hospital Bill")
    with tab2:
        bill_doc=st.file_uploader("Upload Hospital Bill")
    if st.sidebar.button("Check Claim"):
        if bill>200000: risk+=50; reasons.append("Bill unusually high")

# Agriculture
if insurance=="Agriculture":
    with tab1:
        land=st.number_input("Land (acres)")
        loss=st.selectbox("Loss",["Low","Medium","High"])
    with tab2:
        crop=st.file_uploader("Upload Crop Report")
    if st.sidebar.button("Check Claim"):
        if loss=="High" and land<2: risk+=50; reasons.append("High loss on small land")

# Property
if insurance=="Property":
    with tab1:
        value=st.number_input("Property Value")
        damage=st.selectbox("Damage",["Low","Medium","High"])
    with tab2:
        prop=st.file_uploader("Upload Damage Proof")
    if st.sidebar.button("Check Claim"):
        if value>1000000 and damage=="High": risk+=50; reasons.append("High value and damage")

# ===============================
# RESULT
# ===============================
with tab3:
    if risk>=70:
        st.error(f"🚨 HIGH FRAUD RISK {risk}%")
    else:
        st.success(f"✅ Claim looks genuine {risk}%")
    st.metric("Document Validity",f"{doc_score}%")
    for r in reasons:
        st.write("•",r)
