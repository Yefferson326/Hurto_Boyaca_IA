"""
Dashboard Flask + Bootstrap — Hurto a personas, Boyacá (2022–2026)
Lee los CSV que genera el cuaderno `Cuaderno_Hurto_Boyaca.ipynb` (carpeta `salidas/`).
No modifica ningún archivo del proyecto.

Ejecutar (desde la raíz del proyecto, con el entorno virtual activo):
    python dashboard/app.py
y abrir http://127.0.0.1:5001
"""
from pathlib import Path

import pandas as pd
from flask import Flask, render_template

ROOT = Path(__file__).resolve().parents[1]
SAL = ROOT / "salidas"
app = Flask(__name__)

MESES = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]
MESES_LARGO = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
               "septiembre", "octubre", "noviembre", "diciembre"]
BASE_MUN = "Base: promedio municipal"
BASE_12M = "Base: promedio últimos 12 meses"


def r(x, n=1):
    return None if pd.isna(x) else round(float(x), n)


def cargar():
    faltan = [f for f in ["modelado_boyaca_municipio_mes_multianio.csv",
                          "clustering_boyaca_municipios_multianio.csv",
                          "modelos_boyaca_comparacion_multianio.csv"] if not (SAL / f).exists()]
    if faltan:
        raise SystemExit("Faltan archivos en salidas/: " + ", ".join(faltan) +
                         "\nEjecute primero el cuaderno Cuaderno_Hurto_Boyaca.ipynb completo.")

    panel = pd.read_csv(SAL / "modelado_boyaca_municipio_mes_multianio.csv")
    clus = pd.read_csv(SAL / "clustering_boyaca_municipios_multianio.csv")
    mod = pd.read_csv(SAL / "modelos_boyaca_comparacion_multianio.csv")

    # Detalle (medio, género, edad) desde las cachés por año, solo "Hurto a personas"
    partes = []
    for f in sorted(SAL.glob("cache_boyaca_20??.csv")):
        d = pd.read_csv(f, usecols=["ARMAS MEDIOS", "GENERO", "*AGRUPA EDAD PERSONA*", "DELITOS"])
        d = d[d["DELITOS"].str.contains("Hurto a personas", case=False, na=False)].copy()
        d["ANIO"] = int(f.stem[-4:])
        partes.append(d)
    det = pd.concat(partes, ignore_index=True)
    det["ARMAS MEDIOS"] = det["ARMAS MEDIOS"].fillna("NO REPORTADO")
    det["GENERO"] = det["GENERO"].fillna("NO REPORTADO")
    return panel, clus, mod, det


PANEL, CLUS, MOD, DET = cargar()
ANIOS = sorted(PANEL["ANIO"].unique().tolist())
ULT = max(ANIOS)
ULT_MES = int(PANEL.loc[PANEL["ANIO"] == ULT, "MES"].max())
PERIODO = f"enero–{MESES_LARGO[ULT_MES - 1]}"  # periodo comparable entre años


def resumen():
    # Serie mensual por año
    pv = PANEL.groupby(["ANIO", "MES"])["HURTOS"].sum().unstack("MES")
    serie = {str(a): [None if m not in pv.columns or pd.isna(pv.loc[a, m]) else int(pv.loc[a, m])
                      for m in range(1, 13)] for a in ANIOS}
    # Periodo comparable (ene–ULT_MES) por año
    comp = PANEL[PANEL["MES"] <= ULT_MES]
    hechos = comp.groupby("ANIO")["HURTOS"].sum()
    pob = comp.drop_duplicates(["CODIGO DANE", "ANIO"]).groupby("ANIO")["POBLACION"].sum()
    tasa = hechos / pob * 100_000
    var = hechos.pct_change() * 100
    # Municipios con al menos un hecho en el último año
    n_mun = int((PANEL[PANEL["ANIO"] == ULT].groupby("CODIGO DANE")["HURTOS"].sum() > 0).sum())
    medios = (DET[DET["ANIO"] == ULT]["ARMAS MEDIOS"].value_counts()).to_dict()
    return dict(
        serie=serie, anios=[str(a) for a in ANIOS],
        comp_hechos=[int(hechos[a]) for a in ANIOS],
        comp_var=[r(var[a]) for a in ANIOS],
        comp_tasa=[r(tasa[a]) for a in ANIOS],
        total=int(PANEL["HURTOS"].sum()),
        hechos_ult=int(hechos[ULT]), var_ult=r(var[ULT]), tasa_ult=r(tasa[ULT]),
        n_mun=n_mun, medios=medios,
    )


def territorio():
    comp = PANEL[PANEL["MES"] <= ULT_MES]
    g = comp.groupby(["ANIO", "CODIGO DANE", "MUNICIPIO"]).agg(
        HECHOS=("HURTOS", "sum"), POBLACION=("POBLACION", "first")).reset_index()
    g["TASA"] = g["HECHOS"] / g["POBLACION"] * 100_000
    out = {}
    for a in ANIOS:
        x = g[g["ANIO"] == a].sort_values("HECHOS", ascending=False)
        tot = x["HECHOS"].sum()
        top_h = x.head(10)
        # Tasa solo para municipios con ≥ 10 hechos en el periodo (con pocos hechos la tasa es inestable)
        top_t = x[x["HECHOS"] >= 10].sort_values("TASA", ascending=False).head(10)
        out[str(a)] = dict(
            top_hechos=dict(n=top_h["MUNICIPIO"].tolist(), v=top_h["HECHOS"].astype(int).tolist()),
            top_tasa=dict(n=top_t["MUNICIPIO"].tolist(), v=[r(v) for v in top_t["TASA"]]),
            tabla=[dict(m=row.MUNICIPIO, h=int(row.HECHOS), p=int(row.POBLACION), t=r(row.TASA))
                   for row in x.head(15).itertuples()],
            conc4=r(x.head(4)["HECHOS"].sum() / tot * 100) if tot else None,
            total=int(tot), n_mun=int((x["HECHOS"] > 0).sum()),
            n_mun10=int((x["HECHOS"] >= 10).sum()),
        )
    return out


def perfiles():
    out = {}
    for nombre, col in [("medio", "ARMAS MEDIOS"), ("genero", "GENERO")]:
        ct = pd.crosstab(DET["ANIO"], DET[col], normalize="index") * 100
        ct = ct.loc[:, ct.mean().sort_values(ascending=False).index]
        out[nombre] = dict(cats=ct.columns.tolist(),
                           data={c: [r(ct.loc[a, c]) for a in ANIOS] for c in ct.columns})
    adult = DET["*AGRUPA EDAD PERSONA*"].fillna("").str.contains("18 AÑOS")
    pa = adult.groupby(DET["ANIO"]).mean() * 100
    out["edad"] = dict(cats=["18 años y más", "Menores de 18"],
                       data={"18 años y más": [r(pa[a]) for a in ANIOS],
                             "Menores de 18": [r(100 - pa[a]) for a in ANIOS]})
    out["anios"] = [str(a) for a in ANIOS]
    return out


def modelos():
    sin_aj = MOD[~MOD["MODELO"].str.contains("ajustado")]
    # Curva de aprendizaje S1–S4
    s = sin_aj[sin_aj["ESCENARIO"].str.startswith("S")].copy()
    s["K"] = s["ESCENARIO"].str[1].astype(int)
    curva = {}
    for metrica in ["MAE", "DEVIANCE"]:
        pv = s.pivot_table(index="MODELO", columns="K", values=metrica)
        curva[metrica] = {m: [r(pv.loc[m, k], 3) if k in pv.columns else None for k in sorted(pv.columns)]
                          for m in pv.index}
    # Prueba final 2026 (usa todos los modelos, incluidos los ajustados)
    h = MOD[MOD["ESCENARIO"].str.startswith("H")].sort_values("MAE")
    final = [dict(m=x.MODELO, mae=r(x.MAE, 3), rmse=r(x.RMSE, 3), dev=r(x.DEVIANCE, 3),
                  top=r(x.ACIERTO_TOP10 * 100, 0)) for x in h.itertuples()]
    # Validación rodante R
    rr = MOD[MOD["ESCENARIO"].str.startswith("R")]
    pv = rr.pivot_table(index="ESCENARIO", columns="MODELO", values="MAE")
    ref = pv[BASE_MUN]
    prom = rr.groupby("MODELO")[["MAE", "RMSE", "DEVIANCE", "ACIERTO_TOP10"]].mean().sort_values("MAE")
    rod = []
    for m, row in prom.iterrows():
        gana = None if m == BASE_MUN else int((pv[m] < ref).sum())
        rod.append(dict(m=m, mae=r(row["MAE"], 3), rmse=r(row["RMSE"], 3), dev=r(row["DEVIANCE"], 3),
                        top=r(row["ACIERTO_TOP10"] * 100, 0), gana=gana))
    return dict(curva=curva, k=[f"{k} año" + ("s" if k > 1 else "") for k in sorted(s["K"].unique())],
                final=final, rodante=rod, n_folds=int(pv.shape[0]),
                mejor_final=final[0]["m"] if final else "", mejor_rod=rod[0]["m"] if rod else "")


def clusteres():
    c = CLUS.copy()
    pts = [dict(x=r(row.HECHOS_TOTAL, 0), y=r(row.TASA_PROM, 1), m=row.MUNICIPIO, c=int(row.CLUSTER))
           for row in c.itertuples()]
    grupos = {}
    for k, g in c.groupby("CLUSTER"):
        g = g.sort_values("HECHOS_TOTAL", ascending=False)
        grupos[int(k)] = dict(n=len(g), hechos=r(g["HECHOS_TOTAL"].mean(), 0),
                              tasa=r(g["TASA_PROM"].mean(), 1), pob=r(g["POBLACION"].mean(), 0),
                              sin_armas=r(g["MEDIO_SIN EMPLEO DE ARMAS"].mean() * 100, 1),
                              masc=r(g["GENERO_MASCULINO"].mean() * 100, 1),
                              municipios=g["MUNICIPIO"].tolist())
    return dict(pts=pts, grupos=grupos)


# Se calcula una sola vez al iniciar
DATOS = dict(resumen=resumen(), territorio=territorio(), perfiles=perfiles(),
             modelos=modelos(), clusteres=clusteres())
CTX = dict(anios=ANIOS, ult=ULT, ult_mes=ULT_MES, periodo=PERIODO, anio0=ANIOS[0])


@app.route("/")
def home():
    return render_template("resumen.html", d=DATOS["resumen"], **CTX)


@app.route("/territorio")
def page_territorio():
    return render_template("territorio.html", d=DATOS["territorio"], **CTX)


@app.route("/perfiles")
def page_perfiles():
    return render_template("perfiles.html", d=DATOS["perfiles"], **CTX)


@app.route("/modelos")
def page_modelos():
    return render_template("modelos.html", d=DATOS["modelos"], **CTX)


@app.route("/clusteres")
def page_clusteres():
    return render_template("clusteres.html", d=DATOS["clusteres"], **CTX)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
