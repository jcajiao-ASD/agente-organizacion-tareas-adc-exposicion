import json
import uuid
from pathlib import Path
from typing import Literal

from langchain.tools import tool
from pydantic import BaseModel, Field

TODO_DIR = Path(__file__).parent.parent / "todos"
TODO_DIR.mkdir(exist_ok=True)

ListName = Literal[
    "inbox",
    "next_actions",
    "projects",
    "calendar",
    "waiting",
    "someday",
    "reference",
]

TASK_LIST_NAMES = list(ListName.__args__)


def _load_list(list_name: str) -> list:
    file_path = TODO_DIR / f"{list_name}.json"
    if not file_path.exists():
        return []
    return json.loads(file_path.read_text(encoding="utf-8"))


def _save_list(list_name: str, tasks: list):
    file_path = TODO_DIR / f"{list_name}.json"
    file_path.write_text(
        json.dumps(
            tasks,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


@tool(description="Listar las tareas de una lista GTD.")
def list_tasks(list_name: ListName) -> list:
    return _load_list(list_name)


class TaskInput(BaseModel):
    title: str = Field(description="Título de la tarea")
    description: str = Field(default="", description="Descripción opcional de la tarea")
    due_date: str = Field(
        default="", description="Fecha límite en formato YYYY-MM-DD (opcional)"
    )


@tool(description="Agregar una tarea a una lista GTD.")
def create_task(list_name: ListName, task: TaskInput) -> dict:
    tasks = _load_list(list_name)

    new_task = {
        "id": str(uuid.uuid4()),
        "title": task.title,
        "description": task.description,
        "due_date": task.due_date,
    }

    tasks.append(new_task)

    _save_list(list_name, tasks)

    return new_task


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, description="Nuevo título de la tarea")
    description: str | None = Field(
        default=None, description="Nueva descripción de la tarea"
    )
    due_date: str | None = Field(
        default=None, description="Nueva fecha límite en formato YYYY-MM-DD"
    )


@tool(description="Actualizar una tarea en una lista GTD.")
def update_task(list_name: ListName, task_id: str, updates: TaskUpdate) -> dict:
    tasks = _load_list(list_name)

    changes = updates.model_dump(exclude_none=True)
    for task in tasks:
        if task["id"] == task_id:
            task.update(changes)
            _save_list(list_name, tasks)
            return task

    raise ValueError(f"Tarea con ID {task_id} no encontrada en la lista {list_name}")


@tool(description="Mover una tarea de una lista GTD a otra.")
def move_task(task_id: str, from_list: ListName, to_list: ListName) -> dict:
    from_tasks = _load_list(from_list)
    to_tasks = _load_list(to_list)

    for task in from_tasks:
        if task["id"] == task_id:
            from_tasks.remove(task)
            to_tasks.append(task)
            _save_list(from_list, from_tasks)
            _save_list(to_list, to_tasks)
            return task

    raise ValueError(f"Tarea con ID {task_id} no encontrada en la lista {from_list}")


tools = [list_tasks, create_task, update_task, move_task]
