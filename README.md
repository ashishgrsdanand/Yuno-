# Yuno-
AI Agent Orchestration Platform
Overview

This project is an AI agent orchestration platform where users can create AI agents, configure their behavior, visually connect them into workflows, and execute collaborative tasks.

The idea behind the project was to make agent interaction configurable and observable instead of hiding everything behind a single chatbot.

Rather than one LLM doing everything, multiple agents collaborate to solve a task step-by-step.

The platform includes:

Agent creation and configuration
Visual workflow builder
Multi-agent execution
Real-time execution logs
Workflow persistence
WebSocket-based live monitoring
Why This Approach?

For this challenge, I wanted to focus on building a system that actually works end-to-end rather than overengineering the infrastructure.

The biggest priority was:

Real agent execution
Workflow orchestration
Agent-to-agent communication
Observability

Instead of building a complex autonomous system immediately, I focused first on ensuring agents could collaborate in a predictable and debuggable way.

I used a graph-based workflow approach because workflows naturally fit node-edge execution models.

This also made it easier to visualize how agents interact.

Tech Stack
Backend
FastAPI
LangGraph
SQLite
WebSockets
Frontend
React
React Flow
Material UI
LLM
Groq API
Model: llama-3.1-8b-instant
Database
SQLite

SQLite was intentionally chosen to keep local setup simple and avoid unnecessary infrastructure complexity for this assignment.

The architecture is modular enough that PostgreSQL can be plugged in later without major code changes.

Architecture
Frontend (React + React Flow)
            |
            v
        FastAPI API Layer
            |
            v
     Workflow Execution Engine
         (LangGraph)
            |
            v
        Agent Runtime
            |
            v
        SQLite Database
            |
            v
     WebSocket Live Logs
Responsibilities

Frontend

Agent creation
Workflow building
Execution monitoring
Real-time logs

Backend

Workflow execution
Agent orchestration
State passing
Persistence
Real-time communication
Features
1. Agent Management

Users can create agents with:

Name
Role
System prompt

Each agent behaves differently depending on its instructions.

Example:

Weather Expert

Analyzes weather conditions.

Travel Planner

Creates itineraries based on weather analysis.

2. Visual Workflow Builder

The platform provides a drag-and-connect interface using React Flow.

Users can visually connect agents to define execution order.

Example:

Weather Expert
        ↓
Travel Planner

Execution follows the direction of connected nodes.

The output of one agent becomes the input for the next.

3. Multi-Agent Collaboration

Each agent receives:

User task
Previous agent output
Its role
System instructions

This allows agents to collaborate instead of acting as isolated chatbots.

For example:

Weather agent analyzes conditions
Travel planner consumes weather output
Final itinerary is generated
4. Real-Time Logs

Workflow execution is streamed in real time using WebSockets.

Instead of waiting for execution to complete, users can see:

which agent is executing
what output is generated
how information moves across the workflow

This made debugging orchestration significantly easier during development.

Example Workflow
Task
Plan a Goa trip for a rainy weekend
Agent 1 — Weather Expert

Output:

Heavy rainfall expected in Goa.
Recommend indoor activities and waterproof travel planning.
Agent 2 — Travel Planner

Output:

Day 1: Explore Panjim cafés
Day 2: Museum visits
Recommended hotels with indoor facilities
Carry rain gear
Folder Structure
backend/
│
├── app/
│   ├── agents/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── graph/
│   ├── messaging/
│   ├── services/
│   └── workers/

frontend/
│
├── src/
│   ├── components/
│   ├── pages/
│   ├── api/
│   └── styles/

The project is organized by responsibility to keep execution logic, APIs, persistence, and UI concerns separated.

Setup Instructions
Clone Repository
git clone <your-repo-url>
<!-- cd ai-agent-platform -->
Backend Setup
cd backend

python -m venv venv

venv\\Scripts\\activate

pip install -r requirements.txt

uvicorn app.main:app --reload

Backend runs at:

http://localhost:8000
Frontend Setup
cd frontend

npm install

npm run dev

Frontend runs at:

http://localhost:5173
API Endpoints
Agents
GET /agents
POST /agents
Workflows
POST /workflow/run
POST /workflows
Real-Time Logs
WS /ws/logs