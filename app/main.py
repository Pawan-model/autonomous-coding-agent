from fastapi import FastAPI, HTTPException
from app.api.schemas import AgentRequest,AgentResponse
from app.agents.agent import ask_agent

app=FastAPI()

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/agent",response_model=AgentResponse)
def run_agent(request:AgentRequest):
    try:
        result=ask_agent(request.user_request,request.repository_path)
    except Exception:
        raise HTTPException(status_code=500, detail="Agent execution failed")
    result["events"]=[event.to_dict() for event in result["events"]]

    return result