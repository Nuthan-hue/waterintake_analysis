# pyrefly: ignore [missing-import]
from fastapi import FastAPI 
from pydantic import BaseModel
from src.agent import waterintakeAgent
from src.database import log_intake, get_intake_history
from src.my_logger import log_message, log_error
app = FastAPI()

agent = waterintakeAgent()

class WaterIntakeRequest(BaseModel):
    user_id: str
    intake_ml: int

@app.post("/log-intake")
async def log_water_intake(request: WaterIntakeRequest):
    try:
        log_intake(request.user_id, request.intake_ml)
        feedback = agent.analyse_intake(request.intake_ml)
        log_message(f"feedback for {request.user_id}: {feedback} with {request.intake_ml} ml intake")
        return {"message": "Intake logged successfully", "feedback": feedback}
    except Exception as e:
        log_error(f"Error logging intake: {e}")
        return {"message": "Error logging intake"}

@app.get("/history/{userId}")
async def get_water_intake_history(userId: str):
    try:
        entries = get_intake_history(userId)
        log_message(f"Retrieved history for {userId}")
        return entries
    except Exception as e:
        log_error(f"Error retrieving history: {e}")
        return {"message": "Error retrieving history"}
