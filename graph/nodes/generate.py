from typing import Any, Dict

from graph.chains.generation import generation_chain
from graph.state import GraphState


def generate(state: GraphState) -> Dict[str, Any]:
    """
    Genera la respuesta final usando el LLM, incorporando el resultado
    de la herramienta si se usó una.
    """
    print("-----GENERAR-----")
    question = state["question"]
    tool_result = state.get("tool_result", "No se usó herramienta")

    generation = generation_chain.invoke({
        "question": question,
        "tool_result": tool_result,
    })

    return {**state, "generation": generation}
