# Modelos iniciales: Boyacá

## Diseño de validación

- Entrenamiento: enero-septiembre de 2025.
- Prueba temporal: octubre-diciembre de 2025.
- Observaciones de entrenamiento: 1.107
- Observaciones de prueba: 369
- Variable objetivo: `HURTOS` por municipio-mes.

## Resultados

| MODELO             |   MAE |   RMSE |   POISSON_DEVIANCE |
|:-------------------|------:|-------:|-------------------:|
| Baseline municipal | 0.969 |  3.920 |              3.135 |
| Gradient Boosting  | 0.989 |  3.879 |              1.255 |
| Poisson            | 0.992 |  4.035 |              1.193 |

El mejor modelo según MAE fue **Baseline municipal**, con MAE de **0.969**.

Las métricas corresponden a una primera validación temporal con un solo año de datos. Deben interpretarse como línea base, no como evidencia de capacidad predictiva generalizable a otros años.

## Archivos

- `modelos_boyaca_metricas.csv`: métricas comparables.
- `modelos_boyaca_predicciones.csv`: predicciones por municipio y mes.
- `modelos_boyaca_comparacion.png`: comparación mensual agregada.
