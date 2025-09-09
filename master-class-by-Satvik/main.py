import streamlit as st
import google.generativeai as genai 
import requests
import os
import json

# ✅ Initialize chat_history in session_state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.form("chat_form"):
    user_question = st.text_area(
        "Your Question:",
        placeholder="how to study effectively?",
        height=100
    )

    col1, col2 = st.columns([1, 4])
    with col1:
        submit = st.form_submit_button("💬 Send", use_container_width=True)
    with col2:
        clear_chat = st.form_submit_button("🗑️ Clear History", use_container_width=True)

    if clear_chat:
        st.session_state.chat_history = []   # ✅ Clear history
        st.rerun()

    if submit and user_question:
        with st.spinner("🤔 AI is thinking..."):
            # Prepare context and messages
            api_key = st.secrets["api_key"]
            headers = {"Content-Type": "application/json"}
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"

            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": user_question}
                        ]
                    }
                ]
            }

            response = requests.post(url, headers=headers, json=payload)
            response_json = response.json()

            # ✅ Append to history
            st.session_state.chat_history.append(
                (user_question, response_json["candidates"][0]["content"]["parts"][0]["text"])
            )

            st.rerun()

# ✅ Display chat history outside the form
st.subheader("Chat History")
for q, a in st.session_state.chat_history:
    st.write(f"**You:** {q}")
    st.write(f"**AI:** {a}")
    st.write("---")
