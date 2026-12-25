import os
import sys
import time
import logging
from dotenv import load_dotenv
from datetime import datetime

# Desactivamos trazado interactivo y warnings de conteo de tokens antes de importar crewai
os.environ["CREWAI_TRACING_ENABLED"] = "false"
logging.getLogger("crewai.llms.base_llm").setLevel(logging.ERROR)

from crewai import Agent, Task, Crew, Process, LLM
from crewai.tools import tool

# Añadimos la raíz del proyecto al path para importar shared/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from shared.network_tools import ping_host, check_interface, get_routing_table

load_dotenv()

# 1. Envoltorio de herramientas compartidas para CrewAI
@tool("Ping Host")
def tool_ping(ip_address: str) -> str:
    """Realiza una prueba de conectividad ICMP (ping) a una dirección IP."""
    return ping_host(ip_address)

@tool("Check Interface")
def tool_check_interface(router: str, interface: str) -> str:
    """Consulta el estado físico y de protocolo de una interfaz en un router."""
    return check_interface(router, interface)

@tool("Get Routing Table")
def tool_get_routes(router: str) -> str:
    """Obtiene la tabla de enrutamiento activa de un router."""
    return get_routing_table(router)

# 2. Variable de control: mismo LLM (Gemini 3.5 Flash Lite)
gemini_llm = LLM(model="gemini/gemini-3.5-flash-lite")

# 3. Definición de los 3 Agentes (arquitectura basada en roles)
monitor_agent = Agent(
    role="Operador de Monitorización de Red",
    goal="Recopilar telemetría exacta de conectividad, interfaces y rutas del router afectado.",
    backstory="Técnico NOC especializado en ejecutar pruebas de diagnóstico inicial sobre equipos Cisco.",
    tools=[tool_ping, tool_check_interface, tool_get_routes],
    llm=gemini_llm,
    verbose=False
)

analyst_agent = Agent(
    role="Ingeniero de Redes Senior",
    goal="Identificar la causa raíz del incidente y proporcionar los comandos Cisco IOS exactos para resolverlo.",
    backstory="Experto en troubleshooting de Capa 2/3 y enrutamiento IP.",
    llm=gemini_llm,
    verbose=False
)

documenter_agent = Agent(
    role="Documentador de Operaciones NOC",
    goal="Redactar un ticket de incidencia claro y estructurado en Markdown.",
    backstory="Especialista en gestión de incidencias y documentación técnica operativa.",
    llm=gemini_llm,
    verbose=False
)

# 4. Definición de las 3 Tareas secuenciales
task_monitor = Task(
    description=(
        "Incidencia reportada: Pérdida total de conectividad hacia la subred 10.20.30.0/24 desde R1. "
        "Ejecuta ping a 10.20.30.1, comprueba la interfaz GigabitEthernet0/1 de R1 y obtén la tabla de rutas de R1."
    ),
    expected_output="Informe técnico con los resultados literales de las tres pruebas.",
    agent=monitor_agent
)

task_analyst = Task(
    description="Analiza la telemetría recopilada, determina la causa raíz exacta y especifica los comandos Cisco IOS de remediación.",
    expected_output="Diagnóstico técnico con causa raíz y secuencia de comandos Cisco IOS.",
    agent=analyst_agent,
    context=[task_monitor]
)

fecha_hoy = datetime.now().strftime("%Y-%m-%d")
anio = datetime.now().year

task_documenter = Task(
    description=(
        "Redacta el ticket final en Markdown con secciones: Resumen, Causa Raíz y Acción Recomendada. "
        f"Usa exactamente el ID de incidencia 'INC-{anio}-001' (fecha: {fecha_hoy}). "
        "No inventes otros años ni fechas."
    ),
    expected_output=f"Ticket de incidencia INC-{anio}-001 formateado en Markdown.",
    agent=documenter_agent,
    context=[task_analyst]
)

# 5. Orquestación secuencial y medición
if __name__ == "__main__":
    start_time = time.time()

    crew = Crew(
        agents=[monitor_agent, analyst_agent, documenter_agent],
        tasks=[task_monitor, task_analyst, task_documenter],
        process=Process.sequential,
        verbose=False
    )

    result = crew.kickoff()
    elapsed = time.time() - start_time

    print("\n" + "=" * 50)
    print(f"CREWAI COMPLETADO EN {elapsed:.2f} SEGUNDOS")
    print("=" * 50)
    print(result.raw)