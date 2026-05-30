from .base import BaseAgent

executor_agent = BaseAgent(
    "Executor Agent",
    "Execute tasks based on the plan."
)

def executor_node(state):
    task = state["input"]
    steps = planner_agent.run(task)

    return {
        "messages": state["messages"] + [f"Planner: {steps}"],
        "plan": steps
    }