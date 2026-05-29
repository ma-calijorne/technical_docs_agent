from google.adk.agents import Agent
from vertexai.agent_engines import AdkApp

from .prompts import SYSTEM_INSTRUCTION
from .tools import search_technical_documents


root_agent = Agent(
    name="technical_document_assistant",
    model="gemini-2.5-flash",
    description=(
        "Assistente técnico para consulta, explicação e rastreabilidade "
        "de documentos técnicos de uma mineradora."
    ),
    instruction=SYSTEM_INSTRUCTION,
    tools=[search_technical_documents],
)

# Objeto de entrada para Agent Engine / Reasoning Engine.
agent_engine = AdkApp(agent=root_agent)
