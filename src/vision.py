from dotenv import load_dotenv
load_dotenv()  # Load environment variables

import streamlit as st
import os
from openai import OpenAI
from PIL import Image
import base64
from io import BytesIO

# Initialize OpenAI Client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Function to get OpenAI Vision Response
def get_openai_response(user_input, image):
    # Convert image to base64
    buffered = BytesIO()
    image.save(buffered, format="PNG")
    img_bytes = base64.b64encode(buffered.getvalue()).decode()

    # Build message
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": user_input if user_input else "Describe this image."},
                {
                    "type": "image_url",
                    "image_url": {"url": f"data:image/png;base64,{img_bytes}"}
                },
            ],
        }
    ]

    # Call GPT-4o / GPT-4.1 with vision
    response = client.chat.completions.create(
        model="gpt-4o",       # or "gpt-4.1" (also supports image input)
        messages=messages
    )

    #return response.choices[0].message["content"]
    return response.choices[0].message.content


# ----------------------- Streamlit UI -----------------------
st.set_page_config(page_title="OpenAI Image Demo")
st.header("OpenAI Vision LLM Application")

user_input = st.text_input("Input Prompt:", key="input")
uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])

image = None
if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="Uploaded Image", use_container_width=True)

submit = st.button("Tell me about the image")

# When submit is clicked
if submit:
    if image is None:
        st.error("Please upload an image first.")
    else:
        response = get_openai_response(user_input, image)
        st.subheader("The response is:")
        st.write(response)