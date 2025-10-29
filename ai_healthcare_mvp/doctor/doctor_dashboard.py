# doctor_dashboard.py
import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore
import os
from datetime import datetime

# -----------------------------
# Title
# -----------------------------
st.title("Doctor Dashboard 🩺 - Recovery Monitoring")

# -----------------------------
# Firebase Initialization
# -----------------------------
cred_path = os.path.join(os.path.dirname(__file__), "../patient/serviceAccountKey.json")

if not firebase_admin._apps:
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

db = firestore.client()

# -----------------------------
# Fetch patient records from Firestore
# -----------------------------
st.subheader("📊 Patient Recovery Data (Highest Pain Level First)")

try:
    docs = list(db.collection("patient_data").stream())
except Exception as e:
    st.error("Error fetching patient_data: " + str(e))
    st.stop()

records = []
for doc in docs:
    d = doc.to_dict()
    record = {
        "id": doc.id,
        "name": d.get("name", "Unknown"),
        "timestamp": d.get("timestamp", ""),
        "pain": int(d.get("pain", 0)),
        "steps": d.get("steps", 0),
        "medicine_taken": d.get("medicine_taken", False),
        "notes": d.get("notes", "")
    }
    records.append(record)

# ✅ Sort by pain descending
records_sorted = sorted(records, key=lambda r: r["pain"], reverse=True)

# -----------------------------
# Display Records
# -----------------------------
for rec in records_sorted:
    if rec["pain"] >= 7:
        st.error(
            f"🚨 HIGH PAIN — {rec['name']}\n\n"
            f"Pain: {rec['pain']}  |  Steps: {rec['steps']}  |  Time: {rec['timestamp']}\n\n"
            f"Notes: {rec['notes']}"
        )
    else:
        st.markdown(f"**Name:** {rec['name']}  |  🕒 {rec['timestamp']}")
        st.write(f"Pain: {rec['pain']}  |  Steps: {rec['steps']}  |  Medicine: {'✅' if rec['medicine_taken'] else '❌'}")
        if rec['notes']:
            st.write(f"📝 Notes: {rec['notes']}")

    st.write("---")

# -----------------------------
# Add Prescription
# -----------------------------
st.subheader("💊 Write Prescription")

patient_name = st.text_input("Patient Name")
prescription_msg = st.text_area("Prescription")

if st.button("✅ Submit"):
    if patient_name.strip() == "":
        st.error("Enter patient name")
    else:
        db.collection("doctor_prescriptions").add({
            "name": patient_name.strip(),
            "prescription": prescription_msg,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        st.success("✅ Prescription Saved!")
