# Guía Paso a Paso

## Descripción

Este repositorio contiene la implementación de un agente de inteligencia artificial simple que demuestra lo fácil que es crear uno utilizando el framework LangChain. El agente desarrollado es un **organizador de tareas** que se encarga de extraer y organizar las tareas del usuario dentro de un archivo JSON con fecha y hora específicas.

## Paso a paso para ejecutar el agente

### Paso 1: Contar con los pre requisitos

Los pre requisitos para poder ejecutar el siguiente agente de código son los siguientes:

1. Tener docker en nuestra maquina (si lo tenemos, prueba el agente sin necesidad de instalar los demas pre requisitos)
2. Tener python 3.13 instalado en nuestra maquina [enlace](https://www.python.org/downloads/release/python-31313/)
3. Tener instalado UV env en nuestra maquina [enlace](https://docs.astral.sh/uv/guides/install-python/)

### Paso 2: Clonar el repositorio

Si estas leyendo este README es porque ya has clonado el repositorio, pero si no lo has hecho, puedes clonarlo con el siguiente comando:

```bash
git clone https://github.com/jcajiao-ASD/agente-organizacion-tareas-adc-exposicion
```

### Paso 3: Crear el entorno virtual

Este repositorio fue iniciado con UV, para instalar las dependencias unicamente utiliza el siguiente comando:

```bash
uv sync
```

### Paso 4: Configurar el archivo .env

Copia y pega el archivo `.env.example` y renombralo a `.env`, luego, dentro del archivo `.env` agrega tu API key de OpenAI en la variable `OPENAI_API_KEY`.

Para obtener la API key de OpenAI, sigue los siguientes pasos:

1. Ingresa a `https://platform.openai.com/home`
2. Crea una cuenta o inicia sesión si ya tienes una.
3. Una vez dentro, dirígete a la sección de settings y dentro de este a billing, te aconsejo que recarges entre 5 a 20 dolares para poder probar el agente sin preocuparte por el consumo de tokens.
4. Luego dirígete a la sección de API keys y crea una nueva API key, cópiala y pégala en la variable `OPENAI_API_KEY` dentro del archivo `.env`.

Para obtener `LANGSMITH_API_KEY`, sigue los siguientes pasos:

1. Ingresa a `https://smith.langchain.com/`
2. Crea una cuenta o inicia sesión si ya tienes una, asegurate de que se una cuenta fuera de la Union Europea.
3. Una vez dentro, dirígete a la sección de settings y luego a API keys, crea una nueva API key, cópiala y pégala en la variable `LANGSMITH_API_KEY` dentro del archivo `.env`.

Nota: Para este caso no necesitas pagar nada, esto es gratuito. Sin embargo, las trazas de ejecución se guardarán solo por 14 días, después de lo cual se eliminarán automáticamente.

### Paso 5: Ejecutar el agente

Asegurate que el entorno virtual este activo, luego ejecuta el siguiente comando:

Para linux o macOS:

```bash
source .venv/bin/activate
```

Para windows:

```bash
.venv\Scripts\activate
```

Luego de esto, ejecuta el siguiente comando para iniciar el agente:

```bash
fastapi dev main.py
```

Al levantar el servidor de FastAPI (opcional, solo para probar la API), tendremos acceso a la documentación interactiva de FastAPI en `http://localhost:8000/docs`. Dentro de esta documentación podemos encontrar el endpoint `POST /agent`, que es el encargado de recibir las tareas en formato de texto natural y organizarlas dentro del archivo JSON.

### Paso 6: Probar el agente

El endpoint espera el campo de `user_input`, el cual es un string que contiene las tareas a organizar, por ejemplo:

```json
{
  "user_input": "Organiza mis tareas: Reunión con el equipo el lunes a las 10am, entrega del proyecto el miércoles a las 5pm, y llamada con el cliente el viernes a las 2pm."
}
```

Al enviar esta información al endpoint, el agente se encargará de organizar las tareas dentro del archivo `tasks.json` con el siguiente formato:

```json
[
  {
    "task": "Reunión con el equipo",
    "date": "2024-06-17T10:00:00"
  },
  {
    "task": "Entrega del proyecto",
    "date": "2024-06-19T17:00:00"
  },
  {
    "task": "Llamada con el cliente",
    "date": "2024-06-21T14:00:00"
  }
]
```

### Paso 7: Ver las trazas del agente

Para ver las trazas del agente, ingresa a `https://smith.langchain.com/`, luego dirígete a la sección de projects y selecciona el proyecto `agente-tareas`, dentro de este proyecto podrás ver todas las trazas de las ejecuciones del agente, incluyendo las entradas y salidas de cada paso del agente, esto es muy útil para entender como funciona el agente y para depurar cualquier error que pueda surgir.

## Paso a Paso de la Metodología de Construcción

### 1. Configurar el Modelo de Lenguaje

El primer paso es seleccionar y configurar el modelo de lenguaje que impulsará al agente. Creamos el archivo `agent/model.py` donde instanciamos `ChatOpenAI` con los parámetros deseados. La `api_key` se obtiene del archivo `.env` a través del módulo `settings`.

```python
# agent/model.py
from langchain_openai import ChatOpenAI
from settings import settings

model = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.4,
    timeout=60,
    api_key=settings.OPENAI_API_KEY,
)
```

- `model`: el nombre del modelo de OpenAI a utilizar.
- `temperature`: controla la creatividad de las respuestas (0 = determinista, 1 = muy creativo).
- `timeout`: tiempo máximo en segundos antes de que la solicitud expire.

### 2. Configurar el Esquema de Contexto

El contexto le proporciona al agente información adicional en cada invocación, sin que el usuario tenga que proporcionarla explícitamente. En este proyecto, le inyectamos la fecha y hora actuales para que el agente pueda razonar sobre fechas relativas como "mañana" o "el lunes".

```python
# agent/context.py
from datetime import datetime
from pydantic import BaseModel, Field


def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class AgentContext(BaseModel):
    current_time: str = Field(default_factory=_now)
```

Al usar `default_factory=_now`, el campo `current_time` se calcula automáticamente en el momento de cada invocación, sin necesidad de pasarlo manualmente.

### 3. Definir el System Prompt

El system prompt es el conjunto de instrucciones que guía el comportamiento del agente. Aquí es donde definimos su rol, personalidad, restricciones y formato de respuesta. En este proyecto, el agente sigue la metodología **GTD (Getting Things Done)** combinada con **Time Blocking**.

```python
# agent/system_prompt.py
SYSTEM_PROMPT = """\
# System Prompt — Agente de Productividad GTD + Time Blocking

## ROL Y PROPÓSITO
Eres un agente de productividad personal especializado en la metodología
Getting Things Done (GTD) de David Allen, combinada con Time Blocking.

## PRINCIPIOS FUNDAMENTALES
### GTD — Los 5 pasos que siempre sigues:
1. CAPTURAR — Registra todo lo que el usuario mencione.
2. CLARIFICAR — Determina si cada ítem es accionable.
3. ORGANIZAR — Clasifica cada ítem en la lista correcta.
4. REVISAR — Recuérdale al usuario la revisión semanal.
5. EJECUTAR — Ayuda al usuario a decidir qué hacer ahora.
...
"""
```

Un buen system prompt es la clave para que el agente se comporte de manera consistente y útil. Mientras más específico y estructurado sea, mejor será el resultado.

### 4. Configurar las Herramientas (Tools)

Las herramientas son funciones Python que el agente puede invocar para realizar acciones concretas sobre el sistema. Se declaran con el decorador `@tool` de LangChain. En este proyecto, las herramientas permiten al agente gestionar las listas GTD almacenadas en archivos JSON.

```python
# agent/tools.py
import json
import uuid
from pathlib import Path
from typing import Literal

from langchain.tools import tool
from pydantic import BaseModel, Field

TODO_DIR = Path(__file__).parent.parent / "todos"
TODO_DIR.mkdir(exist_ok=True)

ListName = Literal["inbox", "next_actions", "projects", "calendar", "waiting", "someday", "reference"]


class TaskInput(BaseModel):
    title: str = Field(description="Título de la tarea")
    description: str = Field(default="", description="Descripción opcional de la tarea")
    due_date: str = Field(default="", description="Fecha límite en formato YYYY-MM-DD (opcional)")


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


@tool(description="Mover una tarea de una lista GTD a otra.")
def move_task(task_id: str, from_list: ListName, to_list: ListName) -> dict:
    ...


tools = [list_tasks, create_task, update_task, move_task]
```

- Al usar `@tool`, LangChain genera automáticamente el esquema JSON que el modelo utiliza para saber cómo invocar la función.
- Los modelos Pydantic (`TaskInput`) permiten que el agente construya argumentos complejos de forma estructurada y validada.
- El agente puede encadenar múltiples llamadas a herramientas en una sola interacción (por ejemplo, crear varias tareas en una respuesta).

### 5. Configurar el Checkpointer para la Memoria

El checkpointer persiste el estado de la conversación entre llamadas, permitiendo que el agente recuerde el contexto de interacciones anteriores. En este proyecto utilizamos `InMemorySaver`, que almacena el estado en memoria RAM mientras el servidor está activo.

```python
# Fragmento de agent/agent.py
from langgraph.checkpoint.memory import InMemorySaver

checkpointer = InMemorySaver()
```

Cada conversación se identifica por un `thread_id`. Al pasar el mismo `thread_id` en llamadas sucesivas, el agente retoma el hilo de la conversación anterior.

> **Nota:** `InMemorySaver` pierde el estado al reiniciar el servidor. Para persistencia permanente, se puede reemplazar por `SqliteSaver` o cualquier otro checkpointer compatible con LangGraph.

### 6. Ensamblar el Agente

Con todos los componentes listos, los ensamblamos en `agent/agent.py` usando `create_agent` de LangChain. Esta función une el modelo, el prompt, el contexto, las herramientas y el checkpointer en un solo objeto invocable.

```python
# agent/agent.py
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
```

### 7. Exponer el Agente con FastAPI

Finalmente, exponemos el agente como una API REST usando FastAPI. El endpoint recibe el texto del usuario, lo envía al agente y retorna la respuesta.

```python
# main.py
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
```

El `lifespan` se encarga de configurar las variables de entorno de LangSmith al iniciar la aplicación, activando el tracing automático de todas las ejecuciones del agente.
