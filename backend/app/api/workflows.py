from fastapi import APIRouter
from ..db.session import SessionLocal
from ..db.models import Workflow
import uuid, json

router = APIRouter()

@router.post("/workflows")
def save_workflow(data: dict):
    db = SessionLocal()

    wf = Workflow(
        id=str(uuid.uuid4()),
        name="workflow",
        graph=json.dumps(data)
    )

    db.add(wf)
    db.commit()

    return {"id": wf.id}