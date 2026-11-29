from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "recursos" / "INFORMACIÓN_DE_DELITOS_A_NIVEL_DE_REGISTRO_AÑO_2025_3.xlsx"
POPULATION_INPUT = ROOT / "recursos" / "poblacion_dane_municipal_2018_2042.xlsx"
OUTPUT_DIR = ROOT / "salidas"
TARGET_CRIME = "(05022) Hurto a personas"
TARGET_DEPARTMENT = "BOYACÁ"
USECOLS = [
    "ARMAS MEDIOS",
    "DEPARTAMENTO",
    "MUNICIPIO",
    "FECHA HECHO",
    "GENERO",
    "*AGRUPA EDAD PERSONA*",
    "CODIGO DANE",
    "DELITOS",
    "MES",
    "CANTIDAD",
]


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    data = pd.read_excel(
        INPUT,
        sheet_name=0,
        header=11,
        usecols=USECOLS,
        dtype={"CODIGO DANE": "string", "MES": "string"},
        engine="openpyxl",
    )
    data["CANTIDAD"] = pd.to_numeric(data["CANTIDAD"], errors="coerce").fillna(0)
    data["MES"] = pd.to_numeric(data["MES"], errors="coerce")
    data = data[(data["DEPARTAMENTO"] == TARGET_DEPARTMENT) & (data["DELITOS"] == TARGET_CRIME)].copy()

    population = pd.read_excel(
        POPULATION_INPUT,
        sheet_name="PobMunicipalxÁrea",
        header=7,
        dtype={"MPIO": "string", "DPMP": "string", "AÑO": "Int64", "TOTAL": "float64"},
        engine="openpyxl",
    )
    population = population[
        (population["DPNOM"].astype("string").str.upper() == TARGET_DEPARTMENT)
        & (population["AÑO"] == 2025)
        & (population["ÁREA GEOGRÁFICA"] == "Total")
    ][["MPIO", "DPMP", "TOTAL"]].rename(
        columns={"MPIO": "CODIGO DANE", "DPMP": "MUNICIPIO_DANE", "TOTAL": "POBLACION_2025"}
    )

    base = data.groupby(["CODIGO DANE", "MUNICIPIO"], as_index=False)["CANTIDAD"].sum().rename(columns={"CANTIDAD": "HURTOS"})
    base = base.merge(population, on="CODIGO DANE", how="left")
    base["TASA_ANUAL_X_100K"] = base["HURTOS"] / base["POBLACION_2025"] * 100000

    weapon = pd.crosstab(data["CODIGO DANE"], data["ARMAS MEDIOS"], values=data["CANTIDAD"], aggfunc="sum").fillna(0)
    weapon = weapon.div(weapon.sum(axis=1), axis=0).add_prefix("MEDIO_")
    gender = pd.crosstab(data["CODIGO DANE"], data["GENERO"], values=data["CANTIDAD"], aggfunc="sum").fillna(0)
    gender = gender.div(gender.sum(axis=1), axis=0).add_prefix("GENERO_")
    age = pd.crosstab(data["CODIGO DANE"], data["*AGRUPA EDAD PERSONA*"], values=data["CANTIDAD"], aggfunc="sum").fillna(0)
    age = age.div(age.sum(axis=1), axis=0).add_prefix("EDAD_")
    monthly = pd.crosstab(data["CODIGO DANE"], data["MES"], values=data["CANTIDAD"], aggfunc="sum").fillna(0)
    monthly = monthly.reindex(columns=range(1, 13), fill_value=0)
    monthly = monthly.div(monthly.sum(axis=1), axis=0).fillna(0)
    monthly.columns = [f"MES_{int(col):02d}" for col in monthly.columns]

    features = base.set_index("CODIGO DANE").join([weapon, gender, age, monthly]).reset_index()
    feature_cols = [
        "TASA_ANUAL_X_100K",
        *[col for col in features.columns if col.startswith("MEDIO_")],
        *[col for col in features.columns if col.startswith("GENERO_")],
        *[col for col in features.columns if col.startswith("EDAD_")],
        *[col for col in features.columns if col.startswith("MES_")],
    ]
    feature_frame = features[feature_cols].replace([np.inf, -np.inf], np.nan).fillna(0)
    scaled = StandardScaler().fit_transform(feature_frame)

    evaluations = []
    for k in range(2, min(7, len(features) - 1)):
        model = KMeans(n_clusters=k, n_init=20, random_state=42)
        labels = model.fit_predict(scaled)
        evaluations.append({"K": k, "INERCIA": model.inertia_, "SILUETA": silhouette_score(scaled, labels)})
    evaluations_df = pd.DataFrame(evaluations).sort_values("SILUETA", ascending=False)
    best_k = int(evaluations_df.iloc[0]["K"])
    final_model = KMeans(n_clusters=best_k, n_init=20, random_state=42)
    features["CLUSTER"] = final_model.fit_predict(scaled)

    profiles = features.groupby("CLUSTER").agg(
        MUNICIPIOS=("MUNICIPIO", "count"),
        HURTOS_PROMEDIO=("HURTOS", "mean"),
        TASA_PROMEDIO=("TASA_ANUAL_X_100K", "mean"),
        POBLACION_PROMEDIO=("POBLACION_2025", "mean"),
    ).reset_index()
    profile_features = features.groupby("CLUSTER")[feature_cols].mean().reset_index()
    profiles = profiles.merge(profile_features, on="CLUSTER")

    evaluations_df.to_csv(OUTPUT_DIR / "clustering_boyaca_evaluacion.csv", index=False)
    features.to_csv(OUTPUT_DIR / "clustering_boyaca_municipios.csv", index=False)
    profiles.to_csv(OUTPUT_DIR / "clustering_boyaca_perfiles.csv", index=False)

    coordinates = PCA(n_components=2, random_state=42).fit_transform(scaled)
    plt.figure(figsize=(9, 6))
    scatter = plt.scatter(coordinates[:, 0], coordinates[:, 1], c=features["CLUSTER"], cmap="tab10", s=55, alpha=0.85)
    for i, name in enumerate(features["MUNICIPIO"]):
        if features.loc[i, "HURTOS"] >= features["HURTOS"].quantile(0.9):
            plt.annotate(name, (coordinates[i, 0], coordinates[i, 1]), fontsize=8, xytext=(4, 4), textcoords="offset points")
    plt.title(f"Perfiles municipales de hurto en Boyacá (K={best_k})")
    plt.xlabel("Componente principal 1")
    plt.ylabel("Componente principal 2")
    plt.colorbar(scatter, label="Cluster")
    plt.grid(alpha=0.2)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "clustering_boyaca_pca.png", dpi=160)
    plt.close()

    best_silhouette = evaluations_df.iloc[0]["SILUETA"]
    report = [
        "# Clustering municipal: Boyacá",
        "",
        f"- Municipios analizados: **{len(features)}**.",
        f"- Variables numéricas: **{len(feature_cols)}**.",
        f"- K seleccionado: **{best_k}**.",
        f"- Mejor coeficiente de silueta: **{best_silhouette:.3f}**.",
        "",
        "## Evaluación de K",
        "",
        evaluations_df.to_markdown(index=False, floatfmt=".3f"),
        "",
        "## Perfiles",
        "",
        profiles[["CLUSTER", "MUNICIPIOS", "HURTOS_PROMEDIO", "TASA_PROMEDIO", "POBLACION_PROMEDIO"]].to_markdown(index=False, floatfmt=".2f"),
        "",
        "Los clusters son perfiles descriptivos, no categorías de riesgo individual. La tasa y los patrones observados dependen del subregistro y de la población usada como denominador.",
    ]
    (OUTPUT_DIR / "clustering_boyaca.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(evaluations_df.to_string(index=False))
    print("\nPerfiles:")
    print(profiles[["CLUSTER", "MUNICIPIOS", "HURTOS_PROMEDIO", "TASA_PROMEDIO", "POBLACION_PROMEDIO"]].to_string(index=False))


if __name__ == "__main__":
    main()
