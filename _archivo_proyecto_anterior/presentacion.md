# Guion de presentación

## 1. Contexto y pregunta

Hurto a personas en Boyacá: ¿cómo orientar la planeación territorial y temporal de recursos usando datos agregados?

## 2. Datos

3.309 registros de 2025, 102 municipios, fechas completas y variables de municipio, medio, género y edad. Población municipal DANE para tasas.

## 3. EDA

Tunja, Sogamoso, Duitama y Chiquinquirá concentran el mayor volumen. Julio es el mes con más registros. La mayoría no reporta empleo de armas.

## 4. Diseño del pipeline

Carga → filtro Boyacá/hurto → limpieza → agregación municipio-mes → población DANE → tasas → modelos → dashboard.

## 5. Modelo supervisado

Comparación entre baseline municipal, Poisson y Gradient Boosting con validación temporal.

## 6. Resultados supervisados

El baseline tuvo mejor MAE; Poisson tuvo mejor Poisson deviance. La lectura es preliminar porque solo hay un año.

## 7. Clustering

K-Means seleccionó dos perfiles. Un grupo pequeño concentra municipios con mayor volumen y tasa; el grupo mayor reúne municipios con menor intensidad promedio.

## 8. Dashboard

Mostrar KPIs, filtro de municipio, evolución mensual, medios, ranking y clusters.

## 9. Decisión y uso responsable

Usar los resultados para priorizar análisis territorial y temporadas, evitando decisiones automáticas sobre personas.

## 10. Próximos pasos

Incorporar 2024, validar estabilidad, enriquecer con contexto territorial y revisar posibles diferencias de denuncia.
