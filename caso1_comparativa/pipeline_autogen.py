import asyncio
import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_agentchat.conditions import MaxMessageTermination
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo

# Añadimos la raíz del proyecto al path para importar shared/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from shared.network_tools import ping_host, check_interface, get_routing_table

load_dotenv()

# 1. Cliente LLM apuntando al endpoint compatible de Gemini (variable de control)
model_client = OpenAIChatCompletionClient(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GOOGLE_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    model_info=ModelInfo(
        vision=False,
        function_calling=True,
        json_output=True,
        family="gemini",
        structured_output=True,
    ),
)

# 2. Definición de los 3 Agentes conversacionales
# reflect_on_tool_use=False evita reenviar el functionCall sin thought_signature a Gemini 3.5
monitor_agent = AssistantAgent(
    name="MonitorAgent",
    model_client=model_client,
    tools=[ping_host, check_interface, get_routing_table],
    reflect_on_tool_use=False,
    system_message=(
        "Eres un operador de monitorización NOC. Ejecuta las herramientas disponibles para comprobar "
        "ping a 10.20.30.1, la interfaz GigabitEthernet0/1 de R1 y la tabla de rutas de R1."
    ),
)

analyst_agent = AssistantAgent(
    name="AnalystAgent",
    model_client=model_client,
    system_message=(
        "Eres un ingeniero de redes senior. A partir de los datos del MonitorAgent, "
        "identifica la causa raíz exacta del problema e indica los comandos Cisco IOS para solucionarlo."
    ),
)

fecha_hoy = datetime.now().strftime("%Y-%m-%d")
anio = datetime.now().year

documenter_agent = AssistantAgent(
    name="DocumenterAgent",
    model_client=model_client,
    system_message=(
        "Eres un documentador NOC. A partir del diagnóstico del AnalystAgent, redacta únicamente "
        "un ticket de incidencia breve y estructurado en Markdown con: Resumen, Causa Raíz y Acción Recomendada. "
        f"Usa exactamente el ID de incidencia 'INC-{anio}-001' (fecha: {fecha_hoy}). "
        "No inventes otros años ni fechas."
    ),
)
# 3. Orquestación lineal secuencial (1 mensaje inicial + 3 turnos de agentes = 4 mensajes)
async def main():
    start_time = time.time()

    team = RoundRobinGroupChat(
        participants=[monitor_agent, analyst_agent, documenter_agent],
        termination_condition=MaxMessageTermination(max_messages=4),
    )

    task = "Incidencia reportada: Pérdida total de conectividad hacia la subred 10.20.30.0/24 desde R1."
    result = await team.run(task=task)

    elapsed = time.time() - start_time
    await model_client.close()

    print("\n" + "=" * 50)
    print(f"AUTOGEN COMPLETADO EN {elapsed:.2f} SEGUNDOS")
    print("=" * 50)
    print(result.messages[-1].content)

if __name__ == "__main__":
    asyncio.run(main())