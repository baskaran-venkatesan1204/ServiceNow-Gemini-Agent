import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
import sn_tools  # This imports the function we just made

load_dotenv()

# 1. Initialize Gemini Client
client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

# 2. Tell Gemini which tools it can use
tools_list = [
    sn_tools.get_latest_incidents,
    sn_tools.create_incident,
    sn_tools.update_incident
]

# 3. Create a Chat session with "Function Calling" enabled
chat = client.chats.create(
    model="gemini-2.5-flash", 
    config=types.GenerateContentConfig(
        system_instruction="You are a ServiceNow Assistant...",
        tools=tools_list
    )
)

# 4. Run the Agent
print("--- ServiceNow Agent Active ---")
print("Type 'quit' or 'exit' to end the conversation.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() in ['quit', 'exit']:
        break
        
    response = chat.send_message(user_input)
    print(f"\nAgent: {response.text}\n")