from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import router as workflow_router
from .api.agents import router as agent_router
from .api.workflows import router as workflow_save_router
from .api.ws import router as ws_router
from .db.init_db import init_db

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    init_db()

app.include_router(workflow_router)
app.include_router(agent_router)
app.include_router(workflow_save_router)
app.include_router(ws_router)