import os
import json
from dotenv import load_dotenv
from pprint import pprint

load_dotenv()

from graph.chains.router import router_chain, ToolRoute
from graph.chains.generation import generation_chain
from graph.chains.answer_grader import answer_grader, GradeAnswer
from tools.calculator import calculator


# --- Tests de la herramienta de calculadora (sin LLM) ---

def test_calculator_add():
    result = calculator("add", 5, 3)
    assert result["result"] == 8

def test_calculator_subtract():
    result = calculator("subtract", 10, 4)
    assert result["result"] == 6

def test_calculator_multiply():
    result = calculator("multiply", 7, 6)
    assert result["result"] == 42

def test_calculator_divide():
    result = calculator("divide", 20, 4)
    assert result["result"] == 5.0

def test_calculator_divide_by_zero():
    result = calculator("divide", 10, 0)
    assert "error" in result

def test_calculator_unknown_operation():
    result = calculator("sqrt", 9, 0)
    assert "error" in result


# --- Tests de chains (requieren LLM — Azure AI Foundry) ---

def test_router_chain_needs_calculator():
    """El router debe detectar que se necesita la calculadora."""
    route: ToolRoute = router_chain.invoke(
        {"question": "Cuánto es 1523 multiplicado por 47?"}
    )
    assert route.tool_name == "calculator"
    tool_input = json.loads(route.tool_input)
    assert "operation" in tool_input
    assert "a" in tool_input
    assert "b" in tool_input
    pprint(f"Router output: tool_name={route.tool_name}, tool_input={route.tool_input}")


def test_router_chain_no_tool_needed():
    """El router debe detectar que NO se necesita herramienta."""
    route: ToolRoute = router_chain.invoke(
        {"question": "Cuál es la capital de Francia?"}
    )
    assert route.tool_name == "none"
    pprint(f"Router output: tool_name={route.tool_name}")


def test_generation_chain_with_tool_result():
    """La cadena de generación debe producir una respuesta usando el resultado de la herramienta."""
    tool_result = json.dumps({"operation": "multiply", "a": 1523, "b": 47, "result": 71581})
    generation = generation_chain.invoke({
        "question": "Cuánto es 1523 multiplicado por 47?",
        "tool_result": tool_result,
    })
    pprint(generation)
    assert "71581" in generation or "71,581" in generation or "71.581" in generation


def test_generation_chain_without_tool():
    """La cadena de generación debe responder directamente cuando no hay herramienta."""
    generation = generation_chain.invoke({
        "question": "Cuál es la capital de Francia?",
        "tool_result": "No se usó herramienta",
    })
    pprint(generation)
    assert "París" in generation or "Paris" in generation


def test_answer_grader_yes():
    """El evaluador debe aprobar una respuesta que sí aborda la pregunta."""
    res: GradeAnswer = answer_grader.invoke({
        "question": "Cuánto es 5 + 3?",
        "generation": "El resultado de 5 + 3 es 8."
    })
    assert res.binary_score


def test_answer_grader_no():
    """El evaluador debe rechazar una respuesta que no aborda la pregunta."""
    res: GradeAnswer = answer_grader.invoke({
        "question": "Cuánto es 5 + 3?",
        "generation": "La pizza de pepperoni se hace con harina, tomate y pepperoni."
    })
    assert not res.binary_score
