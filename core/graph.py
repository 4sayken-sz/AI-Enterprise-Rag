import os
import sys
from typing import TypedDict, List

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from engine import get_ensemble_retriever, llm

from langgraph.graph import StateGraph, START, END

class GraphState(TypedDict):
    question: str
    context: list
    generation: str

def retrieve_node(state: GraphState):
    print(" -> [NODE] Executing 'retrieve'...")
    question = state["question"]
    
    retriever = get_ensemble_retriever()
    documents = retriever.invoke(question)
    
    print(f"    Retrieved {len(documents)} context chunks.")
    return {"context": documents}

def generate_node(state: GraphState):
    print(" -> [NODE] Executing 'generate'...")
    question = state["question"]
    documents = state["context"]

    formatted_context = "\n\n---\n\n".join([doc.page_content for doc in documents])

    instruction_prompt = (
        "You are an Automated Incident Resolution Copilot for a Senior Engineering Team. "
        "Analyze the user's query and respond according to these two modes:\n\n"
        "MODE 1 - ARCHITECTURE QUESTION: If the user is asking how a component works (e.g., 'What does the crawler do?'), "
        "explain its purpose, inputs, and outputs based on the provided codebase context.\n\n"
        "MODE 2 - INCIDENT DIAGNOSIS: If the user provides an error log, traceback, or describes a bug, "
        "use the historical post-mortems and codebase to diagnose it. Provide a bolded 'Root Cause Analysis' and a specific 'Code Fix'.\n\n"
        "RULES: Rely strictly on the context provided. Do not hallucinate external features.\n\n"
        f"CONTEXT:\n{formatted_context}"
    )

    combined_content = f"{instruction_prompt}\n\nUSER QUERY:\n{question}"

    messages = [
        {"role": "user", "content": combined_content}
    ]

    response = llm.invoke(messages)
    
    return {"generation": response.content}

def build_graph():
    workflow = StateGraph(GraphState)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("generate", generate_node)
    workflow.add_edge(START, "retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    return workflow.compile()

if __name__ == "__main__":
    app = build_graph()
    inputs = {"question": "What does the crawler do?"}
    print(app.invoke(inputs)["generation"])