import os
from typing import Annotated, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
from langchain_ollama import ChatOllama          # ← pip install langchain-ollama
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode


# ── Tool definition ──────────────────────────────────────────────────────────

@tool
def check_shipping(order_id: str):
    """Provides the shipping status for a specific order ID."""
    print(f"\n🔧 TOOL RUNNING: check_shipping called with order_id = '{order_id}'")
    database = {"A123": "In Transit", "B456": "Delivered"}
    status = database.get(order_id, "Order ID not found")
    result = f"The status of order {order_id} is: {status}"
    print(f"🔧 TOOL RESULT: {result}")
    return result


# ── State ────────────────────────────────────────────────────────────────────

class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


# ── Model (local Ollama) ─────────────────────────────────────────────────────

tools = [check_shipping]

# Point to your local Ollama server (default port 11434)
model = ChatOllama(
    model="mistral",          # must match what you pulled: `ollama pull mistral`
    base_url="http://localhost:11434",
    temperature=0,
).bind_tools(tools)            # ← tells the model it CAN call tools


# ── Nodes ────────────────────────────────────────────────────────────────────

def assistant(state: State):
    print(f"\n🤖 ASSISTANT NODE RUNNING — {len(state['messages'])} message(s) on whiteboard")
    response: AIMessage = model.invoke(state["messages"])   # pass full history
    print(f"🤖 Mistral replied. Tool calls: {bool(response.tool_calls)}")
    return {"messages": [response]}


def router(state: State):
    print("\n🔀 ROUTER CHECKING...")
    last = state["messages"][-1]

    # AIMessage carries .tool_calls when the model wants to use a tool
    if isinstance(last, AIMessage) and last.tool_calls:
        print("🔀 Tool call found! → going to TOOLS node")
        return "tools"

    print("🔀 No tool call → going to END")
    return END


# ── Graph ────────────────────────────────────────────────────────────────────

workflow = StateGraph(State)
workflow.add_node("assistant", assistant)
workflow.add_node("tools", ToolNode(tools))
workflow.add_edge(START, "assistant")
workflow.add_conditional_edges("assistant", router)
workflow.add_edge("tools", "assistant")   # after tool runs → back to assistant
app = workflow.compile()


# ── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 40)
    print("▶  STARTING GRAPH  (Ollama / Mistral)")
    print("=" * 40)

    config = {"messages": [HumanMessage(content="Where is my order A123?")]}

    for event in app.stream(config):
        for value in event.values():
            last = value["messages"][-1]
            if last.content:
                print(f"\n✅ OUTPUT: {last.content}")

    print("\n" + "=" * 40)
    print("⏹  GRAPH FINISHED")
    print("=" * 40)