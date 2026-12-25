\# Caso Práctico 1: Comparativa de frameworks en pipeline lineal



Banco de pruebas comparativo que ejecuta exactamente el mismo escenario de \*troubleshooting\* en tres frameworks open source (\*\*LangGraph\*\*, \*\*CrewAI\*\* y \*\*AutoGen\*\*) usando como variable de control común el modelo \*\*`gemini-3.5-flash-lite`\*\*.



> Antes de ejecutar estos scripts, completa la instalación del entorno virtual y del archivo `.env` siguiendo el \[`README.md` principal](../README.md).



\---



\## 1. Escenario de red e incidente



Se emula un enrutador de borde Cisco IOS (\*\*R1\*\*) con dos subredes:



\* \*\*Subred de gestión (`192.168.1.0/24`):\*\* interfaz `GigabitEthernet0/0` (`192.168.1.1/24`, operativa).

\* \*\*Subred de servidores (`10.20.30.0/24`):\*\* interfaz `GigabitEthernet0/1` (`10.20.30.1/24`, \*\*`administratively down/down`\*\*).



\*\*Alerta inicial:\*\* 100 % de pérdida de paquetes ICMP hacia `10.20.30.0/24`. El sistema debe verificar el fallo en Capa 3 (`ping`), inspeccionar la interfaz, correlacionar la ausencia de la ruta conectada `C` en la tabla de rutas y generar un ticket Markdown con los comandos Cisco IOS de remediación (`no shutdown`).



\### Herramientas simuladas (`shared/network\_tools.py`)



Para obtener pruebas deterministas sin máquinas virtuales ni emuladores pesados, las primitivas CLI se implementan en Python puro y pueden sustituirse en el futuro por SSH real (`Netmiko` / `Scrapli`) sin alterar la lógica de los agentes:



\* `ping\_host(ip\_address: str) -> str`

\* `check\_interface(router: str, interface: str) -> str`

\* `get\_routing\_table(router: str) -> str`



\---



\## 2. Arquitectura y adaptación por framework



El pipeline divide responsabilidades en tres agentes secuenciales inspirados en un NOC:



1\. \*\*Agente Monitor (Observación):\*\* recopila la telemetría bruta mediante las tres funciones de `shared/network\_tools.py`.

2\. \*\*Agente Analista (Diagnóstico y RCA):\*\* correlaciona la telemetría entre capas, determina la causa raíz y redacta los comandos Cisco IOS de solución.

3\. \*\*Agente Documentador (Síntesis ITSM):\*\* transforma el diagnóstico en un ticket Markdown con estructura fija (\*Resumen\*, \*Causa Raíz\* y \*Acción Recomendada\*).



| Archivo | Framework | Cómo se orquesta el flujo |

| :--- | :--- | :--- |

| `pipeline\_langgraph.py` | \*\*LangGraph\*\* | `StateGraph` lineal (`START -> monitor -> analyst -> documenter -> END`) sobre un `TypedDict` (`NetworkPipelineState`: `incident\_report`, `raw\_telemetry`, `diagnosis`, `final\_ticket`). `monitor\_node` es código determinista (no llama al LLM). |

| `pipeline\_crewai.py` | \*\*CrewAI (`v1.15.52`)\*\* | Objetos `Agent` y `Task` en `Process.sequential`, encadenados con `context=\[task\_monitor]`. Las primitivas se envuelven con `@tool` y se asignan solo al agente monitor. |

| `pipeline\_autogen.py` | \*\*AutoGen (`agentchat v0.7.5`)\*\* | Tres `AssistantAgent` en `RoundRobinGroupChat` con condición de parada determinista `MaxMessageTermination(max\_messages=4)` (alerta inicial + 1 turno por agente). |



\---



\## 3. Guía paso a paso de ejecución



> \*\*Importante:\*\* Ejecuta todos los comandos desde la \*\*raíz del repositorio (`TFG-AGENTES-RED/`)\*\*, no desde dentro de `caso1\_comparativa/`, para que Python encuentre el paquete `shared`.



\### Paso 1: Validar las herramientas simuladas



```powershell

python -c "from shared.network\_tools import ping\_host, check\_interface, get\_routing\_table; print('=== PING ===\\n' + ping\_host('10.20.30.1')); print('\\n=== INTERFAZ ===\\n' + check\_interface('R1', 'GigabitEthernet0/1')); print('\\n=== RUTAS ===\\n' + get\_routing\_table('R1'))"

```



Salida esperada:



```text

=== PING ===

PING 10.20.30.1: 5 packets transmitted, 0 received, 100% packet loss.



=== INTERFAZ ===

Router: R1 | Interfaz: GigabitEthernet0/1 | Estado: administratively down/down | IP: 10.20.30.1/24 | Errores: 0



=== RUTAS ===

Tabla de enrutamiento de R1:

C 192.168.1.0/24 is directly connected, GigabitEthernet0/0

S\* 0.0.0.0/0 \[1/0] via 192.168.1.254

```



\### Paso 2: Ejecutar un prototipo individual



```powershell

python caso1\_comparativa\\pipeline\_langgraph.py

python caso1\_comparativa\\pipeline\_crewai.py

python caso1\_comparativa\\pipeline\_autogen.py

```



Ejemplo de salida real en consola (`pipeline\_langgraph.py`):



````text

==================================================

EJECUCIÓN COMPLETADA EN 2.81 SEGUNDOS

==================================================

\# Ticket de Incidencia: INC-2026-001



\* \*\*Fecha:\*\* 2026-12-25

\* \*\*Sistema Afectado:\*\* R1 (Interfaz GigabitEthernet0/1 – IP: 10.20.30.1/24)

\* \*\*Gravedad:\*\* Alta



\## Resumen

Pérdida del 100% de conectividad en la subred de servidores (10.20.30.0/24). Los pings fallan y la interfaz no procesa tráfico debido a que se encuentra en estado `administratively down/down`.



\## Causa Raíz

La interfaz `GigabitEthernet0/1` del router R1 fue deshabilitada manualmente mediante el comando `shutdown`, impidiendo que la ruta conectada (`C`) se instale en la tabla de enrutamiento (FIB/RIB).



\## Acción Recomendada

Habilitar la interfaz ejecutando los siguientes comandos en la CLI de Cisco IOS:



```cisco

R1> enable

R1# configure terminal

R1(config)# interface GigabitEthernet0/1

R1(config-if)# no shutdown

R1(config-if)# end

R1# write memory

```

