"""
Herramienta de calculadora simple.

Diseñada para ser reemplazada en el futuro por una llamada a un MCP.
La interfaz (entrada dict → salida dict) se mantiene estable para
facilitar esa migración.
"""

from typing import Any


SUPPORTED_OPERATIONS = {
    "add": lambda a, b: a + b,
    "subtract": lambda a, b: a - b,
    "multiply": lambda a, b: a * b,
    "divide": lambda a, b: a / b if b != 0 else None,
    "power": lambda a, b: a ** b,
    "modulo": lambda a, b: a % b if b != 0 else None,
}


def calculator(operation: str, a: float, b: float) -> dict[str, Any]:
    """
    Ejecuta una operación aritmética entre dos números.

    Args:
        operation: Nombre de la operación (add, subtract, multiply, divide, power, modulo).
        a: Primer operando.
        b: Segundo operando.

    Returns:
        dict con claves: operation, a, b, result (o error).
    """
    operation = operation.strip().lower()

    if operation not in SUPPORTED_OPERATIONS:
        return {
            "error": f"Operación desconocida: '{operation}'. "
                     f"Operaciones soportadas: {list(SUPPORTED_OPERATIONS.keys())}"
        }

    result = SUPPORTED_OPERATIONS[operation](a, b)

    if result is None:
        return {"error": "División por cero"}

    return {
        "operation": operation,
        "a": a,
        "b": b,
        "result": result,
    }
