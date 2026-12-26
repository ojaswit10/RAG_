from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from tools import PODS, describe_pod, previous_logs


class State(TypedDict):            # the shared notebook
    pod: str
    evidence: str


def describe(state):               # node 1
    print("-> describe")
    return {"evidence": describe_pod(state["pod"])}


def logs(state):                   # node 2
    print("-> logs")
    return {"evidence": state["evidence"] + "\nLogs: " + previous_logs(state["pod"])}


def report(state):                 # node 3
    print("-> report")
    return {}                      # nothing to change


def needs_logs(state):             # decides which way to go
    if PODS[state["pod"]]["restarts"] > 0:
        return "logs"
    return "report"


builder = StateGraph(State)
builder.add_node("describe", describe)
builder.add_node("logs", logs)
builder.add_node("report", report)

builder.add_edge(START, "describe")
builder.add_conditional_edges("describe", needs_logs, ["logs", "report"])
builder.add_edge("logs", "report")
builder.add_edge("report", END)

graph = builder.compile()

for pod in ["orders-api", "report-job"]:
    print(f"\n===== {pod} =====")
    final = graph.invoke({"pod": pod})
    print(final["evidence"])