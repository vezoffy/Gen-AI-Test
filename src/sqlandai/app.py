from dotenv import load_dotenv
load_dotenv()  # Load environment variables

import streamlit as st
import os
import sqlite3
from openai import OpenAI

# Configure OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Function to load OpenAI model and provide SQL query as response
def get_openai_response(question, prompt):
    completion = client.chat.completions.create(
        model="gpt-4.1-mini",   # Or any OpenAI model you want
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": question}
        ]
    )
    
    ###return completion.choices[0].message["content"]
    return completion.choices[0].message.content


# Function to retrieve SQL query results from SQLite DB
def read_sql_query(sql, db):
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    #sqlite3.autocommit(True)
    print(sql)
    cur.execute(sql)
    conn.commit()
    rows = cur.fetchall()
    print(rows)
    conn.close()
    return rows


# Define Your Prompt
prompt = """
You are an expert in converting English questions to SQL queries.
The SQL database name is STUDENT and has these columns: NAME, CLASS, SECTION, MARKS.

Examples:
1 Question: How many entries of records are present?
   SQL: SELECT COUNT(*) FROM STUDENT;

2 Question: Tell me all the students studying in Java class.
   SQL: SELECT * FROM STUDENT WHERE CLASS="Java";

3. Question: Now to add new entries into the table, I will be specifying what will be there in the entry like this, I want to add this row: Name: Ritesh, Class: Java, Section: A, Marks: 80
   SQL: INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Ritesh', 'Java', 'A', 80);


Rules:
- Do NOT add ```sql or triple quotes in the output.
- Output only clean SQL.
"""

# Streamlit App
st.set_page_config(page_title="SQL Query Generator using OpenAI")
st.header("OpenAI App to Retrieve SQL Data")

question = st.text_input("Enter your question:", key="input")
submit = st.button("Ask")

if submit:
    sql_query = get_openai_response(question, prompt)
    st.subheader("Generated SQL Query:")
    st.code(sql_query)

    try:
        data = read_sql_query(sql_query, "student.db")
        st.subheader("Query Output:")
        for row in data:
            st.write(row)
    except Exception as e:
        st.error(f"Error executing SQL: {e}")
