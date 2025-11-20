from dotenv import load_dotenv
load_dotenv()  # Load environment variables

import streamlit as st
import os
import mysql.connector
from openai import OpenAI


# Configure OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# OPENAI function
def get_openai_response(question, prompt):
    completion = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": question}
        ]
    )
    return completion.choices[0].message.content


############################################################
# DATABASE CONNECTION (reusable)
############################################################
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("MYSQL_HOST"),
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        port=3306,
        unix_socket=None,
        use_pure=True
    )


############################################################
# READ QUERY (SELECT)
############################################################
def execute_read_query(sql):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return rows


############################################################
# WRITE QUERY (INSERT / UPDATE / DELETE / CREATE)
############################################################
def execute_write_query(sql):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(sql)
    conn.commit()
    conn.close()
    return "Query executed successfully."


############################################################
# PROMPT
############################################################
prompt = """
You are an expert in converting English questions to SQL queries.
The SQL database table name is STUDENT and has these columns: NAME, CLASS, SECTION, MARKS.

Examples:
1 Question: How many entries of records are present?
   SQL: SELECT COUNT(*) FROM STUDENT;

2 Question: Tell me all the students studying in Java class.
   SQL: SELECT * FROM STUDENT WHERE CLASS="Java";

3 Question: Now to add new entries into the table, I will be specifying what will be there in the entry like this:
   I want to add this row: Name: Ritesh, Class: Java, Section: A, Marks: 80
   SQL: INSERT INTO STUDENT (NAME, CLASS, SECTION, MARKS) VALUES ('Ritesh', 'Java', 'A', 80);

Rules:
- Do NOT add ```sql or any triple quotes.
- Output only clean SQL.
"""


############################################################
# STREAMLIT UI
############################################################
st.set_page_config(page_title="SQL Query Generator using OpenAI")
st.header("OpenAI App to Retrieve SQL Data")

question = st.text_input("Enter your question:", key="input")
submit = st.button("Ask")

if submit:
    sql_query = get_openai_response(question, prompt)
    st.subheader("Generated SQL Query:")
    st.code(sql_query)

    try:
        # Detect if it's a SELECT query
        if sql_query.strip().lower().startswith("select"):
            result = execute_read_query(sql_query)
            st.subheader("Query Output:")
            for row in result:
                st.write(row)
        else:
            # Any non-SELECT → INSERT, UPDATE, DELETE, CREATE, etc.
            result = execute_write_query(sql_query)
            st.success(result)

    except Exception as e:
        st.error(f"Error executing SQL: {e}")
