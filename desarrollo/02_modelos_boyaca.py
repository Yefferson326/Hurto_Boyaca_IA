from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.linear_model import PoissonRegressor
from sklearn.metrics import mean_absolute_error, mean_poisson_deviance, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "salidas" / "modelado_boyaca_municipio_mes.csv"
OUTPUT_DIR = ROOT / "salidas"


def metrics(name: str, actual: pd.Series, predicted: np.ndarray) -> dict:
    predicted = np.clip(np.asarray(predicted, dtype=float), 1e-9, None)
    return {
        "MODELO": name,
        "MAE": mean_absolute_error(actual, predicted),
        "RMSE": mean_squared_error(actual, predicted) ** 0.5,
        "POISSON_DEVIANCE": mean_poisson_deviance(actual, predicted),
    }


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    data = pd.read_csv(INPUT, dtype={"CODIGO DANE": "string", "MUNICIPIO": "string"})
    data["MES"] = data["MES"].astype(int)
    data["LOG_POBLACION"] = np.log1p(data["POBLACION_2025"])
    data["MES_SIN"] = np.sin(2 * np.pi * data["MES"] / 12)
    data["MES_COS"] = np.cos(2 * np.pi * data["MES"] / 12)

    train = data[data["MES"] <= 9].copy()
    test = data[data["MES"] >= 10].copy()
    target = "HURTOS"
    categorical = ["MUNICIPIO", "MES"]
    numeric = ["LOG_POBLACION", "MES_SIN", "MES_COS"]
    features = categorical + numeric

    preprocess = ColumnTransformer(
        transformers=[
            ("categoricas", OneHotEncoder(handle_unknown="ignore"), categorical),
            ("numericas", "passthrough", numeric),
        ]
    )

    models = {
        "Poisson": Pipeline(
            steps=[
                ("preprocesamiento", preprocess),
                ("modelo", PoissonRegressor(alpha=0.1, max_iter=1000)),
            ]
        ),
        "Gradient Boosting": Pipeline(
            steps=[
                ("preprocesamiento", preprocess),
                ("modelo", GradientBoostingRegressor(
                    n_estimators=250,
                    learning_rate=0.04,
                    max_depth=3,
                    random_state=42,
                    loss="huber",
                )),
            ]
        ),
    }

    predictions = test[["CODIGO DANE", "MUNICIPIO", "MES", "HURTOS"]].copy()
    results = []

    train_means = train.groupby("MUNICIPIO")[target].mean()
    baseline = test["MUNICIPIO"].map(train_means).fillna(train[target].mean()).to_numpy()
    predictions["Baseline municipal"] = baseline
    results.append(metrics("Baseline municipal", test[target], baseline))

    for name, model in models.items():
        model.fit(train[features], train[target])
        pred = model.predict(test[features])
        predictions[name] = np.clip(pred, 0, None)
        results.append(metrics(name, test[target], pred))

    metrics_df = pd.DataFrame(results).sort_values("MAE")
    metrics_df.to_csv(OUTPUT_DIR / "modelos_boyaca_metricas.csv", index=False)
    predictions.to_csv(OUTPUT_DIR / "modelos_boyaca_predicciones.csv", index=False)

    monthly = predictions.groupby("MES", as_index=False)[["HURTOS", "Baseline municipal", "Poisson", "Gradient Boosting"]].sum()
    ax = monthly.plot(
        x="MES",
        y=["HURTOS", "Poisson", "Gradient Boosting"],
        marker="o",
        figsize=(9, 5),
        title="Boyacá: hurtos observados y predichos (octubre-diciembre 2025)",
    )
    ax.set_xlabel("Mes")
    ax.set_ylabel("Hurtos")
    ax.grid(alpha=0.25)
    ax.legend(title="Serie")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "modelos_boyaca_comparacion.png", dpi=160)
    plt.close()

    best = metrics_df.iloc[0]
    report = [
        "# Modelos iniciales: Boyacá",
        "",
        "## Diseño de validación",
        "",
        "- Entrenamiento: enero-septiembre de 2025.",
        "- Prueba temporal: octubre-diciembre de 2025.",
        f"- Observaciones de entrenamiento: {len(train):,}".replace(",", "."),
        f"- Observaciones de prueba: {len(test):,}".replace(",", "."),
        "- Variable objetivo: `HURTOS` por municipio-mes.",
        "",
        "## Resultados",
        "",
        metrics_df.to_markdown(index=False, floatfmt=".3f"),
        "",
        f"El mejor modelo según MAE fue **{best['MODELO']}**, con MAE de **{best['MAE']:.3f}**.",
        "",
        "Las métricas corresponden a una primera validación temporal con un solo año de datos. Deben interpretarse como línea base, no como evidencia de capacidad predictiva generalizable a otros años.",
        "",
        "## Archivos",
        "",
        "- `modelos_boyaca_metricas.csv`: métricas comparables.",
        "- `modelos_boyaca_predicciones.csv`: predicciones por municipio y mes.",
        "- `modelos_boyaca_comparacion.png`: comparación mensual agregada.",
    ]
    (OUTPUT_DIR / "modelos_boyaca.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(metrics_df.to_string(index=False))


if __name__ == "__main__":
    main()
