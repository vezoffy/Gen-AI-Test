from dotenv import load_dotenv
load_dotenv() ##loading all the environment variables

import streamlit as st
import os 
from openai import OpenAI

### Configure OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


### Function to load OpenAI model and get responses
def get_openai_response(question):
    response = client.chat.completions.create(
        model="gpt-4.1",      # multimodal, powerful, updated
        messages=[
            {"role": "user", "content": question}
        ]
    )
    #return response.choices[0].message["content"]
    return response.choices[0].message.content


##print(response.choices[0].message['content'])

## Initialize Our Streamlit app
st.set_page_config(page_title="Q&A Demo")
st.header("OpenAI Multimodal LLM Application")

user_input = st.text_input("Input: ", key="input")
submit = st.button("Ask the question")

## When submit is clicked
if submit:
    response = get_openai_response(user_input)
    st.subheader("The Response is")
    st.write(response)