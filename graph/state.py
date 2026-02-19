from typing import TypedDict


class GraphState(TypedDict):
    """
    Represents the state of the calculator agent graph.

    Attributes:
        question: La pregunta del usuario.
        generation: Respuesta generada por el LLM.
        tool_name: Herramienta seleccionada por el router ("calculator" o "none").
        tool_input: JSON string con los argumentos para la herramienta.
        tool_result: Resultado de la ejecución de la herramienta.
        attempts: Número de intentos realizados (para evitar loops infinitos).
    """
    question: str
    generation: str
    tool_name: str
    tool_input: str
    tool_result: str
    attempts: int
