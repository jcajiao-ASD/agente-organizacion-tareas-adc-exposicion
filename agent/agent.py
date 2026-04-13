from langchain.agents import create_agent
from agent.model import model
from agent.system_prompt import SYSTEM_PROMPT
from agent.context import AgentContext
from agent.tools import tools
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    system_prompt=SYSTEM_PROMPT,
    model=model,
    context_schema=AgentContext,
    tools=tools,
    checkpointer=InMemorySaver(),
)
