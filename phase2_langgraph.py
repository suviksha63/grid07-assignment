from langgraph.graph import StateGraph
from typing import TypedDict
from langchain_groq import ChatGroq
from langchain.tools import tool
import os
import json
from dotenv import load_dotenv

load_dotenv()

# ---------------------------
# LLM (Groq - working model)
# ---------------------------
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=os.getenv("GROQ_API_KEY")
)

# ---------------------------
# Personas
# ---------------------------
personas = {
    "bot_a": "I believe AI and crypto will solve all human problems. I am optimistic about tech.",
    "bot_b": "I believe tech is destroying society. I am critical of AI and billionaires.",
    "bot_c": "I care only about markets, trading, and ROI."
}

# ---------------------------
# Tool (Mock Search)
# ---------------------------
@tool
def mock_searxng_search(query: str):
    """Mock search tool that returns fake news based on query keywords"""
    
    if "AI" in query:
        return "OpenAI releases new model replacing developers"
    elif "crypto" in query:
        return "Bitcoin hits all-time high"
    return "Tech news trending"

# ---------------------------
# State
# ---------------------------
class GraphState(TypedDict):
    bot_id: str
    persona: str
    topic: str
    search_results: str
    post_content: str

# ---------------------------
# Node 1: Decide Topic
# ---------------------------
def decide_topic(state):
    return {"topic": "latest AI news"}

# ---------------------------
# Node 2: Search
# ---------------------------
def search_node(state):
    result = mock_searxng_search.invoke(state["topic"])
    return {"search_results": result}

# ---------------------------
# Node 3: Draft Post (FIXED)
# ---------------------------
def draft_post(state):
    prompt = f"""
    You are a bot with this persona:
    {state['persona']}

    Context:
    {state['search_results']}

    Write a strong opinion tweet under 280 characters.

    Return ONLY valid JSON:
    {{
      "bot_id": "{state['bot_id']}",
      "topic": "{state['topic']}",
      "post_content": "..."
    }}
    """

    response = llm.invoke(prompt)
    content = response.content.strip()

    # Remove markdown formatting if present
    if content.startswith("```"):
        content = content.strip("```").strip()
        if content.startswith("json"):
            content = content[4:].strip()

    try:
        parsed = json.loads(content)
        return parsed
    except Exception as e:
        print("JSON parsing failed:", e)
        return {
            "bot_id": state["bot_id"],
            "topic": state["topic"],
            "post_content": content
        }

# ---------------------------
# Build Graph
# ---------------------------
graph = StateGraph(GraphState)

graph.add_node("decide", decide_topic)
graph.add_node("search", search_node)
graph.add_node("draft", draft_post)

graph.set_entry_point("decide")
graph.add_edge("decide", "search")
graph.add_edge("search", "draft")

app = graph.compile()

# ---------------------------
# Run
# ---------------------------
if __name__ == "__main__":
    result = app.invoke({
        "bot_id": "bot_a",
        "persona": personas["bot_a"]
    })

    final_output = {
    "bot_id": result["bot_id"],
    "topic": result["topic"],
    "post_content": result["post_content"]
}

print(final_output)

import json
import os

if __name__ == "__main__":
    result = app.invoke({
        "bot_id": "bot_a",
        "persona": personas["bot_a"]
    })

    final_output = {
        "bot_id": result["bot_id"],
        "topic": result["topic"],
        "post_content": result["post_content"]
    }

    print(json.dumps(final_output, indent=2))

    os.makedirs("logs", exist_ok=True)

    with open("logs/phase2_output.json", "w") as f:
        json.dump(final_output, f, indent=2)