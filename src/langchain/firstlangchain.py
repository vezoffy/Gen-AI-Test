import os
from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Optional direct OpenAI client (not required for LangChain)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Initialize the LLM
llm = ChatOpenAI(model="gpt-4o")

# Prompt template
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are an expert AI Engineer. Provide concise, clear answers."),
        ("user", "{input}")
    ]
)

# Chain: prompt -> LLM -> output parser (returns plain string)
output_parser = StrOutputParser()
chain = prompt | llm | output_parser

# Questions to ask
questions = [
    "What is generative AI?",
    "Can you tell me about Langsmith?"
]

# Ask each question and print results cleanly
for q in questions:
    print("\n=== Question ===")
    print(q)
    print("\n=== Response ===\n")
    response = chain.invoke({"input": q})
    print(response)
    print("\n" + "-"*60)
