# Hurto a personas en Boyacá

Proyecto del taller de ciencia de datos y aprendizaje automático para la toma de decisiones.

## Objetivo

Analizar los registros denunciados de hurto a personas en Boyacá durante 2025, construir una línea base predictiva de conteos municipio-mes y segmentar municipios según volumen, tasa, medios empleados y estacionalidad.

## Requisitos

- macOS, Linux o Windows.
- Python 3.14 o compatible.

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

En Windows PowerShell, activar con:

```powershell
.venv\Scripts\Activate.ps1
```

## Ejecución completa

Desde la raíz del proyecto:

```bash
source .venv/bin/activate
python desarrollo/01_eda_boyaca.py
python desarrollo/02_modelos_boyaca.py
python desarrollo/03_clustering_boyaca.py
python desarrollo/generar_informe_pdf.py
python app/dashboard.py
```

Luego abrir http://127.0.0.1:5000/.

## Estructura

- `recursos/`: dataset policial, contexto, guía de entorno virtual y población DANE.
- `desarrollo/01_eda_boyaca.py`: carga, filtro, EDA, tasas y tablas de modelado.
- `desarrollo/02_modelos_boyaca.py`: baseline municipal, Poisson y Gradient Boosting.
- `desarrollo/03_clustering_boyaca.py`: K-Means, silueta y perfiles municipales.
- `desarrollo/generar_informe_pdf.py`: genera el informe técnico ilustrado en `output/pdf/informe_tecnico_boyaca.pdf`.
- `salidas/`: tablas, métricas, gráficos y reportes generados.
- `output/pdf/`: informe técnico en PDF listo para consulta y sustentación.
- `app/dashboard.py`: dashboard Flask + Bootstrap + Plotly.

## Alcance y advertencias

El análisis filtra `DELITOS = (05022) Hurto a personas` y `DEPARTAMENTO = BOYACÁ`. Las cifras son registros denunciados y pueden contener subregistro. No se realizan predicciones sobre individuos ni se recomienda usar los clusters como categorías automáticas de riesgo.

La comparación interanual requiere incorporar el archivo 2024; el dataset actual solo contiene 2025.
