import matplotlib.pyplot as plt

frameworks = ['LangGraph', 'CrewAI\n(v1.15.52)', 'AutoGen\n(agentchat v0.7.5)']
medias = [2.80, 8.93, 7.18]
desv = [0.37, 4.42, 3.20]
colores = ['#1a73e8', '#f9ab00', '#ea4335']

fig, ax = plt.subplots(figsize=(7.2, 4.4))
barras = ax.bar(
    frameworks, medias, yerr=desv, capsize=6,
    color=colores, width=0.48, edgecolor='black', linewidth=0.7,
    error_kw=dict(ecolor='black', lw=1.2, capthick=1.2)
)

ax.set_ylabel('Latencia media de ejecución (segundos)', fontsize=11, fontweight='bold')
ax.set_title('Comparativa de latencia media por framework (N = 5)', fontsize=12, fontweight='bold', pad=14)
ax.set_ylim(0, 16)
ax.grid(axis='y', linestyle='--', alpha=0.5)
ax.set_axisbelow(True)

for barra, m, d in zip(barras, medias, desv):
    etiqueta = f'{m:.2f} ± {d:.2f} s'.replace('.', ',')
    ax.annotate(etiqueta,
                xy=(barra.get_x() + barra.get_width() / 2, m + d),
                xytext=(0, 6),
                textcoords="offset points",
                ha='center', va='bottom', fontsize=10, fontweight='bold')

plt.tight_layout()
plt.savefig('figura_6_1_latencia.png', dpi=300)
print("OK - Gráfica con barras de error (N=5) generada")
