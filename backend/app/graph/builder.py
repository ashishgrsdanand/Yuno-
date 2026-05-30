from langgraph.graph import StateGraph, END
from ..agents.planner import planner_node
from ..agents.executor import executor_node

def build_graph():
    graph = StateGraph(dict)

    graph.add_node("planner", planner_node)
    graph.add_node("executor", executor_node)

    graph.set_entry_point("planner")

    graph.add_edge("planner", "executor")
    graph.add_edge("executor", END)

    return graph.compile()