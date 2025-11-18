from dotenv import load_dotenv
load_dotenv()  # Load environment variables

import streamlit as st
import os
from openai import OpenAI
from typing import Any

# Configure OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def chunk_to_content(chunk: Any) -> str:
    """
    Safely extract any text content from a streaming chunk.
    Handles both dict-like and object-like chunks.
    """
    # dict-like
    if isinstance(chunk, dict):
        choices = chunk.get("choices") or []
        if not choices:
            return ""
        delta = choices[0].get("delta", {}) or {}
        # delta could have "content" or nested keys
        return delta.get("content") or ""
    # object-like (SDK objects)
    try:
        choices = getattr(chunk, "choices", None)
        if not choices:
            return ""
        # choices[0] may be object with .delta which may be dict-like
        first = choices[0]
        delta = getattr(first, "delta", None) or {}
        if isinstance(delta, dict):
            return delta.get("content", "") or ""
        # if delta is an object with attributes, try attribute access
        return getattr(delta, "content", "") or ""
    except Exception:
        return ""

def get_openai_response(question: str):
    """
    Request a streaming chat completion from OpenAI client.
    Returns an iterator (generator) of chunks/events.
    """
    return client.chat.completions.create(
        model="gpt-4.1-mini",   # choose your model
        messages=[{"role": "user", "content": question}],
        stream=True
    )

# Streamlit UI
st.set_page_config(page_title="Q&A Demo")
st.header("OpenAI LLM Application")

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []

# input
user_input = st.text_input("Input:", key="input")
submit = st.button("Ask the question")

# placeholder for streaming output
response_placeholder = st.empty()

if submit and user_input:
    # sanity checks
    if not os.getenv("OPENAI_API_KEY"):
        st.error("OPENAI_API_KEY is not set in environment.")
    else:
        st.session_state["chat_history"].append(("You", user_input))
        full_response = ""
        response_placeholder.markdown("**Thinking...**")

        try:
            stream = get_openai_response(user_input)

            # iterate stream and update UI
            for chunk in stream:
                piece = chunk_to_content(chunk)
                if piece:
                    full_response += piece
                    # render the growing response (replace previous)
                    response_placeholder.markdown(full_response)

            # final save
            st.session_state["chat_history"].append(("Bot", full_response))

        except Exception as e:
            st.error(f"Error while streaming response: {e}")
            # optionally log exception or append error message to history
            st.session_state["chat_history"].append(("Bot", f"[Error] {e}"))

# display chat history
st.subheader("Chat history:")
for role, text in st.session_state["chat_history"]:
    st.write(f"**{role}:** {text}")