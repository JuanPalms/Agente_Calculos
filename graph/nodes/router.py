from typing import Any, Dict

from graph.chains.router import router_chain
from graph.state import GraphState


def router(state: GraphState) -> Dict[str, Any]:
    """
    Analiza la pregunta del usuario y decide si usar una herramienta.
    """
    print("-----ROUTER: ANALIZANDO PREGUNTA-----")
    question = state["question"]
    attempts = state.get("attempts", 0)

    route = router_chain.invoke({"question": question})

    print(f"-----ROUTER: tool_name={route.tool_name}, tool_input={route.tool_input}-----")

    result = {
        "question": question,
        "tool_name": route.tool_name,
        "tool_input": route.tool_input,
        "attempts": attempts + 1,
    }

    # Si no hay herramienta disponible, pre-llenar la generación con mensaje de declinación
    if route.tool_name == "none":
        result["generation"] = (
            "No tengo herramientas disponibles para contestar esa pregunta. "
            "Solo puedo realizar operaciones de cálculo (suma, resta, multiplicación, "
            "división, potencia y módulo)."
        )

    return result
