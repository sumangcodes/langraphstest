# LangGraph Agent Project

A LangGraph-based AI agent that uses tools to answer user queries. This project provides two variants: one using local Ollama and one using Google Gemini API.

## Project Files

| File                                           | Description                              |
| ---------------------------------------------- | ---------------------------------------- |
| [gemini_agent-local.py](gemini_agent-local.py) | Agent using local Ollama (Mistral model) |
| [gemini_agent.py](gemini_agent.py)             | Agent using Google Gemini API            |
| [list_models.py](list_models.py)               | Utility to list available models         |
| [test_key.py](test_key.py)                     | Test Google API key configuration        |
| [test_llm.py](test_llm.py)                     | Test LLM functionality                   |

## Requirements

- Python 3.10+
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- LangChain packages

### For local variant (`gemini_agent-local.py`)

- [Ollama](https://ollama.ai/) installed locally
- Pull the Mistral model: `ollama pull mistral`

### For Gemini variant (`gemini_agent.py`)

- Google API key set in `.env` file as `GOOGLE_API_KEY`

## Installation

```bash
pip install langchain langchain-core langgraph langchain-ollama google-generativeai python-dotenv
```

## Usage

### Running the local agent (Ollama/Mistral)

```bash
python gemini_agent-local.py
```

### Running the Gemini agent

```bash
python gemini_agent.py
```

## How It Works

1. **State Management**: Uses LangGraph's `StateGraph` with a simple state containing messages
2. **Assistant Node**: Invokes the LLM with conversation history
3. **Tool Node**: Executes tools when the model decides to use them
4. **Router**: Determines flow - if tool call detected, routes to tools; otherwise ends

### Available Tools

- `check_shipping(order_id: str)` — Returns shipping status for a given order ID

### Example Query

```
Where is my order A123?
```

The agent will:

1. Receive the user message
2. Decide if a tool call is needed
3. Call `check_shipping` with "A123"
4. Return the result: "The status of order A123 is: In Transit"

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   START     │────▶│  ASSISTANT  │────▶│    END      │
└─────────────┘     └─────────────┘     └─────────────┘
                       │       │
                       │       ▼
                       │    ┌─────────────┐
                       │────│    TOOLS    │────▶
                          └─────────────┘
```

The graph loops back from Tools to Assistant after tool execution.
