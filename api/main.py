import json
import logging
import time
import traceback
from uuid import uuid4

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from graph.graph import app as langgraph_app

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Calculator Agent API",
    description="Microservicio que expone el agente de cálculos via HTTP",
    version="0.1.0"
)


class InvokeRequest(BaseModel):
    question: str = Field(..., description="La pregunta a procesar por el agente de cálculos")
    session_id: str | None = Field(None, description="ID de sesión opcional para tracking")


class InvokeResponse(BaseModel):
    pregunta: str = Field(..., description="La pregunta original del usuario")
    respuesta: str = Field(..., description="La respuesta generada por el agente")
    herramienta_usada: str | None = Field(None, description="Herramienta utilizada (si aplica)")
    resultado_herramienta: str | None = Field(None, description="Resultado de la herramienta")


class ErrorResponse(BaseModel):
    error: str = Field(..., description="Mensaje de error")
    trace_id: str = Field(..., description="ID único para rastrear el error")


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/invoke", response_model=InvokeResponse)
async def invoke(request: InvokeRequest):
    trace_id = str(uuid4())
    start_time = time.time()

    try:
        # Preparar input para LangGraph
        graph_input = {
            "question": request.question,
            "attempts": 0,
        }

        # Invocar el agente
        result = langgraph_app.invoke(input=graph_input)

        # Calcular latency
        latency_ms = (time.time() - start_time) * 1000

        # Log en formato JSON
        log_entry = {
            "trace_id": trace_id,
            "endpoint": "/invoke",
            "latency_ms": round(latency_ms, 2),
            "question_len": len(request.question),
            "session_id": request.session_id,
            "tool_used": result.get("tool_name", "none"),
            "status": "success"
        }
        logger.info(json.dumps(log_entry))

        # Extraer respuesta
        answer = result.get("generation", "No se pudo generar una respuesta")
        question = result.get("question", request.question)
        tool_name = result.get("tool_name", "none")
        tool_result = result.get("tool_result")

        return InvokeResponse(
            pregunta=question,
            respuesta=answer,
            herramienta_usada=tool_name if tool_name != "none" else None,
            resultado_herramienta=tool_result if tool_name != "none" else None,
        )

    except Exception as e:
        latency_ms = (time.time() - start_time) * 1000

        # Log error
        error_log = {
            "trace_id": trace_id,
            "endpoint": "/invoke",
            "latency_ms": round(latency_ms, 2),
            "question_len": len(request.question),
            "session_id": request.session_id,
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc()
        }
        logger.error(json.dumps(error_log))

        raise HTTPException(
            status_code=500,
            detail={
                "error": str(e),
                "trace_id": trace_id
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
