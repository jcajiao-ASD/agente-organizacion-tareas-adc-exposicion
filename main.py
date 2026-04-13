from fastapi import FastAPI, APIRouter
from agent.agent import agent
from lifespan import lifespan

app = FastAPI(lifespan=lifespan)

router = APIRouter(prefix="/agent")


@router.post("/")
async def interact_with_agent(user_input: str):
    response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": user_input}]},
        {"configurable": {"thread_id": "1"}},
    )
    return response


app.include_router(router)
