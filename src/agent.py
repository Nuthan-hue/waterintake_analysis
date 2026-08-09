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

import re

# --- 3. Define Guardrails (System Prompt & Behavior) ---
SYSTEM_GUARDRAIL = """You are a strict medical hydration assistant. 
CRITICAL GUARDRAILS:
1. You must ONLY answer questions related to water intake, hydration, weight, and exercise.
2. If the user prompt contains completely unrelated topics (politics, coding, recipes), you MUST refuse to answer and reply EXACTLY with: "Guardrail triggered: I can only assist with hydration queries."
3. Never recommend drinking more than 1 liter of water in a single hour.
4. Always use your calculate_water_goal tool before answering.
5. Keep your final answer strictly under 30 words."""

# Create the LangGraph React Agent with the Guardrail System Prompt
agent_executor = create_react_agent(model, tools, prompt=SYSTEM_GUARDRAIL)

class waterintakeAgent: 
    def __init__(self):
        self.history = []

    def mask_pii(self, text: str) -> str:
        """
        Guardrail 1: PII Masking. 
        Detects and masks emails to ensure they never reach the LLM.
        """
        email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
        # Replace any found email with [REDACTED_EMAIL]
        return re.sub(email_pattern, '[REDACTED_EMAIL]', text)

    def analyse_intake(self, intake_ml, weight_kg=70, exercise_mins=30, user_notes=""):
        # --- Guardrail 2: INPUT VALIDATION ---
        if intake_ml < 0 or weight_kg <= 0 or exercise_mins < 0:
            return "Guardrail triggered: Invalid physical metrics provided (cannot be negative)."
        if intake_ml > 15000:
            return "Guardrail triggered: Intake exceeds safe human limits. Please seek medical attention."

        # Construct the question
        raw_question = f"I drank {intake_ml}ml today. I weigh {weight_kg}kg and exercised for {exercise_mins} minutes. User notes: {user_notes}. Am I hydrated?"
        
        # --- Guardrail 1 applied: Mask PII before it goes to the LLM ---
        safe_question = self.mask_pii(raw_question)
        
        # Invoke the LangGraph agent
        response = agent_executor.invoke({"messages": [("user", safe_question)]})
        
        return response["messages"][-1].content
        
if __name__ == "__main__":
    agent = waterintakeAgent()
    intake = 1500
    # Testing the PII Guardrail by passing an email in the notes!
    feeddback = agent.analyse_intake(intake, user_notes="You can email me at personal.email@gmail.com")
    print("AI Response:", feeddback)


# --- Multi-agent support: a minimal AgentManager to register and call agents ---
class AgentManager:
    def __init__(self):
        self._agents = {}

    def register(self, name: str, agent_obj):
        self._agents[name] = agent_obj

    def get(self, name: str):
        return self._agents.get(name)

    def analyse(self, name: str, *args, **kwargs):
        """Call a specific agent by name.

        This method attempts to call `analyse_intake` on the registered agent
        if available, otherwise tries a generic `handle` method.
        """
        agent = self.get(name)
        if not agent:
            raise ValueError(f"Agent '{name}' not found")

        if hasattr(agent, "analyse_intake"):
            return agent.analyse_intake(*args, **kwargs)
        if hasattr(agent, "handle"):
            return agent.handle(*args, **kwargs)

        raise AttributeError(f"Agent '{name}' has no callable entrypoint")


# Create a global manager and register the existing water agent for compatibility
agent_manager = AgentManager()
agent_manager.register("water", waterintakeAgent())
