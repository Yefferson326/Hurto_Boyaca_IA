# Informe técnico

## 1. Resumen ejecutivo

Se analizaron 3.309 registros de hurto a personas en Boyacá durante 2025, distribuidos en 102 municipios. Tunja concentró 1.178 registros, seguida de Sogamoso con 630, Duitama con 478 y Chiquinquirá con 217.

La tasa anual departamental estimada con población municipal DANE 2025 fue de 256,4 hurtos por 100.000 habitantes. El 15,5% de los registros involucró arma de fuego o arma blanca/cortopunzante.

## 2. Problema de decisión

¿Cómo orientar la planeación territorial y temporal de recursos de seguridad en Boyacá usando patrones agregados de hurto a personas?

El resultado es un apoyo analítico para priorizar revisión de municipios y temporadas. No reemplaza el criterio institucional ni permite inferir riesgo individual.

## 3. Datos y preparación

Fuente principal: registro de delitos de la Policía Nacional, sistema SIEDCO/GICRI-DIJIN, año 2025.

Filtros aplicados:

- `DEPARTAMENTO = BOYACÁ`.
- `DELITOS = (05022) Hurto a personas`.

La unidad de análisis para modelado es municipio-mes. Se conservan las filas repetidas exactas porque no existe un identificador único de caso; pueden representar hechos distintos con iguales atributos. La agregación suma `CANTIDAD`.

Se incorporó la población municipal 2025 del DANE y se calcularon tasas por 100.000 habitantes.

## 4. Exploración descriptiva

- Mayor mes: julio, con 339 hurtos.
- Menor mes: abril, con 227.
- Sin empleo de armas: 2.599 registros.
- Arma blanca/cortopunzante: 387.
- Arma de fuego: 127.
- Género masculino: 1.869; femenino: 1.440.
- Grupo de 18 años o más: 3.252 registros.

Entre municipios con al menos 10 hurtos, las tasas más altas fueron Tunja (621,1), Sogamoso (457,1), Chiquinquirá (372,4), Motavita (364,1) y Duitama (351,5).

## 5. Modelo supervisado

Se entrenaron tres referencias con enero-septiembre y se evaluaron en octubre-diciembre:

| Modelo | MAE | RMSE | Poisson deviance |
|---|---:|---:|---:|
| Baseline municipal | 0,969 | 3,920 | 3,135 |
| Gradient Boosting | 0,989 | 3,879 | 1,255 |
| Poisson | 0,992 | 4,035 | 1,193 |

El baseline obtuvo el menor MAE, mientras Poisson obtuvo la menor Poisson deviance. Esto muestra que el patrón municipal histórico es una referencia fuerte y que Poisson representa mejor la distribución de conteos, aunque la validación con un solo año es limitada.

## 6. Modelo no supervisado

Se construyeron perfiles con tasa, medios empleados, género, edad y distribución mensual. K-Means seleccionó `K=2` por el mejor coeficiente de silueta: 0,399.

- Cluster 0: 98 municipios, 16,2 hurtos promedio y tasa promedio de 95,5.
- Cluster 1: 4 municipios, 429,8 hurtos promedio y tasa promedio de 390,2.

El cluster de mayor intensidad contiene Tunja, Duitama, Villa de Leyva y Motavita. Es un perfil descriptivo y debe complementarse con contexto territorial y revisión institucional.

## 7. Dashboard

El dashboard Flask, Bootstrap y Plotly permite explorar:

- KPIs generales o por municipio.
- Evolución mensual.
- Distribución por medio empleado.
- Ranking de municipios.
- Perfiles de clustering.

## 8. Limitaciones y ética

- Son hechos denunciados, no todos los hechos ocurridos.
- El subregistro puede variar entre municipios.
- No hay identificador de caso para validar duplicados técnicos.
- Solo hay datos de 2025; no se puede estimar variación interanual.
- Las tasas dependen de las proyecciones DANE utilizadas.
- No se deben producir decisiones automáticas sobre personas.

## 9. Recomendaciones

1. Incorporar 2024 y años anteriores para validar estabilidad temporal.
2. Comparar los resultados con fuentes institucionales y conocimiento territorial.
3. Evaluar el modelo con validación temporal de varios años.
4. Usar los clusters como apoyo para asignar análisis y prevención, no como etiquetas permanentes de riesgo.
