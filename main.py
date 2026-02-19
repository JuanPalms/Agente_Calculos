from dotenv import load_dotenv
from graph.graph import app

load_dotenv()

if __name__ == "__main__":
    print("CALCULATOR AGENT - PROFUTURO")

    result = app.invoke(input={
        "question": "Cuánto es 1523 multiplicado por 47?",
        "attempts": 0
    })
    print(result)

    print("\n--- Segunda prueba (sin herramienta) ---")
    result2 = app.invoke(input={
        "question": "Cuál es la capital de Francia?",
        "attempts": 0
    })
    print(result2)
