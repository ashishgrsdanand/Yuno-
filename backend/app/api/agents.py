from fastapi import APIRouter, HTTPException
from ..db.session import SessionLocal
from ..db.models import Agent
import uuid

router = APIRouter()

@router.post("/agents")
def create_agent(data: dict):
    db = SessionLocal()
    try:
        agent = Agent(
            id=str(uuid.uuid4()),
            name=data["name"],
            role=data["role"],
            system_prompt=data["system_prompt"]
        )

        db.add(agent)
        db.commit()

        return {"id": agent.id}
    finally:
        db.close()


@router.get("/agents")
def list_agents():
    db = SessionLocal()
    try:
        return db.query(Agent).all()
    finally:
        db.close()


@router.delete("/agents/{agent_id}")
def delete_agent(agent_id: str):
    db = SessionLocal()
    try:
        agent = db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")

        db.delete(agent)
        db.commit()
        return {"status": "deleted", "id": agent_id}
    finally:
        db.close()