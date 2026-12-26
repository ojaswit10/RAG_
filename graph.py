from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

from agent import NO_RUNBOOK, diagnose
from tools import PODS, describe_pod, previous_logs


class State(TypedDict):
    pod: str
    evidence: str
    diagnosis: dict | None         # None = no runbook covers it
    approved: bool


# ---------- nodes: do the work ----------
def describe(state):
    return {"evidence": describe_pod(state["pod"])}


def logs(state):
    return {"evidence": state["evidence"] + "\nLogs: " + previous_logs(state["pod"])}


def find_cause(state):
    result = diagnose(state["evidence"])                    # your RAG + LLM from agent.py
    return {"diagnosis": result.model_dump() if result else None}


def ask_human(state):
    reply = interrupt(state["diagnosis"]["fix"])            # PAUSE here, show the fix
    return {"approved": reply == "yes"}                     # runs only after resuming


def apply_fix(state):
    print("PRETEND: applying fix to", state["pod"])         # never touches a real cluster
    return {}


# ---------- deciders: choose the path ----------
def needs_logs(state):
    return "logs" if PODS[state["pod"]]["restarts"] > 0 else "find_cause"


def found_cause(state):
    return "ask_human" if state["diagnosis"] else END


def is_approved(state):
    return "apply_fix" if state["approved"] else END


# ---------- the map ----------
builder = StateGraph(State)
for node in [describe, logs, find_cause, ask_human, apply_fix]:
    builder.add_node(node.__name__, node)                   # box named after its function

builder.add_edge(START, "describe")
builder.add_conditional_edges("describe", needs_logs, ["logs", "find_cause"])
builder.add_edge("logs", "find_cause")
builder.add_conditional_edges("find_cause", found_cause, ["ask_human", END])
builder.add_conditional_edges("ask_human", is_approved, ["apply_fix", END])
builder.add_edge("apply_fix", END)

graph = builder.compile(checkpointer=InMemorySaver())       # saves the state, so it can pause


if __name__ == "__main__":
    pod = input("Which pod? ")
    if pod not in PODS:
        raise SystemExit(f"No pod called {pod}. Try: {', '.join(PODS)}")

    config = {"configurable": {"thread_id": pod}}           # which saved run this is
    result = graph.invoke({"pod": pod}, config)

    if "__interrupt__" not in result:                       # it never paused
        print(NO_RUNBOOK)
    else:
        print("\nSource:", result["diagnosis"]["source"])
        print("Cause: ", result["diagnosis"]["cause"])
        print("Fix:   ", result["diagnosis"]["fix"])
        reply = input("\nApply this fix? (yes/no) ").strip().lower()
        final = graph.invoke(Command(resume=reply), config) # continue from the pause
        print("Approved" if final["approved"] else "Rejected, nothing changed")