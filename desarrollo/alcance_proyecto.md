# Alcance del proyecto

## Nombre

Análisis y predicción de hurtos a personas en Boyacá durante 2025.

## Fuente

Registro de delitos a nivel de registro de la Policía Nacional, con información del sistema SIEDCO/GICRI-DIJIN.

Archivo utilizado: `recursos/INFORMACIÓN_DE_DELITOS_A_NIVEL_DE_REGISTRO_AÑO_2025_3.xlsx`.

## Población analizada

Registros cuyo campo `DEPARTAMENTO` sea `BOYACÁ` y cuyo campo `DELITOS` sea exactamente:

`(05022) Hurto a personas`

El archivo completo contiene otras categorías delictivas, pero quedan fuera del alcance principal para mantener una pregunta de decisión específica y coherente con la ficha del taller.

## Periodo

Del 1 de enero al 31 de diciembre de 2025.

Las cifras se interpretarán como registros de delitos denunciados, no como una medición completa de todos los hechos ocurridos.

## Unidad de análisis

Municipio-mes.

Los registros individuales se agregarán por municipio y mes para construir el conteo mensual de hurtos.

## Problema de decisión

¿Cómo orientar la distribución territorial y temporal de recursos de seguridad en Boyacá usando los patrones observados de hurto a personas?

El análisis servirá como apoyo para priorizar municipios y temporadas, no como mecanismo automático para tomar decisiones sobre personas.

## Objetivo supervisado

Predecir el conteo mensual de hurtos a personas por municipio.

Variable objetivo inicial: suma de `CANTIDAD` por municipio y mes.

Modelos previstos:

- Regresión de Poisson como línea base.
- Gradient Boosting como modelo comparativo.

La evaluación se hará respetando el orden temporal y se priorizarán MAE, RMSE y Poisson deviance. No se usará Accuracy como métrica principal de regresión.

## Objetivo no supervisado

Identificar perfiles de municipios según volumen, tasa y características del hurto.

Variables candidatas:

- Tasa de hurtos por 100.000 habitantes.
- Distribución por arma o medio empleado.
- Distribución por género y grupo de edad.
- Estacionalidad mensual.

Técnicas previstas: K-Means para segmentación e Isolation Forest para anomalías.

## Variables principales

- `ARMAS MEDIOS`: medio empleado o ausencia de arma.
- `DEPARTAMENTO`: departamento del hecho.
- `MUNICIPIO`: municipio del hecho.
- `FECHA HECHO`: fecha del hecho.
- `GENERO`: género registrado.
- `*AGRUPA EDAD PERSONA*`: grupo de edad.
- `CODIGO DANE`: código territorial.
- `MES`: mes del hecho.
- `CANTIDAD`: cantidad registrada.

## Fuentes adicionales requeridas

- Población de los municipios de Boyacá del DANE para calcular tasas por 100.000 habitantes.
- Datos de 2024 si se desea calcular variación interanual.

## Entregables del proyecto

1. Informe técnico con EDA, metodología, modelos, métricas, limitaciones y conclusiones.
2. Repositorio con código reproducible.
3. Dashboard con KPIs, tendencias, distribución territorial y resultados de modelos.

## Límites y uso responsable

- Los datos representan delitos denunciados y pueden contener subregistro.
- No se realizarán predicciones ni clasificaciones sobre individuos.
- Los resultados se presentarán de forma agregada por municipio y periodo.
- Las anomalías se interpretarán como señales para revisión, no como prueba de aumento real de criminalidad.
- Se documentará la fecha de extracción y cualquier cambio posterior en la fuente.
