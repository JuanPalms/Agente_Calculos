from dotenv import load_dotenv
from langgraph.graph import END, StateGraph
from graph.chains.answer_grader import answer_grader
from graph.consts import ROUTER, EXECUTE_TOOL, GENERATE
from graph.nodes import router, execute_tool, generate
from graph.state import GraphState

load_dotenv()


def route_after_router(state: GraphState) -> str:
    """
    Después del router, decide si ejecutar herramienta o declinar.

    Returns:
        str: "execute_tool" si se necesita herramienta, "end" si no tiene herramientas.
    """
    tool_name = state.get("tool_name", "none")

    if tool_name != "none":
        print(f"----- DECISIÓN: USAR HERRAMIENTA '{tool_name}' -----")
        return "execute_tool"

    print("----- DECISIÓN: SIN HERRAMIENTA DISPONIBLE, DECLINAR -----")
    return "end"


def grade_generation_and_question(state: GraphState) -> str:
    """
    Evalúa si la generación responde correctamente a la pregunta.

    Returns:
        str: "useful" si la respuesta es buena, "not useful" para reintentar.
    """
    question = state["question"]
    generation = state["generation"]
    attempts = state.get("attempts", 1)

    score = answer_grader.invoke({"question": question, "generation": generation})

    if score.binary_score:
        print("-------------GENERACIÓN RESPONDE A LA PREGUNTA------------")
        return "useful"

    print("-------------GENERACIÓN NO RESPONDE A LA PREGUNTA------------")

    # Si ya se hicieron suficientes intentos, terminar
    if attempts >= 2:
        print("-------------MÁXIMO DE INTENTOS ALCANZADO, TERMINAR------------")
        return "useful"  # Terminar aunque no sea perfecta

    return "not useful"


# --- Construcción del grafo ---

workflow = StateGraph(GraphState)

workflow.add_node(ROUTER, router)
workflow.add_node(EXECUTE_TOOL, execute_tool)
workflow.add_node(GENERATE, generate)

# Entry point
workflow.set_entry_point(ROUTER)

# Después del router: decidir si usar herramienta o ir directo a generar
workflow.add_conditional_edges(
    ROUTER,
    route_after_router,
    {
        "execute_tool": EXECUTE_TOOL,
        "end": END,  # Sin herramienta → declinar directamente
    }
)

# Después de ejecutar herramienta: siempre ir a generar
workflow.add_edge(EXECUTE_TOOL, GENERATE)

# Después de generar: evaluar calidad
workflow.add_conditional_edges(
    GENERATE,
    grade_generation_and_question,
    {
        "useful": END,
        "not useful": ROUTER,  # Reintentar desde el router
    }
)

app = workflow.compile()

app.get_graph().draw_mermaid_png(output_file_path="graph.png")
