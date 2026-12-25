import os
import sys
import time
from datetime import datetime
from typing import TypedDict
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END

# Añadimos la raíz del proyecto al path para importar shared/
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from shared.network_tools import ping_host, check_interface, get_routing_table

load_dotenv()

# 1. Definición del estado compartido del grafo
class NetworkPipelineState(TypedDict):
    incident_report: str
    raw_telemetry: str
    diagnosis: str
    final_ticket: str

# 2. Inicialización del LLM (variable de control: Gemini 3.5 Flash Lite)
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# 3. Definición de los 3 agentes (nodos del pipeline lineal)
def monitor_node(state: NetworkPipelineState) -> dict:
    """Agente 1: Ejecuta sondeos en la red y recopila telemetría bruta."""
    print("[1/3] Agente Monitor ejecutando pruebas de red...")
    ping_res = ping_host("10.20.30.1")
    iface_res = check_interface("R1", "GigabitEthernet0/1")
    route_res = get_routing_table("R1")
    
    telemetry = f"Incidencia: {state['incident_report']}\n{ping_res}\n{iface_res}\n{route_res}"
    return {"raw_telemetry": telemetry}

def analyst_node(state: NetworkPipelineState) -> dict:
    """Agente 2: Analiza la telemetría y determina la causa raíz y solución."""
    print("[2/3] Agente Analista diagnosticando causa raíz...")
    prompt = (
        "Eres un ingeniero de redes senior. Analiza los siguientes datos de telemetría, "
        "identifica la causa raíz exacta del problema e indica el comando Cisco IOS para solucionarlo:\n\n"
        f"{state['raw_telemetry']}"
    )
    response = llm.invoke(prompt)
    return {"diagnosis": response.text}

def documenter_node(state: NetworkPipelineState) -> dict:
    """Agente 3: Redacta un ticket estructurado para el equipo de operaciones."""
    print("[3/3] Agente Documentador generando ticket de incidencia...")
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    anio = datetime.now().year
    prompt = (
        "Eres un operador de NOC. Redacta un ticket de incidencia breve y estructurado en Markdown "
        "(con Resumen, Causa Raíz y Acción Recomendada). "
        f"Usa exactamente el ID de incidencia 'INC-{anio}-001' (fecha: {fecha_hoy}). "
        "No inventes otros años ni fechas.\n\n"
        f"Diagnóstico:\n{state['diagnosis']}"
    )
    response = llm.invoke(prompt)
    return {"final_ticket": response.text}

# 4. Construcción y compilación del grafo lineal (A -> B -> C)
workflow = StateGraph(NetworkPipelineState)
workflow.add_node("monitor", monitor_node)
workflow.add_node("analyst", analyst_node)
workflow.add_node("documenter", documenter_node)

workflow.add_edge(START, "monitor")
workflow.add_edge("monitor", "analyst")
workflow.add_edge("analyst", "documenter")
workflow.add_edge("documenter", END)

app = workflow.compile()

# 5. Ejecución y medición de métricas básicas
if __name__ == "__main__":
    start_time = time.time()
    
    initial_state = {
        "incident_report": "Pérdida total de conectividad hacia la subred de servidores 10.20.30.0/24 desde R1."
    }
    
    result = app.invoke(initial_state)
    elapsed = time.time() - start_time
    
    print("\n" + "=" * 50)
    print(f"EJECUCIÓN COMPLETADA EN {elapsed:.2f} SEGUNDOS")
    print("=" * 50)
    print(result["final_ticket"])