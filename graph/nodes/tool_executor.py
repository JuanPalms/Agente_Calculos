import json
from typing import Any, Dict

from graph.state import GraphState
from tools.calculator import calculator


# Registro de herramientas disponibles.
# Al migrar a MCP, basta reemplazar la función aquí.
TOOL_REGISTRY = {
    "calculator": calculator,
}


def execute_tool(state: GraphState) -> Dict[str, Any]:
    """
    Ejecuta la herramienta seleccionada por el router.
    """
    tool_name = state["tool_name"]
    tool_input_raw = state.get("tool_input", "{}")

    print(f"-----EXECUTE_TOOL: {tool_name}-----")

    try:
        tool_input = json.loads(tool_input_raw) if isinstance(tool_input_raw, str) else tool_input_raw
    except json.JSONDecodeError:
        tool_result = {"error": f"No se pudo parsear tool_input: {tool_input_raw}"}
        return {**state, "tool_result": json.dumps(tool_result, ensure_ascii=False)}

    tool_fn = TOOL_REGISTRY.get(tool_name)
    if tool_fn is None:
        tool_result = {"error": f"Herramienta '{tool_name}' no encontrada"}
        return {**state, "tool_result": json.dumps(tool_result, ensure_ascii=False)}

    try:
        result = tool_fn(**tool_input)
    except TypeError as e:
        result = {"error": f"Argumentos inválidos para '{tool_name}': {e}"}

    tool_result_str = json.dumps(result, ensure_ascii=False)
    print(f"-----EXECUTE_TOOL resultado: {tool_result_str}-----")

    return {**state, "tool_result": tool_result_str}
