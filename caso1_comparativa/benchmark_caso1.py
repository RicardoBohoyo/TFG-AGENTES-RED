import re
import statistics
import subprocess
import sys

N_RUNS = 5

SCRIPTS = [
    ("LangGraph", "caso1_comparativa/pipeline_langgraph.py"),
    ("CrewAI",    "caso1_comparativa/pipeline_crewai.py"),
    ("AutoGen",   "caso1_comparativa/pipeline_autogen.py"),
]

# Busca el patrón "EN X.XX SEGUNDOS" en la salida de consola
PATRON_TIEMPO = re.compile(r"EN\s+([\d.,]+)\s+SEGUNDOS", re.IGNORECASE)

resultados = {}

for nombre, ruta in SCRIPTS:
    print(f"\n{'='*50}")
    print(f"Benchmarking {nombre} ({N_RUNS} ejecuciones)...")
    print(f"{'='*50}")
    tiempos = []

    for i in range(1, N_RUNS + 1):
        print(f"  [{i}/{N_RUNS}] Ejecutando {ruta}...", end=" ", flush=True)
        proc = subprocess.run(
            [sys.executable, ruta],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        salida = proc.stdout + "\n" + proc.stderr
        match = PATRON_TIEMPO.search(salida)

        if match:
            t = float(match.group(1).replace(",", "."))
            tiempos.append(t)
            print(f"{t:.2f} s")
        else:
            print("ERROR (no se encontró el tiempo)")
            print(salida[-400:])

    resultados[nombre] = tiempos

print("\n" + "="*68)
print(f"RESUMEN BENCHMARK CASO PRÁCTICO 1 (N = {N_RUNS})")
print("="*68)
print(f"{'Framework':<12} | {'Media':>8} | {'Desv. típ.':>10} | {'Mín.':>8} | {'Máx.':>8} | Ejecuciones")
print("-"*68)

for nombre, tiempos in resultados.items():
    if not tiempos:
        print(f"{nombre:<12} | Sin datos")
        continue
    media = statistics.mean(tiempos)
    desv = statistics.stdev(tiempos) if len(tiempos) > 1 else 0.0
    t_min = min(tiempos)
    t_max = max(tiempos)
    lista_str = ", ".join(f"{t:.2f}" for t in tiempos)
    print(f"{nombre:<12} | {media:6.2f} s | {desv:8.2f} s | {t_min:6.2f} s | {t_max:6.2f} s | [{lista_str}]")

print("="*68)
