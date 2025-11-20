import os
import requests
from dotenv import load_dotenv

from langchain.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import ToolMessage

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# --------------------------------------------------------
# MEMORY (stores last fetched weather data)
# --------------------------------------------------------
weather_memory = {}


# --------------------------------------------------------
# TOOL
# --------------------------------------------------------
@tool
def get_weather(city: str) -> str:
    """Get weather for a given city from OpenWeather API."""
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API_KEY}&units=metric"
    res = requests.get(url)

    if res.status_code != 200:
        return "City not found or API error."

    data = res.json()
    desc = data["weather"][0]["description"]
    temp = data["main"]["temp"]
    feels = data["main"]["feels_like"]
    humidity = data["main"]["humidity"]

    return (
        f"Description: {desc}, Temp: {temp}°C, "
        f"Feels like: {feels}°C, Humidity: {humidity}%"
    )


# --------------------------------------------------------
# LLM with bound tool
# --------------------------------------------------------
llm = ChatOpenAI(model="gpt-4o", temperature=0.8).bind_tools([get_weather])

prompt = ChatPromptTemplate.from_messages([
    ("system", 
     "You are a funny weather agent. "
     "You MUST call get_weather when the user asks about a city."),
    ("user", "{input}")
])


# --------------------------------------------------------
# MAIN AGENT LOGIC (fetch weather)
# --------------------------------------------------------
def run_agent(city: str):
    # Step 1: Build prompt → convert to messages
    msg_list = prompt.invoke({"input": f"What's the weather in {city}?"}).to_messages()

    # Step 2: Ask LLM
    response = llm.invoke(msg_list)

    # Step 3: Check tool call
    if hasattr(response, "tool_calls") and response.tool_calls:
        tool_call = response.tool_calls[0]
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_call_id = tool_call["id"]

        # Execute tool
        if tool_name == "get_weather":
            result = get_weather.invoke(tool_args)

            # Store in memory for follow-up questions
            weather_memory["last_weather"] = result
            weather_memory["last_city"] = city

            # Build followup message
            followup_messages = (
                msg_list
                + [response]
                + [
                    ToolMessage(
                        tool_call_id=tool_call_id,
                        name="get_weather",
                        content=result
                    )
                ]
            )

            final = llm.invoke(followup_messages)
            return final.content

    # If model did not call the tool
    return response.content


# --------------------------------------------------------
# FOLLOW-UP QUESTION HANDLER
# --------------------------------------------------------
def ask_followup(question: str):
    if "last_weather" not in weather_memory:
        return "Ask me a city's weather first!"

    context = (
        f"Here is the previous weather data for {weather_memory['last_city']}:\n"
        f"{weather_memory['last_weather']}\n\n"
        f"User's follow-up question: {question}\n"
        f"Answer based on the weather facts above. Be helpful and funny."
    )

    reply = llm.invoke(context)
    return reply.content


# --------------------------------------------------------
# MAIN LOOP
# --------------------------------------------------------
if __name__ == "__main__":
    print("Weather Agent Ready! Type:")
    print("- weather in <city>")
    print("- any follow-up question")
    print("- exit (to quit)\n")

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() == "exit":
            break

        # City query
        if user_input.lower().startswith("weather in"):
            city = user_input.replace("weather in", "").strip()
            print(run_agent(city))

        # Follow-up
        else:
            print(ask_followup(user_input))
