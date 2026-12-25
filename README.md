# TFG-AGENTES-RED

**Estudio y aplicación de agentes de inteligencia artificial para la gestión de redes mediante frameworks open source**

Repositorio oficial del Trabajo de Fin de Grado en **Ingeniería Telemática** (Escuela Politécnica Superior, Universidad de Alcalá — curso 2026-2027).

* **Autor:** Ricardo Bohoyo Sánchez
* **Tutora:** Elisa Sánchez Rojas
* **Repositorio:** https://github.com/RicardoBohoyo/TFG-AGENTES-RED

---

## Objetivo y casos prácticos

El proyecto evalúa de forma incremental si los sistemas multiagente basados en LLM pueden automatizar tareas de resolución de incidencias (*troubleshooting*) y operación en redes (NetOps / AIOps).

| Caso práctico | Carpeta | Arquitectura | Framework(s) | Escenario de red | Objetivo | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Caso Práctico 1** | [`caso1_comparativa/`](./caso1_comparativa/) | Pipeline lineal secuencial (A → B → C) | LangGraph, CrewAI y AutoGen | Pérdida de conectividad hacia `10.20.30.0/24` en `R1` (`GigabitEthernet0/1` `administratively down`) | Línea base comparativa: medir latencia, estabilidad (`N = 5`), precisión diagnóstica (RCA) y fricción de API | Completado |
| **Caso Práctico 2** | `caso2_dag/` | Grafo Acíclico Dirigido (DAG) con triaje y paralelismo (*fan-out / fan-in*) | LangGraph | Alerta de degradación de servicio con síntomas ambiguos (Capa 2 vs. Capa 3) | Clasificar el incidente, bifurcar sondeos en paralelo y correlacionar hallazgos | En desarrollo |
| **Caso Práctico 3** | `caso3_dinamico/` | Grafo dinámico cíclico con validación y auditoría | LangGraph | Propuesta de comandos de remediación sobre infraestructura crítica | Incorporar un agente auditor que evalúe seguridad e impacto antes de autorizar cambios | Pendiente |

---

## Estructura del repositorio

```text
TFG-AGENTES-RED/
├── caso1_comparativa/
│   ├── README.md                  # Guía detallada del Caso Práctico 1
│   ├── benchmark_caso1.py         # Batería automatizada de N = 5 ejecuciones por framework
│   ├── pipeline_langgraph.py      # Implementación con LangGraph (grafo de estados)
│   ├── pipeline_crewai.py         # Implementación con CrewAI (roles y tareas)
│   └── pipeline_autogen.py        # Implementación con AutoGen (chat grupal)
├── caso2_dag/                     # Caso Práctico 2 (en desarrollo)
├── caso3_dinamico/                # Caso Práctico 3 (pendiente)
├── shared/
│   ├── __init__.py
│   └── network_tools.py           # Primitivas CLI simuladas de R1 (Cisco IOS)
├── generar_grafica.py             # Generación de la gráfica comparativa de latencia
├── figura_6_1_latencia.png        # Gráfica de resultados del Caso Práctico 1 (N = 5)
├── requirements.txt               # Dependencias fijadas del entorno Python
├── .gitignore                     # Exclusión de venv/, .env, .crewai/ y __pycache__/
└── README.md                      # Este archivo
```

> **Nota de seguridad:** Los archivos y carpetas locales `.env`, `venv/`, `.crewai/` y `__pycache__/` están excluidos del control de versiones mediante `.gitignore`. Nunca subas tu clave `GOOGLE_API_KEY` al repositorio.

---

## Stack tecnológico

* **Lenguaje y entorno:** Python 3.11 sobre Windows 11 (PowerShell) con entorno virtual `venv`.
* **Modelo de lenguaje (LLM):** `gemini-3.5-flash-lite` (Google AI Studio), variable de control común en los tres frameworks.
* **Gestión de credenciales:** `python-dotenv` (`GOOGLE_API_KEY`).
* **Frameworks comparados:**
  * **LangGraph:** `langgraph`, `langchain-core`, `langchain-google-genai`.
  * **CrewAI:** `crewai v1.15.52` (integración vía LiteLLM).
  * **AutoGen:** `autogen-agentchat v0.7.5`, `autogen-ext[openai]`.

---

## Puesta en marcha desde cero (Windows 11 / PowerShell)

1. **Clonar el repositorio y entrar en la carpeta:**
   ```powershell
   git clone [https://github.com/RicardoBohoyo/TFG-AGENTES-RED.git](https://github.com/RicardoBohoyo/TFG-AGENTES-RED.git)
   cd TFG-AGENTES-RED
   ```

2. **Crear y activar el entorno virtual (Python 3.11):**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   *(Si PowerShell bloquea la ejecución de scripts, ejecuta antes: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.)*

3. **Instalar las dependencias:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configurar la clave de la API de Google AI Studio:**
   Crea un archivo llamado `.env` en la raíz del proyecto (`TFG-AGENTES-RED/.env`) con el siguiente contenido:
   ```text
   GOOGLE_API_KEY=tu_clave_de_google_ai_studio
   ```

5. **Comprobar las herramientas de red simuladas:**
   Ejecuta este comando desde la raíz para verificar que `shared/network_tools.py` responde correctamente antes de lanzar ningún agente:
   ```powershell
   python -c "from shared.network_tools import ping_host, check_interface, get_routing_table; print('=== PING ===\n' + ping_host('10.20.30.1')); print('\n=== INTERFAZ ===\n' + check_interface('R1', 'GigabitEthernet0/1')); print('\n=== RUTAS ===\n' + get_routing_table('R1'))"
   ```

---

## Ejecución rápida (Caso Práctico 1)

Lanza siempre los comandos **desde la raíz del repositorio** (`TFG-AGENTES-RED/`) con `(venv)` activo para que Python resuelva correctamente el módulo `shared`:

```powershell
# Ejecución individual de cada framework
python caso1_comparativa\pipeline_langgraph.py
python caso1_comparativa\pipeline_crewai.py
python caso1_comparativa\pipeline_autogen.py

# Batería comparativa automatizada (N = 5 por framework)
python caso1_comparativa\benchmark_caso1.py
```

Para ver la arquitectura, ejemplos de salida y solución de incidencias de interoperabilidad, consulta la guía específica en [`caso1_comparativa/README.md`](./caso1_comparativa/README.md).

---

## Resumen de resultados — Caso Práctico 1 (`N = 5`)

| Dimensión | LangGraph | CrewAI (`v1.15.52`) | AutoGen (`agentchat v0.7.5`) |
| :--- | :---: | :---: | :---: |
| **Latencia media (`N = 5`)** | **2,80 s** | 8,93 s | 7,18 s |
| **Desviación típica (`σ`)** | **± 0,37 s** | ± 4,42 s | ± 3,20 s |
| **Rango (Mín. – Máx.)** | 2,40 – 3,40 s | 5,99 – 16,64 s | 3,94 – 11,49 s |
| **Diferencia relativa** | 1,00x (línea base) | +218,9 % (3,19x) | +156,4 % (2,56x) |
| **Llamadas efectivas al LLM** | 2 | 3 | 3 turnos (sin reflexión) |
| **Precisión diagnóstica (RCA)** | Alta (exacta) | Media-Alta | Alta (exacta) |
| **Fricción de integración API** | Nula | Baja | Alta (`thought_signature`) |

![Comparativa de latencia media por framework (N = 5)](figura_6_1_latencia.png)

LangGraph reduce la latencia media en un **61,0 %** frente a AutoGen y en un **68,6 %** frente a CrewAI, con una desviación típica significativamente menor, lo que valida su selección como framework principal para los Casos Prácticos 2 y 3.

---

## Uso académico

Proyecto desarrollado con fines académicos en la Universidad de Alcalá (
