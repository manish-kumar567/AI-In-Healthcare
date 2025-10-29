# patient_app.py
import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore
import datetime
import os

# ✅ Streamlit Title
st.title("Patient Portal 🧑‍⚕️ - Surgery Recovery Support")

# ✅ Firebase Initialization
cred_path = os.path.join(os.path.dirname(__file__), "serviceAccountKey.json")
if not firebase_admin._apps:
    cred = credentials.Certificate(cred_path)
    firebase_admin.initialize_app(cred)

db = firestore.client()

# -----------------------------
# 🤖 Smart Local Health Chatbot (Advanced)
# -----------------------------
st.write("---")
st.subheader("🤖 Recovery Assistant Chatbot")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []  # local memory ✅

chat_input = st.text_input("Ask anything about your recovery...")


def smart_health_chatbot(user_msg):
    msg = user_msg.lower()
    history = " ".join([m.lower() for m in st.session_state.chat_history])

    # ✅ Emergency / Severe conditions
    if any(x in msg for x in ["severe", "unbearable", "heavy bleeding", "can't breathe"]):
        return "⚠️ This sounds serious! Please contact your doctor or visit the hospital immediately."

    # ✅ Pain conditions
    if "pain" in msg or "hurt" in msg:
        if any(x in msg for x in ["increase", "worse", "more", "severe"]):
            return "Increasing pain is not normal ⚠️ Please contact your doctor soon."
        return "Some pain during recovery is normal 😊 Continue medicines and avoid heavy work."

    # ✅ Medicine
    if any(x in msg for x in ["medicine", "tablet", "pill"]):
        if any(x in msg for x in ["miss", "forget"]):
            return "Take the missed dose as soon as you remember ✅ unless your doctor advised otherwise."
        return "Taking your medicines on time supports faster healing ❤️‍🩹"

    # ✅ Wound healing
    if any(x in msg for x in ["wound", "stitches", "cut", "bandage"]):
        if any(x in msg for x in ["smell", "pus", "yellow", "green", "bleed"]):
            return "⚠️ These are infection signs! Contact your doctor immediately."
        return "Keep the wound clean & dry ✅ Do not scratch or touch unnecessarily."

    # ✅ Swelling / Redness
    if any(x in msg for x in ["swelling", "redness", "inflam"]):
        return "Mild swelling is common ✅ Apply a cold pack and rest. Monitor for increase."

    # ✅ Fever
    if any(x in msg for x in ["fever", "temperature"]):
        return "Monitor your temperature ✅ High fever requires medical help."

    # ✅ Walking / Exercise
    if any(x in msg for x in ["walk", "steps", "exercise"]):
        return "Walking is good 🚶 Increase steps slowly daily and stop if sharp pain occurs."

    # ✅ Emotional well-being
    if any(x in msg for x in ["sad", "anxiety", "depressed", "scared"]):
        return "Recovery can feel stressful 😟 But you're strong ❤️ Talk to family and stay positive!"

    # ✅ Greeting
    if msg in ["hi", "hello", "hey"]:
        return "Hello 👋 How are you feeling today?"

    # ✅ Gratitude
    if "thank" in msg:
        return "My pleasure 😊 Stay strong and keep healing!"

    # ✅ Default fallback
    return "I'm still learning 😊 If anything feels serious, please talk to your doctor."


if st.button("💬 Ask Chatbot"):
    if chat_input.strip() == "":
        st.error("❌ Please type something!")
    else:
        st.session_state.chat_history.append(chat_input)
        reply = smart_health_chatbot(chat_input)
        st.session_state.chat_history.append(reply)
        st.write(f"**🤖 Bot:** {reply}")


# ----------------------------------
# 📌 Daily Recovery Data Submission
# ----------------------------------
st.write("---")
st.subheader("📌 Submit Your Recovery Data")

name = st.text_input("Your Name")
pain_level = st.slider("Pain Level (0 = No Pain, 10 = Severe Pain)", 0, 10)
steps_walked = st.number_input("Steps Walked Today", min_value=0, step=1)
medicine_taken = st.radio("Did you take your medicine today?", ["Yes", "No"])
notes = st.text_area("Extra notes (optional)")

if st.button("✅ Submit Data"):
    if name.strip() == "":
        st.error("❌ Please enter your name")
    else:
        high_priority = (pain_level >= 8)

        data = {
            "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "name": name,
            "pain": pain_level,
            "steps": steps_walked,
            "medicine_taken": (medicine_taken == "Yes"),
            "notes": notes,
            "prescription": "",
            "high_priority": high_priority
        }

        db.collection("patient_data").add(data)
        st.success("✅ Data submitted successfully!")
        st.balloons()


# ----------------------------------
# 📝 Prescription Viewer
# ----------------------------------
st.write("---")
st.subheader("📝 Check Prescription")

check_name = st.text_input("Enter your name to check prescription")

if st.button("🔍 View Prescription"):
    docs = (
        db.collection("patient_data")
        .where("name", "==", check_name)
        .order_by("timestamp", direction="DESCENDING")
        .limit(1)
        .stream()
    )

    found = False
    for doc in docs:
        found = True
        record = doc.to_dict()
        if record.get("prescription"):
            st.success("📋 Your Prescription:")
            st.write(record["prescription"])
        else:
            st.info("⏳ Prescription not updated yet.")

    if not found:
        st.error("❌ No records found — please submit data first ✅")
