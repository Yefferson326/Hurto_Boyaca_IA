from pathlib import Path

import pandas as pd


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


def table_to_markdown(series: pd.Series, name: str, value_name: str = "registros") -> str:
    result = series.rename(value_name).rename_axis(name).reset_index()
    return result.to_markdown(index=False)


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)

    df = pd.read_excel(
        INPUT,
        sheet_name=0,
        header=11,
        usecols=USECOLS,
        dtype={"CODIGO DANE": "string", "MES": "string"},
        engine="openpyxl",
    )
    raw_rows = len(df)

    df["FECHA HECHO"] = pd.to_datetime(df["FECHA HECHO"], format="%Y/%m/%d", errors="coerce")
    df["CANTIDAD"] = pd.to_numeric(df["CANTIDAD"], errors="coerce")
    df["MES"] = df["FECHA HECHO"].dt.month

    filtered = df[
        (df["DEPARTAMENTO"] == TARGET_DEPARTMENT)
        & (df["DELITOS"] == TARGET_CRIME)
    ].copy()

    missing = filtered.isna().sum().sort_values(ascending=False)
    duplicate_rows = int(filtered.duplicated().sum())
    duplicate_mask = filtered.duplicated(keep=False)
    duplicate_groups = (
        filtered.loc[duplicate_mask]
        .groupby(USECOLS, dropna=False, as_index=False)
        .size()
        .rename(columns={"size": "REPETICIONES"})
        .sort_values("REPETICIONES", ascending=False)
    )
    monthly = filtered.groupby("MES", dropna=False)["CANTIDAD"].sum().sort_index()
    municipalities = filtered.groupby("MUNICIPIO", dropna=False)["CANTIDAD"].sum().sort_values(ascending=False)
    weapons = filtered.groupby("ARMAS MEDIOS", dropna=False)["CANTIDAD"].sum().sort_values(ascending=False)
    genders = filtered.groupby("GENERO", dropna=False)["CANTIDAD"].sum().sort_values(ascending=False)
    ages = filtered.groupby("*AGRUPA EDAD PERSONA*", dropna=False)["CANTIDAD"].sum().sort_values(ascending=False)
    monthly.rename("HURTOS").rename_axis("MES").reset_index().to_csv(OUTPUT_DIR / "hurtos_boyaca_mensual.csv", index=False)
    weapons.rename("HURTOS").rename_axis("MEDIO").reset_index().to_csv(OUTPUT_DIR / "hurtos_boyaca_medios.csv", index=False)
    filtered.groupby(["MUNICIPIO", "ARMAS MEDIOS"], as_index=False)["CANTIDAD"].sum().rename(columns={"CANTIDAD": "HURTOS"}).to_csv(OUTPUT_DIR / "hurtos_boyaca_municipio_medios.csv", index=False)
    genders.rename("HURTOS").rename_axis("GENERO").reset_index().to_csv(OUTPUT_DIR / "hurtos_boyaca_genero.csv", index=False)
    ages.rename("HURTOS").rename_axis("GRUPO_EDAD").reset_index().to_csv(OUTPUT_DIR / "hurtos_boyaca_edad.csv", index=False)

    municipality_month = (
        filtered.groupby(["CODIGO DANE", "MUNICIPIO", "MES"], dropna=False, as_index=False)["CANTIDAD"]
        .sum()
        .rename(columns={"CANTIDAD": "HURTOS"})
        .sort_values(["MUNICIPIO", "MES"])
    )

    population = pd.read_excel(
        POPULATION_INPUT,
        sheet_name="PobMunicipalxÁrea",
        header=7,
        dtype={"MPIO": "string", "DPMP": "string", "AÑO": "Int64", "TOTAL": "float64"},
        engine="openpyxl",
    )
    population = population[
        (population["DPNOM"].astype("string").str.upper() == "BOYACÁ")
        & (population["AÑO"] == 2025)
        & (population["ÁREA GEOGRÁFICA"] == "Total")
    ][["MPIO", "DPMP", "TOTAL"]].rename(columns={"MPIO": "CODIGO DANE", "DPMP": "MUNICIPIO_DANE", "TOTAL": "POBLACION_2025"})
    population.to_csv(OUTPUT_DIR / "poblacion_boyaca_2025.csv", index=False)

    municipality_month = municipality_month.merge(population, on="CODIGO DANE", how="left")
    municipality_month["TASA_X_100K"] = municipality_month["HURTOS"] / municipality_month["POBLACION_2025"] * 100000
    municipality_month.to_csv(OUTPUT_DIR / "hurtos_boyaca_municipio_mes.csv", index=False)

    months = pd.DataFrame({"MES": range(1, 13)})
    population_grid = population.assign(_key=1).merge(months.assign(_key=1), on="_key").drop(columns="_key")
    model_data = population_grid.merge(
        municipality_month[["CODIGO DANE", "MES", "HURTOS"]],
        on=["CODIGO DANE", "MES"],
        how="left",
    )
    model_data["HURTOS"] = model_data["HURTOS"].fillna(0).astype(int)
    model_data["TASA_MENSUAL_X_100K"] = model_data["HURTOS"] / model_data["POBLACION_2025"] * 100000
    model_data = model_data.rename(columns={"MUNICIPIO_DANE": "MUNICIPIO"})
    model_data = model_data[["CODIGO DANE", "MUNICIPIO", "MES", "POBLACION_2025", "HURTOS", "TASA_MENSUAL_X_100K"]]
    model_data.to_csv(OUTPUT_DIR / "modelado_boyaca_municipio_mes.csv", index=False)

    municipality_summary = (
        filtered.groupby(["CODIGO DANE", "MUNICIPIO"], dropna=False, as_index=False)["CANTIDAD"]
        .sum()
        .rename(columns={"CANTIDAD": "HURTOS"})
        .merge(population, on="CODIGO DANE", how="left")
    )
    municipality_summary["TASA_X_100K"] = municipality_summary["HURTOS"] / municipality_summary["POBLACION_2025"] * 100000
    municipality_summary.to_csv(OUTPUT_DIR / "hurtos_boyaca_municipio_resumen.csv", index=False)
    duplicate_groups.to_csv(OUTPUT_DIR / "duplicados_boyaca_diagnostico.csv", index=False)

    def fmt_number(value: float) -> str:
        return f"{value:,.0f}".replace(",", ".")

    lines = [
        "# EDA inicial: hurto a personas en Boyacá",
        "",
        f"- Archivo: `{INPUT.name}`",
        f"- Filtro de departamento: `{TARGET_DEPARTMENT}`",
        f"- Filtro de delito: `{TARGET_CRIME}`",
        f"- Filas cargadas del archivo: **{fmt_number(raw_rows)}**",
        f"- Filas filtradas: **{fmt_number(len(filtered))}**",
        f"- Suma de `CANTIDAD`: **{fmt_number(filtered['CANTIDAD'].sum())}**",
        f"- Municipios con registros: **{filtered['MUNICIPIO'].nunique(dropna=True)}**",
        f"- Municipios con población DANE vinculada: **{municipality_summary['POBLACION_2025'].notna().sum()}**",
        f"- Municipios incluidos en la cuadrícula de modelado: **{population['CODIGO DANE'].nunique()}**",
        f"- Fecha mínima: **{filtered['FECHA HECHO'].min().date()}**",
        f"- Fecha máxima: **{filtered['FECHA HECHO'].max().date()}**",
        f"- Filas duplicadas exactas: **{fmt_number(duplicate_rows)}**",
        f"- Grupos de filas duplicadas exactas: **{fmt_number(len(duplicate_groups))}**",
        "",
        "## Faltantes",
        "",
        table_to_markdown(missing[missing.gt(0)], "columna", "faltantes") if missing.gt(0).any() else "No se encontraron faltantes.",
        "",
        "## Diagnóstico de duplicados",
        "",
        f"Se identificaron **{fmt_number(duplicate_rows)}** filas repetidas después de la primera aparición, agrupadas en **{fmt_number(len(duplicate_groups))}** patrones exactos.",
        "",
        "No se eliminaron automáticamente. El archivo no contiene un identificador único de caso; por tanto, dos filas idénticas pueden representar dos hechos distintos ocurridos bajo las mismas categorías. Para el análisis municipal-mensual se conservan y se agregan mediante la suma de `CANTIDAD`.",
        "",
        "## Hurtos por mes",
        "",
        table_to_markdown(monthly, "mes"),
        "",
        "## Municipios con más hurtos",
        "",
        table_to_markdown(municipalities.head(15), "municipio"),
        "",
        "## Municipios con mayor tasa (mínimo 10 hurtos)",
        "",
        table_to_markdown(
            municipality_summary[municipality_summary["HURTOS"] >= 10]
            .sort_values("TASA_X_100K", ascending=False)
            .head(15)
            .set_index("MUNICIPIO")["TASA_X_100K"],
            "municipio",
            "tasa_x_100k",
        ),
        "",
        "## Medio empleado",
        "",
        table_to_markdown(weapons, "medio"),
        "",
        "## Género",
        "",
        table_to_markdown(genders, "género"),
        "",
        "## Grupo de edad",
        "",
        table_to_markdown(ages, "grupo_edad"),
        "",
        "## Observaciones iniciales",
        "",
        "- La suma de `CANTIDAD` se utilizará como conteo para la tabla municipio-mes.",
        "- Las filas duplicadas exactas se conservan por ausencia de un identificador único de caso; se documentan en `duplicados_boyaca_diagnostico.csv`.",
        "- La población incorporada corresponde a la proyección municipal 2025 del DANE, área geográfica Total.",
        "- El archivo cubre 2025; no permite calcular variación interanual sin datos de otro año.",
    ]
    (OUTPUT_DIR / "eda_boyaca.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("EDA completado")
    print(f"Filas cargadas: {raw_rows}")
    print(f"Filas filtradas: {len(filtered)}")
    print(f"Suma CANTIDAD: {filtered['CANTIDAD'].sum():.0f}")
    print(f"Municipios: {filtered['MUNICIPIO'].nunique(dropna=True)}")
    print(f"Duplicados exactos: {duplicate_rows}")


if __name__ == "__main__":
    main()
