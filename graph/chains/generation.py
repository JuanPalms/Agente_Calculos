import os
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_azure_ai.chat_models import AzureAIChatCompletionsModel

llm = AzureAIChatCompletionsModel(
    endpoint=os.environ["AZURE_AI_ENDPOINT"],
    credential=os.environ["AZURE_AI_CREDENTIAL"],
    model=os.getenv("MODEL_NAME", "DeepSeek-V3.1"),
)

prompt = ChatPromptTemplate.from_messages([
    ("system",
     "Eres un asistente útil y preciso. Responde SIEMPRE en español.\n"
     "Se te proporciona la pregunta del usuario y el resultado de una herramienta de cálculo.\n"
     "Usa el resultado de la herramienta para formular una respuesta clara y completa.\n"
     "Si no se usó herramienta (resultado vacío), responde directamente a la pregunta.\n"
     "Sé conciso, claro y evita inventar datos."),
    ("human",
     "PREGUNTA:\n{question}\n\n"
     "RESULTADO DE LA HERRAMIENTA:\n{tool_result}\n\n"
     "RESPUESTA (en español):")
])

generation_chain = prompt | llm | StrOutputParser()
