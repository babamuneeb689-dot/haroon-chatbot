import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os

# Load environment variables for the API Key
load_dotenv()

# --- Page Configuration ---
st.set_page_config(page_title="Recipe Making Guide", page_icon="🥘", layout="wide")

# Custom Styling for chat layout
st.markdown("""
    <style>
        .block-container { padding-bottom: 100px; }
        div[data-testid="stChatInput"] { position: fixed; bottom: 20px; z-index: 99; }
    </style>
""", unsafe_allow_html=True)

# Initialize Session State for current chat messages only
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- System Instructions (The Logic) ---
system_instruction = """
You are an expert Culinary Assistant. Follow this exact 3-step flow:
1. Ask the user: "What dish would you like to cook today?"
2. Once they name a dish, ask: "Choose a cooking style: Italian, Hindi, Pakistani, or Western Style?"
3. After the style is chosen, provide a full recipe with Ingredients and Step-by-Step Instructions.

RULES:
- Be polite and professional.
- Only provide recipes for the 4 styles mentioned.
- Use Markdown for clear recipe formatting (bolding, lists).
"""

# --- Sidebar ---
with st.sidebar:
    st.title("🥘 Recipe Assistant")
    st.write("Recipes in Italian, Hindi, Pakistani, or Western styles.")
    if st.button("🗑️ Clear Current Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# --- Main App UI ---
st.title("🥘 Recipe Making Guide")

# Display Chat History from current session
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
prompt = st.chat_input("Enter dish name or style here...")

# Groq API Setup
api_key = os.getenv("groq_api") or st.secrets.get("groq_api")

if prompt:
    if not api_key:
        st.error("API Key missing! Please check your .env or Streamlit Secrets.")
    else:
        # Add user message to state and display it
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        try:
            client = Groq(api_key=api_key)
            response = client.chat.completions.create(
                messages=[{"role": "system", "content": system_instruction}] + st.session_state.messages,
                model="llama-3.1-8b-instant"
            )
            reply = response.choices[0].message.content
            
            # Display assistant response and add to state
            with st.chat_message("assistant"):
                st.markdown(reply)
                
            st.session_state.messages.append({"role": "assistant", "content": reply})
            
        except Exception as e:
            st.error(f"Error connecting to AI: {e}")