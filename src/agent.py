import os
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from dotenv import load_dotenv

load_dotenv()
GROK_API_KEY = os.getenv("GROK_API_KEY")

# --- 1. Define your external tool here ---
@tool
def calculate_water_goal(weight_kg: float, exercise_minutes: int) -> float:
    """Calculates the daily water intake goal in ml based on weight and exercise."""
    base_water = weight_kg * 35 # 35ml per kg of body weight
    exercise_water = (exercise_minutes / 30) * 350 # Add 350ml per 30 mins of exercise
    return base_water + exercise_water

# --- 2. Initialize Model & Tools ---
model = ChatGroq(api_key=GROK_API_KEY, model="llama-3.1-8b-instant")
tools = [calculate_water_goal]

# --- 3. Create the LangGraph React Agent ---
# This replaces the older AgentExecutor approach
agent_executor = create_react_agent(model, tools)

class waterintakeAgent: 
    def __init__(self):
        self.history = []

    def analyse_intake(self, intake_ml, weight_kg=70, exercise_mins=30):
        question = f"I drank {intake_ml}ml today. I weigh {weight_kg}kg and exercised for {exercise_mins} minutes. Am I hydrated? Use your tools to calculate my goal before answering. Keep the final answer under 30 words."
        
        # Invoke the LangGraph agent
        response = agent_executor.invoke({"messages": [("user", question)]})
        
        # The agent returns a dictionary with a list of messages. We want the content of the very last message.
        return response["messages"][-1].content

        
if __name__ == "__main__":
    agent = waterintakeAgent()
    intake = 1500
    feeddback = agent.analyse_intake(intake)
    print("AI Response:", feeddback)
