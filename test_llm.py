import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage

load_dotenv()

llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")

print("Testing basic LLM invocation...")
try:
    response = llm.invoke([HumanMessage(content="What is 2+2?")])
    print(f"✅ Success! Response: {response.content}")
except Exception as e:
    print(f"❌ Error: {e}")
