# AGENTE_CALCULOS - Agente de Calculos

Agente de tool calling construido con LangGraph, expuesto como microservicio FastAPI y desplegado en Azure Container Apps.

Clasifica la pregunta del usuario, selecciona la herramienta adecuada (actualmente una calculadora basica), ejecuta la operacion y genera una respuesta en lenguaje natural. Disenado para evolucionar hacia simulaciones financieras mas complejas.

## Arquitectura

```
[START] → ROUTER → (condicional) → EXECUTE_TOOL → GENERATE → (condicional) → [END]
                  ↓ tool=none                                 ↓ not useful
                  → [END]                                     → ROUTER (retry)
```

**Nodos:**
- `router` — LLM analiza la pregunta y decide herramienta + argumentos (JSON)
- `execute_tool` — Ejecuta la herramienta seleccionada del registry
- `generate` — Genera respuesta en lenguaje natural usando el resultado de la herramienta

**Herramientas disponibles:**
- `calculator` — Operaciones: add, subtract, multiply, divide, power, modulo

## Stack tecnologico

| Componente | Tecnologia |
|---|---|
| Framework de agente | LangGraph (StateGraph) |
| LLM | DeepSeek-V3.1 via Azure AI Foundry |
| API | FastAPI + Uvicorn |
| Contenedor | Docker (python:3.10-slim) |
| Despliegue | Azure Container Apps |
| Observabilidad | LangSmith + JSON logging con trace_id |

## Estructura del proyecto

```
AGENTE_CALCULOS/
├── api/
│   ├── __init__.py
│   └── main.py                  # FastAPI: /health, POST /invoke
├── graph/
│   ├── __init__.py
│   ├── consts.py                # ROUTER, EXECUTE_TOOL, GENERATE
│   ├── state.py                 # GraphState(TypedDict): question, generation, tool_name, tool_input, tool_result, attempts
│   ├── graph.py                 # StateGraph con edges condicionales y logica de retry
│   ├── chains/
│   │   ├── __init__.py
│   │   ├── router.py            # prompt | llm | StrOutputParser | _parse_router (JSON→ToolRoute)
│   │   ├── generation.py        # prompt | llm | StrOutputParser
│   │   └── answer_grader.py     # prompt | llm | StrOutputParser | _parse_answer (yes/no→bool)
│   └── nodes/
│       ├── __init__.py
│       ├── router.py            # Invoca router chain, escribe tool_name/tool_input
│       ├── tool_executor.py     # TOOL_REGISTRY dict, ejecuta herramienta con JSON args
│       └── generate.py          # Genera respuesta con question + tool_result
├── tools/
│   ├── __init__.py
│   └── calculator.py            # dict→dict interface, 6 operaciones
├── main.py                      # Script de prueba standalone
├── Dockerfile
├── docker-compose.yml           # Puerto externo: 8003
├── deployment_cli.sh            # Deploy a Azure Container Apps (app: agente-calculos)
├── requirements.txt
└── .env
```

## API

### GET /health
```json
{"status": "ok"}
```

### POST /invoke

**Request:**
```json
{
  "question": "Cuanto es 1523 multiplicado por 47?",
  "session_id": "opcional-para-tracking"
}
```

**Response:**
```json
{
  "pregunta": "Cuanto es 1523 multiplicado por 47?",
  "respuesta": "El resultado de multiplicar 1523 por 47 es 71,581.",
  "herramienta_usada": "calculator",
  "resultado_herramienta": "{\"operation\": \"multiply\", \"a\": 1523, \"b\": 47, \"result\": 71581}"
}
```

## Variables de entorno

| Variable | Descripcion | Valor por defecto |
|---|---|---|
| `AZURE_AI_ENDPOINT` | Endpoint Azure AI Foundry | - |
| `AZURE_AI_CREDENTIAL` | API key de Azure AI Foundry | - |
| `MODEL_NAME` | Modelo LLM | DeepSeek-V3.1 |
| `LANGSMITH_API_KEY` | API key de LangSmith | - |
| `LANGSMITH_TRACING` | Habilitar tracing | true |
| `LANGSMITH_PROJECT` | Nombre del proyecto en LangSmith | Calculator-Agent-Profuturo |

## Ejecucion

### Docker Compose (local)
```bash
docker compose up -d --build
# Servicio disponible en http://localhost:8003
curl http://localhost:8003/health
``
## Agregar nuevas herramientas

1. Crear funcion en `tools/` con interface `(**kwargs) -> dict`
2. Registrarla en `TOOL_REGISTRY` en `graph/nodes/tool_executor.py`
3. Actualizar el system prompt en `graph/chains/router.py` para que el LLM conozca la nueva herramienta

