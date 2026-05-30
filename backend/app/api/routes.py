import asyncio
import json
import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..agents.base import BaseAgent
from ..api.ws import broadcast
from ..db.session import SessionLocal
from ..db.models import Agent, Message, Workflow

router = APIRouter()

class WorkflowGraph(BaseModel):
    nodes: list
    edges: list
    input: str = ""


import re


def get_agent_for_label(db, label: str):
    valid_agents = db.query(Agent).filter(Agent.name != "", Agent.system_prompt != "").order_by(Agent.name).all()
    if not label:
        return valid_agents[0] if valid_agents else db.query(Agent).first()

    agent_row = db.query(Agent).filter(Agent.name == label).first()
    if agent_row:
        return agent_row

    agent_row = db.query(Agent).filter(Agent.role == label).first()
    if agent_row:
        return agent_row

    match = re.match(r"Agent\s+(\d+)", label)
    if match and valid_agents:
        index = int(match.group(1)) - 1
        if 0 <= index < len(valid_agents):
            return valid_agents[index]

    return valid_agents[0] if valid_agents else db.query(Agent).first()


def build_runtime_agent(agent_row):
    return BaseAgent(agent_row.name, agent_row.system_prompt, role=agent_row.role)


def build_graph_maps(nodes, edges):
    node_map = {node["id"]: node for node in nodes if node.get("id") is not None}
    incoming = {node_id: 0 for node_id in node_map}
    outgoing = {node_id: [] for node_id in node_map}

    for edge in edges:
        source = edge.get("source")
        target = edge.get("target")
        if source in outgoing and target is not None:
            outgoing[source].append(target)
        if target in incoming:
            incoming[target] += 1

    start_nodes = [node_id for node_id, count in incoming.items() if count == 0]
    if not start_nodes and node_map:
        min_incoming = min(incoming.values())
        start_nodes = [node_id for node_id, count in incoming.items() if count == min_incoming]
    return node_map, outgoing, start_nodes


async def run_agent_node(node, state, db, workflow_id=None):
    label = node.get("data", {}).get("label", "Agent")
    agent_row = get_agent_for_label(db, label)
    if not agent_row:
        raise HTTPException(status_code=400, detail="No agent available for workflow execution")

    runtime_agent = build_runtime_agent(agent_row)
    current_context = "None"
    if state['messages']:
        last_message = state['messages'][-1]
        current_context = f"{last_message['sender']} → {last_message['receiver']}: {last_message['content']}"

    task_section = state['input'].strip() or "No task provided."

    # Override known agent prompts to enforce strict workflows.
    prompt_role_key = (runtime_agent.role or runtime_agent.name or "").lower()
    if "weather expert" in prompt_role_key or "weather" in prompt_role_key:
        runtime_agent.system_prompt = (
            "You analyze weather and produce travel-relevant insights only. "
            "Never ask questions. Always provide recommendations useful for travel planning."
        )
    elif "travel planner" in prompt_role_key or "planner" in prompt_role_key:
        runtime_agent.system_prompt = (
            "You are a travel planner. Use previous weather analysis to create a practical itinerary. "
            "Never ask questions and never restart conversation."
        )

    prompt = f"""
You are participating in an AI multi-agent workflow.

AGENT NAME:
{runtime_agent.name}

ROLE:
{runtime_agent.role}

SYSTEM INSTRUCTIONS:
{runtime_agent.system_prompt}

WORKFLOW TASK:
{task_section}

PREVIOUS AGENT OUTPUT:
{current_context}

STRICT RULES:
1. You MUST perform only your assigned role.
2. NEVER ask questions.
3. NEVER behave like a chatbot.
4. NEVER restart the conversation.
5. If previous output exists, continue from it.
6. Produce output useful for the next agent.
7. Be concise and action-oriented.

EXAMPLES:

Bad:
"How can I help you?"

Bad:
"What would you like to do?"

Bad:
"Can you provide more details?"

Good Weather Agent:
"Heavy rainfall expected in Goa. Recommend indoor attractions and waterproof travel planning."

Good Travel Planner:
"Based on rainy weather:
Day 1: Café hopping
Day 2: Indoor sightseeing
Recommended hotel zones: Panjim"

Now execute your role only.
"""

    from anyio import to_thread
    response = await to_thread.run_sync(runtime_agent.run, prompt)

    message = Message(
        id=str(uuid.uuid4()),
        sender=runtime_agent.name,
        receiver="workflow",
        content=response,
        workflow_id=workflow_id,
        created_at=datetime.utcnow(),
    )
    db.add(message)
    db.commit()

    await broadcast({
        "sender": runtime_agent.name,
        "receiver": "workflow",
        "content": response,
    })

    return response


async def execute_graph(graph, input_text="", workflow_id=None):
    db = SessionLocal()
    try:
        nodes = graph.get("nodes", [])
        edges = graph.get("edges", [])
        node_map, outgoing, start_nodes = build_graph_maps(nodes, edges)
        if not start_nodes:
            start_nodes = list(node_map.keys())

        state = {"input": input_text, "messages": []}
        queue = list(start_nodes)
        visited = set()

        while queue:
            node_id = queue.pop(0)
            if node_id in visited:
                continue
            visited.add(node_id)
            node = node_map.get(node_id)
            if not node:
                continue

            try:
                output = await run_agent_node(node, state, db, workflow_id)
            except Exception as err:
                error_message = f"Workflow execution failed at node {node_id}: {err}"
                print(error_message)
                await broadcast({
                    "sender": "runtime",
                    "receiver": "workflow",
                    "content": error_message,
                })
                return {"error": str(err)}

            state["messages"].append({"sender": node.get("data", {}).get("label", "Agent"), "receiver": "workflow", "content": output})

            for next_id in outgoing.get(node_id, []):
                if next_id not in visited:
                    queue.append(next_id)

        return state
    except Exception as err:
        error_message = f"Workflow execution failed: {err}"
        print(error_message)
        await broadcast({
            "sender": "runtime",
            "receiver": "workflow",
            "content": error_message,
        })
        return {"error": str(err)}
    finally:
        db.close()


@router.post("/workflow/run")
async def run_workflow(graph: WorkflowGraph):
    asyncio.create_task(execute_graph(graph.dict(), graph.input))
    return {"status": "started"}


@router.post("/workflow/run/{workflow_id}")
async def run_saved_workflow(workflow_id: str, input: str = ""):
    db = SessionLocal()
    try:
        wf = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        if not wf:
            raise HTTPException(status_code=404, detail="Workflow not found")
        payload = {"nodes": json.loads(wf.graph).get("nodes", []), "edges": json.loads(wf.graph).get("edges", []), "input": input}
        asyncio.create_task(execute_graph(payload, input, workflow_id))
        return {"status": "started", "workflow_id": workflow_id}
    finally:
        db.close()


@router.get("/messages")
def get_messages():
    db = SessionLocal()
    try:
        messages = db.query(Message).order_by(Message.created_at.desc()).limit(200).all()
        return [
            {
                "sender": m.sender,
                "receiver": m.receiver,
                "content": m.content,
                "workflow_id": m.workflow_id,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ]
    finally:
        db.close()


@router.delete("/messages")
def clear_messages():
    db = SessionLocal()
    try:
        deleted = db.query(Message).delete()
        db.commit()
        return {"status": "cleared", "deleted": deleted}
    finally:
        db.close()
