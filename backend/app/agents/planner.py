from .base import BaseAgent

planner_agent = BaseAgent(
    "Planner Agent",
    "Break tasks into steps."
)

def planner_node(state):
    task = state["input"]
    steps = planner_agent.run(task)

    return {
        "messages": state["messages"] + [f"Planner: {steps}"],
        "plan": steps
    }