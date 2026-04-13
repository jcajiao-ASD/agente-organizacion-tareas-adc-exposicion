from datetime import datetime
from pydantic import BaseModel, Field


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class AgentContext(BaseModel):
    current_time: str = Field(default_factory=_now)
