import os
from dotenv import load_dotenv
from typing import Annotated, TypedDict
import google.generativeai as genai
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


@tool
def check_shipping(order_id: str):
    """Provides the shipping status for a specific order ID."""
    print(
        "\n🔧 TOOL RUNNING: check_shipping called with "
        f"order_id = '{order_id}'"
    )
    database = {"A123": "In Transit", "B456": "Delivered"}
    status = database.get(order_id, "Order ID not found")
    result = f"The status of order {order_id} is: {status}"
    print(f"🔧 TOOL RESULT: {result}")
    return result


class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# Use google.generativeai directly instead of langchain wrapper
model = genai.GenerativeModel(model_name="gemini-2.0-flash")


def assistant(state: State):
    print("\n🤖 ASSISTANT NODE RUNNING")
    print(f"🤖 Whiteboard has {len(state['messages'])} message(s)")

    # Extract the user message
    user_message = None
    for msg in state["messages"]:
        if isinstance(msg, HumanMessage):
            user_message = msg.content
            break

    try:
        response = model.generate_content(user_message)

        print(f"🤖 Gemini replied with type: {type(response.text).__name__}")
        print(f"🤖 Response: {response.text[:100]}...")

        return {"messages": [HumanMessage(content=response.text)]}
    except Exception as e:
        error_msg = f"Error calling API: {str(e)}"
        print(f"🤖 Error: {error_msg}")
        return {"messages": [HumanMessage(content=error_msg)]}


def router(state: State):
    print("\n🔀 ROUTER CHECKING...")
    last_message = state["messages"][-1]

    # HumanMessage doesn't have tool_calls, so just end
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        print("🔀 Tool call found! → going to TOOLS node")
        return "tools"

    print("🔀 No tool call found → going to END")
    return END


workflow = StateGraph(State)
workflow.add_node("assistant", assistant)
workflow.add_node("tools", ToolNode([check_shipping]))
workflow.add_edge(START, "assistant")
workflow.add_conditional_edges("assistant", router)
workflow.add_edge("tools", "assistant")
app = workflow.compile()

if __name__ == "__main__":
    print("=" * 40)
    print("▶ STARTING GRAPH")
    print("=" * 40)

    config = {"messages": [HumanMessage(content="Where is my order A123?")]}

    for event in app.stream(config):
        for value in event.values():
            last = value['messages'][-1]
            if last.content:  # only print if there is actual text
                print(f"\n✅ FINAL OUTPUT: {last.content}")

    print("\n" + "=" * 40)
    print("⏹ GRAPH FINISHED")
    print("=" * 40)

    print("=" * 40)
