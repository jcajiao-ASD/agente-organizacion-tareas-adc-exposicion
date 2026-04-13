from langchain_openai import ChatOpenAI
from settings import settings

model = ChatOpenAI(
    model="gpt-5.4-nano",
    temperature=0.4,
    timeout=60,
    api_key=settings.OPENAI_API_KEY,
)
