# pyrefly: ignore [missing-import]
from fastapi import FastAPI 
from pydantic import BaseModel
from src.agent import waterintakeAgent
from src.database import log_intake, get_intake_history, get_user_profile
from src.my_logger import log_message, log_error
app = FastAPI()

agent = waterintakeAgent()

class WaterIntakeRequest(BaseModel):
    user_id: str
    intake_ml: int
    weight_kg: float = 70.0
    exercise_mins: int = 30

@app.post("/log-intake")
async def log_water_intake(request: WaterIntakeRequest):
    try:
        # Save intake AND user weight to database
        log_intake(request.user_id, request.intake_ml, request.weight_kg, request.exercise_mins)
        # Pass the user's actual weight and exercise data to the agent
        feedback = agent.analyse_intake(request.intake_ml, request.weight_kg, request.exercise_mins)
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

@app.get("/user/{userId}")
async def get_user(userId: str):
    try:
        user = get_user_profile(userId)
        if user:
            return user
        return {"message": "User not found"}
    except Exception as e:
        log_error(f"Error retrieving user: {e}")
        return {"message": "Error retrieving user"}
