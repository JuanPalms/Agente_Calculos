import os
import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_azure_ai.chat_models import AzureAIChatCompletionsModel
from pydantic import BaseModel, Field

llm = AzureAIChatCompletionsModel(
    endpoint=os.environ["AZURE_AI_ENDPOINT"],
    credential=os.environ["AZURE_AI_CREDENTIAL"],
    model=os.getenv("MODEL_NAME", "DeepSeek-V3.1"),
)


class ToolRoute(BaseModel):
    tool_name: str = Field(
        description="Nombre de la herramienta a usar: 'calculator' o 'none'"
    )
    tool_input: str = Field(
        description="JSON string con los argumentos para la herramienta, o '{}' si no se usa"
    )


def _parse_router(text: str) -> ToolRoute:
    """
    Parsea la respuesta del LLM para extraer la decisión de routing.
    Espera un JSON con tool_name y tool_input.
    """
    clean = text.strip()

    # Limpiar markdown code blocks si el LLM los incluye
    if clean.startswith("```"):
        lines = clean.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        clean = "\n".join(lines).strip()

    try:
        data = json.loads(clean)
        tool_name = data.get("tool_name", "none").strip().lower()
        tool_input = data.get("tool_input", {})

        # Validar que tool_name sea válido
        if tool_name not in ("calculator", "none"):
            tool_name = "none"

        return ToolRoute(
            tool_name=tool_name,
            tool_input=json.dumps(tool_input) if isinstance(tool_input, dict) else str(tool_input),
        )
    except (json.JSONDecodeError, AttributeError):
        # Si no se puede parsear, asumir que no necesita herramienta
        return ToolRoute(tool_name="none", tool_input="{}")


system = """Eres un router inteligente. Tu trabajo es analizar la pregunta del usuario y decidir si necesita usar la herramienta de calculadora o no. Si la pregunta del usuario no puede ser 
contestada con tus herramientas disponibles, contesta que no tienes herramientas para contestar esa pregunta.

La herramienta "calculator" soporta estas operaciones: add, subtract, multiply, divide, power, modulo.
Cada operación toma dos operandos numéricos: "a" y "b".

Responde ÚNICAMENTE con un JSON válido (sin texto adicional) con este formato:
{{"tool_name": "calculator", "tool_input": {{"operation": "add", "a": 5, "b": 3}}}}

Si la pregunta NO requiere un cálculo, responde:
{{"tool_name": "none", "tool_input": {{}}}}

Si la pregunta requiere múltiples operaciones, elige la operación principal más relevante.
"""

router_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system),
        ("human", "Pregunta del usuario: {question}"),
    ]
)

router_chain = router_prompt | llm | StrOutputParser() | _parse_router
