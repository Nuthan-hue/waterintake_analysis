import os
from langchain_groq import ChatGroq
# pyrefly: ignore [missing-import]
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
load_dotenv()
GROK_API_KEY = os.getenv("GROK_API_KEY")

model = ChatGroq(api_key=GROK_API_KEY, model="llama-3.1-8b-instant", max_tokens=10) # Set max_tokens to limit output length
# res = model.invoke("Hello")
# print(res.content)

class waterintakeAgent: 
    def __init__(self):
        self.history = []

    def analyse_intake(self, intake_ml):
        prompt = f"""
        You are hidration assistant. Analyse {intake_ml} ml intake
        by the person.Provide hidration status and proovide advice to improve
        hidration level. Reply in not more than 30 words.
        """
        response = model.invoke([HumanMessage(content=prompt)])
        return response.content

        
if __name__ == "__main__":
    agent = waterintakeAgent()
    intake = 1500
    feeddback = agent.analyse_intake(intake)
    print(feeddback)

# from langchain_openai import ChatOpenAI
