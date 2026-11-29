"""Genera el informe técnico ilustrado de hurto a personas en Boyacá."""

from pathlib import Path
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "informe_tecnico_boyaca.pdf"
SALIDAS = ROOT / "salidas"

NAVY = "#10263F"
BLUE = "#2D6CDF"
TEAL = "#12A89D"
GOLD = "#F3B544"
CORAL = "#E76F51"
INK = "#172B4D"
MUTED = "#63758B"
PALE = "#F2F6FA"
GRID = "#DCE5EE"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.titleweight": "bold",
    "axes.labelcolor": MUTED,
    "text.color": INK,
    "axes.edgecolor": GRID,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
})


def read_csv(name):
    return pd.read_csv(SALIDAS / name)


monthly = read_csv("hurtos_boyaca_mensual.csv")
municipal = read_csv("hurtos_boyaca_municipio_resumen.csv")
means = read_csv("hurtos_boyaca_medios.csv")
gender = read_csv("hurtos_boyaca_genero.csv")
age = read_csv("hurtos_boyaca_edad.csv")
metrics = read_csv("modelos_boyaca_metricas.csv")
clusters = read_csv("clustering_boyaca_municipios.csv")
profiles = read_csv("clustering_boyaca_perfiles.csv")
eval_k = read_csv("clustering_boyaca_evaluacion.csv")

N = int(monthly.HURTOS.sum())
active = int(municipal.HURTOS.gt(0).sum())
municipal = municipal.sort_values("HURTOS", ascending=False)
top3 = municipal.head(3)
share_top3 = 100 * top3.HURTOS.sum() / N
armed = int(means.loc[means.MEDIO.isin(["ARMA BLANCA / CORTOPUNZANTE", "ARMA DE FUEGO"]), "HURTOS"].sum())


def page_base(title, section, page, subtitle=None):
    fig = plt.figure(figsize=(8.27, 11.69), facecolor="white")
    fig.text(.075, .955, "BOYACÁ  /  ANÁLISIS DE DATOS 2025", color=BLUE, fontsize=8, weight="bold")
    fig.text(.075, .915, title, color=NAVY, fontsize=23, weight="bold", va="top")
    if subtitle:
        fig.text(.075, .875, subtitle, color=MUTED, fontsize=9.5, va="top")
        rule_y = .842
    else:
        rule_y = .875
    fig.add_artist(plt.Line2D([.075, .925], [rule_y, rule_y], color=GRID, lw=1))
    fig.text(.075, .035, "Informe técnico · Hurto a personas · Boyacá", color=MUTED, fontsize=7.5)
    fig.text(.925, .035, f"{page:02d}  /  09", color=MUTED, fontsize=7.5, ha="right")
    fig.text(.925, .955, section.upper(), color=MUTED, fontsize=7.5, ha="right")
    return fig


def add_text(fig, x, y, heading, body, width=0.82, size=10):
    fig.text(x, y, heading, color=NAVY, fontsize=12, weight="bold", va="top")
    chars = max(22, int(126 * width * 9 / size))
    wrapped = "\n".join(textwrap.fill(line, width=chars, subsequent_indent="  ") if line else ""
                        for line in body.splitlines())
    fig.text(x, y - .035, wrapped, color=INK, fontsize=size, va="top", linespacing=1.55)


def card(fig, x, y, w, h, value, label, accent=BLUE):
    ax = fig.add_axes([x, y, w, h])
    ax.axis("off")
    patch = FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.02,rounding_size=0.04",
                           facecolor=PALE, edgecolor="none", transform=ax.transAxes)
    ax.add_patch(patch)
    ax.add_patch(FancyBboxPatch((0, .05), .025, .9, boxstyle="round,pad=0,rounding_size=0.02",
                                facecolor=accent, edgecolor="none", transform=ax.transAxes))
    ax.text(.1, .6, value, fontsize=20, weight="bold", color=NAVY, va="center", transform=ax.transAxes)
    ax.text(.1, .23, label, fontsize=8.5, color=MUTED, va="center", transform=ax.transAxes)


def chart_axes(fig, box):
    ax = fig.add_axes(box)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.grid(axis="y", color=GRID, lw=.7, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, pad=6)
    return ax


OUT.parent.mkdir(parents=True, exist_ok=True)
with PdfPages(OUT, metadata={
    "Title": "Informe técnico: hurto a personas en Boyacá, 2025",
    "Author": "Proyecto de ciencia de datos y aprendizaje automático",
    "Subject": "Análisis descriptivo, modelos de conteo y segmentación municipal",
}) as pdf:
    # 1. Portada
    fig = plt.figure(figsize=(8.27, 11.69), facecolor=NAVY)
    fig.add_artist(plt.Circle((.88, .88), .26, color="#193959", transform=fig.transFigure))
    fig.add_artist(plt.Circle((.91, .81), .13, color="#214A72", transform=fig.transFigure))
    fig.text(.09, .91, "INFORME TÉCNICO", color="#65D5CD", fontsize=10, weight="bold")
    fig.text(.09, .79, "Hurto a\npersonas en\nBoyacá", color="white", fontsize=38, weight="bold", linespacing=1.12, va="top")
    fig.text(.095, .54, "Análisis descriptivo · Modelos de conteo ·\nPerfiles municipales", color="#D1DFEE", fontsize=14, linespacing=1.6, va="top")
    fig.add_artist(plt.Line2D([.095, .43], [.42, .42], color=TEAL, lw=3))
    fig.text(.095, .37, "PERIODO ANALIZADO", color="#65D5CD", fontsize=8, weight="bold")
    fig.text(.095, .33, "1 enero — 31 diciembre 2025", color="white", fontsize=13)
    fig.text(.095, .22, f"{N:,}".replace(",", "."), color="white", fontsize=32, weight="bold")
    fig.text(.095, .18, "registros agregados · Boyacá", color="#D1DFEE", fontsize=10)
    fig.text(.095, .07, "Documento de sustentación técnica  |  Noviembre 2026", color="#AFC3D9", fontsize=8)
    pdf.savefig(fig, facecolor=NAVY); plt.close(fig)

    # 2. Resumen ejecutivo
    fig = page_base("Hallazgos principales", "Resumen ejecutivo", 2,
                    "Una lectura territorial y temporal de los registros disponibles para el año 2025.")
    card(fig, .075, .72, .19, .09, f"{N:,}".replace(",", "."), "registros contabilizados", BLUE)
    card(fig, .285, .72, .19, .09, str(active), "municipios con registros", TEAL)
    card(fig, .495, .72, .19, .09, f"{share_top3:.1f}%", "concentrado en 3 municipios", GOLD)
    card(fig, .705, .72, .22, .09, f"{armed/N*100:.1f}%", "arma de fuego o blanca", CORAL)
    add_text(fig, .075, .66, "Lectura ejecutiva",
             f"Los registros se concentran en Tunja, Sogamoso y Duitama: juntos reúnen {share_top3:.1f}% del total. Julio fue el mes con más registros (339) y abril el de menos (227). La tasa departamental calculada con población municipal DANE 2025 es 256,4 por cada 100.000 habitantes.", size=10)
    add_text(fig, .075, .49, "Qué permite concluir",
             "El conjunto describe hechos registrados y su distribución territorial. Las métricas del modelo sirven como línea base para comparar enfoques de conteo; la segmentación resume similitudes entre municipios. Ninguno de los dos componentes prueba causalidad ni asigna riesgo a personas.", size=10)
    add_text(fig, .075, .32, "Uso recomendado",
             "Priorizar preguntas de análisis, validación local y planeación preventiva; revisar las cifras junto con conocimiento territorial, cobertura de denuncia y otras fuentes institucionales.", size=10)
    fig.text(.075, .13, "Indicadores construidos desde agregados municipales y mensuales. Las tasas dependen de la población usada como denominador.", color=MUTED, fontsize=8, wrap=True)
    pdf.savefig(fig); plt.close(fig)

    # 3. Alcance y datos
    fig = page_base("Alcance y construcción de datos", "Datos y método", 3,
                    "Población objetivo: registros de hurto a personas en municipios de Boyacá durante 2025.")
    add_text(fig, .075, .79, "Fuentes", "• Policía Nacional, archivo de delitos a nivel de registro, año 2025 (SIEDCO / GICRI-DIJIN).\n• DANE, proyecciones de población municipal 2018–2042; año 2025, área Total (actualización publicada el 30 de julio de 2025).", size=9.5)
    add_text(fig, .075, .62, "Filtros y unidad de análisis", "Se filtró DEPARTAMENTO = BOYACÁ y DELITOS = (05022) Hurto a personas. La base de origen contenía 773.961 filas; quedaron 3.309 filas y suma de CANTIDAD de 3.309. La unidad para modelar es municipio-mes.", size=9.5)
    add_text(fig, .075, .45, "Preparación y control", "Se vincularon 102 municipios observados con población DANE. Para modelado se creó una cuadrícula de 123 municipios × 12 meses (1.476 filas), con cero conteos donde no había registros. No se hallaron valores faltantes en el conjunto filtrado.", size=9.5)
    add_text(fig, .075, .28, "Duplicados exactos", "Se detectaron 812 filas repetidas después de la primera, agrupadas en 521 patrones. Se conservaron: el archivo no contiene identificador único de caso y filas con atributos idénticos podrían representar hechos diferentes. La agregación suma CANTIDAD.", size=9.5)
    fig.text(.075, .105, "Tasa municipal anual = registros 2025 / población DANE 2025 × 100.000. La cifra mensual es un conteo; la tasa usa el denominador poblacional anual.", color=MUTED, fontsize=8, wrap=True)
    pdf.savefig(fig); plt.close(fig)

    # 4. Descriptivos
    fig = page_base("Patrones temporales y características", "Exploración", 4,
                    "El total es relativamente distribuido a lo largo del año, con variación entre meses.")
    ax = chart_axes(fig, [.105, .53, .82, .24])
    months = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
    vals = monthly.sort_values("MES").HURTOS.to_numpy()
    cols = [BLUE if v != vals.max() else TEAL for v in vals]
    bars = ax.bar(months, vals, color=cols, width=.64)
    ax.set_ylabel("Registros", labelpad=8); ax.set_ylim(0, 390)
    ax.bar_label(bars, padding=3, fontsize=8, color=INK)
    ax.set_title("Registros por mes", loc="left", color=NAVY, pad=12, fontsize=12)
    add_text(fig, .075, .46, "Distribución reportada", "Medio: 2.599 sin empleo de armas; 387 arma blanca/cortopunzante; 127 arma de fuego; 138 contundentes; 54 no reportado y 4 escopolamina. Arma de fuego y blanca suman 514 registros (15,5%).", size=9)
    add_text(fig, .075, .29, "Personas registradas", "Género: 1.869 masculino y 1.440 femenino. Edad: 3.252 de 18 años o más, 54 entre 14–17 y 3 entre 0–14. Estas categorías describen los registros y no necesariamente representan el universo de hechos no denunciados.", size=9)
    fig.text(.075, .11, "Pico mensual: julio (339). Mínimo: abril (227). No se infiere una tendencia estacional estable con un solo año.", color=MUTED, fontsize=8)
    pdf.savefig(fig); plt.close(fig)

    # 5. Comparación territorial
    fig = page_base("Distribución municipal", "Territorio", 5,
                    "Volumen y tasa responden preguntas distintas; se presentan juntos para evitar una lectura parcial.")
    top = municipal.head(10).sort_values("HURTOS")
    ax = chart_axes(fig, [.23, .47, .67, .31])
    b = ax.barh(top.MUNICIPIO, top.HURTOS, color=BLUE, height=.65)
    ax.set_xlabel("Registros en 2025"); ax.set_xlim(0, 1400)
    ax.bar_label(b, padding=4, fontsize=8)
    ax.set_title("Diez municipios con mayor volumen", loc="left", color=NAVY, pad=10, fontsize=12)
    leaders = municipal.head(3)
    lead_text = " · ".join(f"{r.MUNICIPIO}: {int(r.HURTOS):,}".replace(",", ".") for r in leaders.itertuples())
    add_text(fig, .075, .42, "Concentración de registros", f"{lead_text}. Estos tres municipios reúnen {share_top3:.1f}% del total. El volumen absoluto depende también del tamaño poblacional y de la dinámica de denuncia.", size=9)
    rate = municipal[municipal.HURTOS >= 10].sort_values("TASA_X_100K", ascending=False).head(5)
    rate_lines = "\n".join(f"{r.MUNICIPIO}: {r.TASA_X_100K:.1f}" for r in rate.itertuples())
    add_text(fig, .075, .25, "Mayores tasas (mínimo 10 registros)", rate_lines + "\n\nTasa anual por cada 100.000 habitantes, con población DANE 2025. El umbral reduce la inestabilidad de tasas con conteos muy pequeños; no la elimina.", size=9)
    pdf.savefig(fig); plt.close(fig)

    # 6. Modelos supervisados
    fig = page_base("Modelos de conteo", "Modelado supervisado", 6,
                    "Objetivo: estimar registros mensuales por municipio a partir de la estructura observada.")
    ax = chart_axes(fig, [.12, .50, .78, .27])
    xx = range(len(metrics))
    width = .23
    for j, col in enumerate(["MAE", "RMSE", "POISSON_DEVIANCE"]):
        ax.bar([i + (j-1)*width for i in xx], metrics[col], width, label=col.replace("_", " ").title(),
               color=[BLUE, TEAL, GOLD][j])
    ax.set_xticks(list(xx), metrics.MODELO, rotation=0, fontsize=8)
    ax.set_ylabel("Valor de la métrica")
    ax.set_title("Evaluación en octubre–diciembre de 2025", loc="left", color=NAVY, pad=12, fontsize=12)
    ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.5, -.18), fontsize=8)
    add_text(fig, .075, .46, "Diseño", "Entrenamiento enero–septiembre: 1.107 filas municipio-mes. Prueba temporal octubre–diciembre: 369 filas. Se compararon un baseline municipal, Gradient Boosting y regresión Poisson.", size=9)
    add_text(fig, .075, .29, "Lectura de resultados", "El baseline tiene el menor MAE (0,969). Gradient Boosting obtiene el menor RMSE (3,879), mientras Poisson logra la menor devianza Poisson (1,193). No existe un ganador único independiente de la métrica: la elección depende del costo del error que se quiera priorizar.", size=9)
    fig.text(.075, .105, "Precaución: la evaluación usa una sola ventana de prueba dentro de un único año. No demuestra generalización a otros años ni estabilidad ante cambios de denuncia.", color=CORAL, fontsize=8, wrap=True)
    pdf.savefig(fig); plt.close(fig)

    # 7. Clustering
    fig = page_base("Perfiles de municipios", "Segmentación", 7,
                    "Agrupamiento descriptivo basado en composición de hechos y distribución mensual.")
    ax = chart_axes(fig, [.13, .50, .76, .26])
    order = eval_k.sort_values("K")
    ax.plot(order.K, order.SILUETA, color=BLUE, marker="o", lw=2)
    ax.scatter([2], [float(eval_k.loc[eval_k.K.eq(2), "SILUETA"].iloc[0])], color=TEAL, s=65, zorder=4)
    ax.set_xticks(order.K.astype(int)); ax.set_xlabel("Número de grupos (K)"); ax.set_ylabel("Coeficiente de silueta")
    ax.set_ylim(0, .48); ax.set_title("Comparación de configuraciones", loc="left", color=NAVY, pad=12, fontsize=12)
    prof_text = "\n".join(f"Grupo {int(r.CLUSTER)} · {int(r.MUNICIPIOS)} municipios · promedio {r.HURTOS_PROMEDIO:.1f} registros · tasa media {r.TASA_PROMEDIO:.1f}" for r in profiles.itertuples())
    add_text(fig, .075, .46, "Resultado: K = 2", "Se eligió K=2 por la mayor silueta (0,399) entre K=2–6. La matriz contiene 24 variables numéricas y 102 municipios con registros.", size=9)
    add_text(fig, .075, .29, "Perfiles estimados", prof_text, size=9)
    fig.text(.075, .13, "El grupo pequeño reúne Tunja, Duitama, Villa de Leyva y Motavita. La agrupación depende de variables, escalamiento y conjunto observado; no es una clasificación oficial ni de riesgo.", color=MUTED, fontsize=8, wrap=True)
    pdf.savefig(fig); plt.close(fig)

    # 8. Dashboard + lectura para decisión
    fig = page_base("Del análisis a la consulta", "Uso del producto", 8,
                    "El dashboard integra resultados para una exploración rápida y transparente.")
    # simple pipeline visual
    ax = fig.add_axes([.09, .66, .82, .12]); ax.axis("off")
    nodes = [("Fuentes", "Policía + DANE"), ("Preparación", "Filtro · unión · agregación"), ("Análisis", "EDA · modelos · clusters"), ("Consulta", "Flask · Plotly")]
    for i, (head, sub) in enumerate(nodes):
        x = .02 + i*.25
        rect = FancyBboxPatch((x, .18), .21, .64, boxstyle="round,pad=.02,rounding_size=.04", facecolor=PALE,
                              edgecolor=GRID, transform=ax.transAxes)
        ax.add_patch(rect)
        ax.text(x+.105, .58, head, ha="center", va="center", fontsize=10, weight="bold", color=NAVY, transform=ax.transAxes)
        ax.text(x+.105, .34, sub, ha="center", va="center", fontsize=7, color=MUTED, transform=ax.transAxes)
        if i < len(nodes)-1:
            ax.annotate("", xy=(x+.245,.5), xytext=(x+.215,.5), xycoords="axes fraction", arrowprops={"arrowstyle":"->", "color":TEAL, "lw":1.7})
    add_text(fig, .075, .59, "Qué ofrece", "Indicadores generales o filtrados por municipio; evolución mensual; distribución por medio; ranking municipal; perfiles de clustering. La aplicación está desarrollada con Flask, Bootstrap y Plotly.", size=9.5)
    add_text(fig, .075, .41, "Cómo usarlo en una sustentación", "1. Definir el alcance y el filtro aplicado.  2. Contrastar volumen y tasa.  3. Mostrar el mes y municipio relevantes.  4. Explicar qué métrica del modelo responde a la pregunta.  5. Cerrar con limitaciones y propuesta de validación.", size=9.5)
    add_text(fig, .075, .21, "Regla de interpretación", "El dashboard comunica patrones agregados del archivo. Un valor bajo puede reflejar menor registro, subregistro o población distinta; requiere contexto local antes de orientar una intervención.", size=9.5)
    pdf.savefig(fig); plt.close(fig)

    # 9. Limitaciones y fuentes
    fig = page_base("Limitaciones y próximos pasos", "Conclusiones", 9,
                    "Las siguientes acciones fortalecerían la utilidad operativa y la validez del análisis.")
    add_text(fig, .075, .79, "Límites que condicionan la lectura", "• Registros denunciados: no equivalen a todos los hechos ocurridos.\n• La denuncia y el registro pueden variar por municipio.\n• No hay identificador de caso para resolver duplicados exactos.\n• Solo se analizó 2025; no se puede medir evolución interanual.\n• La tasa depende de las proyecciones poblacionales utilizadas.\n• La segmentación y la validación predictiva dependen de las variables y del periodo disponible.", width=.40, size=9)
    add_text(fig, .55, .79, "Siguientes pasos", "1. Incorporar varios años y repetir la validación con ventanas temporales.\n2. Revisar calidad, definiciones y posible identificador de caso con la fuente.\n3. Contrastar indicadores con equipos territoriales y otras fuentes.\n4. Evaluar incertidumbre, estabilidad y sesgo de subregistro.\n5. Usar perfiles como apoyo analítico, sin etiquetas permanentes ni decisiones automáticas sobre personas.", width=.38, size=9)
    add_text(fig, .075, .49, "Fuentes documentales", "Policía Nacional. Archivo INFORMACIÓN_DE_DELITOS_A_NIVEL_DE_REGISTRO_AÑO_2025_3.xlsx, suministrado para el proyecto; campos de delito, fecha, municipio, cantidad, medio, género y grupo de edad.\n\nDANE. Proyecciones de población municipal 2018–2042, población 2025, área Total. https://www.dane.gov.co/index.php/estadisticas-por-tema/demografia-y-poblacion/proyecciones-de-poblacion", size=8.5)
    add_text(fig, .075, .23, "Reproducibilidad", "Desde la raíz del proyecto: python desarrollo/01_eda_boyaca.py → python desarrollo/02_modelos_boyaca.py → python desarrollo/03_clustering_boyaca.py → python desarrollo/generar_informe_pdf.py. El dashboard se ejecuta con python app/dashboard.py.", size=8.5)
    fig.text(.075, .09, "Cierre: el producto entrega una línea base reproducible para exploración y priorización de preguntas; su uso debe conservar revisión humana, contexto territorial y transparencia metodológica.", color=BLUE, fontsize=8, weight="bold", wrap=True)
    pdf.savefig(fig); plt.close(fig)

print(OUT)
