from pathlib import Path

import pandas as pd
import plotly.express as px
from flask import Flask, render_template_string, request


ROOT = Path(__file__).resolve().parents[1]
OUTPUTS = ROOT / "salidas"
app = Flask(__name__)


def load_data():
    monthly = pd.read_csv(OUTPUTS / "hurtos_boyaca_mensual.csv")
    means = pd.read_csv(OUTPUTS / "hurtos_boyaca_medios.csv")
    municipality_means = pd.read_csv(OUTPUTS / "hurtos_boyaca_municipio_medios.csv")
    annual = pd.read_csv(OUTPUTS / "hurtos_boyaca_municipio_resumen.csv")
    model = pd.read_csv(OUTPUTS / "modelado_boyaca_municipio_mes.csv")
    clusters = pd.read_csv(OUTPUTS / "clustering_boyaca_municipios.csv")
    population = pd.read_csv(OUTPUTS / "poblacion_boyaca_2025.csv")
    return monthly, means, municipality_means, annual, model, clusters, population


def fig_html(fig, height=390):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=25, r=20, t=55, b=35),
        font=dict(family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif", color="#203040"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig.to_html(full_html=False, include_plotlyjs="cdn", config={"displayModeBar": False, "responsive": True})


PAGE = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Hurto a personas · Boyacá</title>
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap" rel="stylesheet">
  <style>
    :root { --ink:#182433; --muted:#6f7d8c; --blue:#1769aa; --aqua:#23b5aa; --cream:#f5f7fa; }
    body { background:var(--cream); color:var(--ink); font-family:'DM Sans',sans-serif; }
    h1,h2,h3,.brand { font-family:'Space Grotesk',sans-serif; }
    .hero { background:linear-gradient(120deg,#102c46 0%,#1769aa 58%,#23b5aa 100%); color:white; border-radius:0 0 28px 28px; }
    .hero .eyebrow { letter-spacing:.14em; text-transform:uppercase; font-size:.76rem; opacity:.75; }
    .hero h1 { font-size:clamp(2rem,4vw,3.7rem); letter-spacing:-.05em; }
    .hero p { max-width:720px; color:rgba(255,255,255,.78); }
    .kpi { background:#fff; border:0; border-radius:18px; padding:1.15rem 1.25rem; height:100%; box-shadow:0 8px 30px rgba(20,42,67,.07); }
    .kpi .label { color:var(--muted); font-size:.78rem; text-transform:uppercase; letter-spacing:.08em; }
    .kpi .value { font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:2rem; color:var(--blue); }
    .card-chart { background:#fff; border:0; border-radius:18px; box-shadow:0 8px 30px rgba(20,42,67,.06); overflow:hidden; }
    .card-chart .card-header { background:transparent; border:0; padding:1.15rem 1.25rem 0; }
    .card-chart .card-title { font-size:1.02rem; margin:0; font-weight:700; }
    .subtle { color:var(--muted); font-size:.9rem; }
    .form-select { border:0; border-radius:12px; padding:.7rem 1rem; box-shadow:0 4px 16px rgba(20,42,67,.08); }
    .badge-soft { background:#e3f5f2; color:#147c75; }
    footer { color:var(--muted); font-size:.82rem; }
  </style>
</head>
<body>
  <header class="hero py-5">
    <div class="container">
      <div class="eyebrow mb-3">Ciencia de datos · Seguridad pública</div>
      <div class="d-flex flex-column flex-lg-row justify-content-between gap-4 align-items-lg-end">
        <div>
          <h1 class="mb-3">Hurto a personas<br>en Boyacá</h1>
          <p class="mb-0">Lectura territorial y temporal de los registros denunciados durante 2025. Explora patrones, tasas y perfiles municipales como apoyo para la planeación.</p>
        </div>
        <div class="text-lg-end"><span class="badge rounded-pill badge-soft px-3 py-2">Datos 2025 · DANE + Policía Nacional</span></div>
      </div>
    </div>
  </header>

  <main class="container py-4">
    <form class="row align-items-end g-3 mb-4" method="get">
      <div class="col-md-5 col-lg-4">
        <label class="form-label subtle" for="municipio">Municipio</label>
        <select class="form-select" id="municipio" name="municipio" onchange="this.form.submit()">
          <option value="Todos" {% if selected == 'Todos' %}selected{% endif %}>Todos los municipios</option>
          {% for name in municipalities %}<option value="{{ name }}" {% if selected == name %}selected{% endif %}>{{ name }}</option>{% endfor %}
        </select>
      </div>
      <div class="col-md-7 col-lg-8 text-md-end subtle">Filtro aplicado: <strong>{{ selected }}</strong> · Las cifras son registros denunciados.</div>
    </form>

    <section class="row g-3 mb-4">
      <div class="col-6 col-xl-3"><div class="kpi"><div class="label">Hurtos registrados</div><div class="value">{{ total }}</div><div class="subtle">Año 2025</div></div></div>
      <div class="col-6 col-xl-3"><div class="kpi"><div class="label">Tasa anual</div><div class="value">{{ rate }}</div><div class="subtle">Por 100.000 habitantes</div></div></div>
      <div class="col-6 col-xl-3"><div class="kpi"><div class="label">Con arma</div><div class="value">{{ armed }}%</div><div class="subtle">Fuego + blanca</div></div></div>
      <div class="col-6 col-xl-3"><div class="kpi"><div class="label">Municipios</div><div class="value">{{ municipality_count }}</div><div class="subtle">Con registros reportados</div></div></div>
    </section>

    <section class="row g-4">
      <div class="col-lg-7"><div class="card-chart"><div class="card-header"><div class="card-title">Evolución mensual</div><div class="subtle">Conteo de registros por mes</div></div>{{ monthly_chart|safe }}</div></div>
      <div class="col-lg-5"><div class="card-chart"><div class="card-header"><div class="card-title">Medio empleado</div><div class="subtle">Distribución de los registros</div></div>{{ means_chart|safe }}</div></div>
      <div class="col-lg-7"><div class="card-chart"><div class="card-header"><div class="card-title">Municipios con mayor volumen</div><div class="subtle">Ranking ordenado por hurtos registrados</div></div>{{ ranking_chart|safe }}</div></div>
      <div class="col-lg-5"><div class="card-chart"><div class="card-header"><div class="card-title">Perfiles municipales</div><div class="subtle">Clusters construidos con tasa, medios y estacionalidad</div></div>{{ cluster_chart|safe }}</div></div>
    </section>

    <footer class="pt-4 pb-3">Nota: el subregistro y las diferencias en denuncia pueden afectar las tasas y los perfiles. El dashboard no clasifica personas ni determina por sí solo la asignación de vigilancia.</footer>
  </main>
</body>
</html>
"""


@app.route("/")
def index():
    monthly, means, municipality_means, annual, model, clusters, population = load_data()
    municipalities = sorted(annual["MUNICIPIO"].dropna().unique())
    selected = request.args.get("municipio", "Todos")
    if selected not in municipalities and selected != "Todos":
        selected = "Todos"

    if selected == "Todos":
        monthly_view = model.groupby("MES", as_index=False)["HURTOS"].sum()
        annual_view = annual.sort_values("HURTOS", ascending=False).head(12)
        total = int(annual["HURTOS"].sum())
        municipality_count = int((annual["HURTOS"] > 0).sum())
        pop_total = population["POBLACION_2025"].sum()
        armed_percent = float((means.loc[means["MEDIO"].isin(["ARMA DE FUEGO", "ARMA BLANCA / CORTOPUNZANTE"]), "HURTOS"].sum() / total) * 100)
    else:
        monthly_view = model[model["MUNICIPIO"] == selected].groupby("MES", as_index=False)["HURTOS"].sum()
        annual_view = annual[annual["MUNICIPIO"] == selected]
        total = int(annual_view["HURTOS"].sum())
        municipality_count = 1
        pop_total = float(annual_view["POBLACION_2025"].sum())
        selected_means = municipality_means[municipality_means["MUNICIPIO"] == selected]
        armed_percent = float((selected_means.loc[selected_means["ARMAS MEDIOS"].isin(["ARMA DE FUEGO", "ARMA BLANCA / CORTOPUNZANTE"]), "HURTOS"].sum() / total) * 100) if total else 0.0

    monthly_chart = px.line(monthly_view, x="MES", y="HURTOS", markers=True, labels={"MES": "Mes", "HURTOS": "Hurtos"}, color_discrete_sequence=["#1769aa"])
    ranking_chart = px.bar(annual_view.sort_values("HURTOS"), x="HURTOS", y="MUNICIPIO", orientation="h", labels={"HURTOS": "Hurtos", "MUNICIPIO": ""}, color="TASA_X_100K", color_continuous_scale="Teal")
    means_view = means if selected == "Todos" else municipality_means[municipality_means["MUNICIPIO"] == selected].rename(columns={"ARMAS MEDIOS": "MEDIO"})
    means_chart = px.pie(means_view, names="MEDIO", values="HURTOS", hole=.58, color_discrete_sequence=["#1769aa", "#23b5aa", "#f4a261", "#e76f51", "#8ecae6", "#6c757d"])
    cluster_counts = clusters.groupby("CLUSTER", as_index=False).agg(MUNICIPIOS=("MUNICIPIO", "count"), TASA_PROMEDIO=("TASA_ANUAL_X_100K", "mean"))
    cluster_chart = px.bar(cluster_counts, x="CLUSTER", y="MUNICIPIOS", color="TASA_PROMEDIO", labels={"CLUSTER": "Cluster", "MUNICIPIOS": "Municipios"}, color_continuous_scale="Teal")

    return render_template_string(
        PAGE,
        selected=selected,
        municipalities=municipalities,
        total=f"{total:,}".replace(",", "."),
        rate=f"{(total / pop_total * 100000):,.1f}".replace(",", "X").replace(".", ",").replace("X", "."),
        armed=f"{armed_percent:.1f}".replace(".", ","),
        municipality_count=municipality_count,
        monthly_chart=fig_html(monthly_chart),
        means_chart=fig_html(means_chart),
        ranking_chart=fig_html(ranking_chart),
        cluster_chart=fig_html(cluster_chart),
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
