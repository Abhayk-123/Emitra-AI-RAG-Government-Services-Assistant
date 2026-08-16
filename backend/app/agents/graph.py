from typing import TypedDict, Annotated, List
from langgraph.graph import StateGraph, END

# 1. Define the 'State' (what the AI remembers during the chat)
class AgentState(TypedDict):
    question: str
    context: str
    answer: str
    is_verified: bool

# 2. Define a simple Node: The Analyst
def analyst_node(state: AgentState):
    # In a real app, you'd call an LLM here. 
    # For now, we simulate the logic:
    print(f"--- ANALYZING QUESTION: {state['question']} ---")
    return {"answer": "Processed explanation of the policy...", "is_verified": True}

# 3. Build the Graph
workflow = StateGraph(AgentState)

# Add our nodes
workflow.add_node("analyst", analyst_node)

# Define the flow
workflow.set_entry_point("analyst")
workflow.add_edge("analyst", END)

# Compile the graph
app_brain = workflow.compile()