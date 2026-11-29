# EDA inicial: hurto a personas en Boyacá

- Archivo: `INFORMACIÓN_DE_DELITOS_A_NIVEL_DE_REGISTRO_AÑO_2025_3.xlsx`
- Filtro de departamento: `BOYACÁ`
- Filtro de delito: `(05022) Hurto a personas`
- Filas cargadas del archivo: **773.961**
- Filas filtradas: **3.309**
- Suma de `CANTIDAD`: **3.309**
- Municipios con registros: **102**
- Municipios con población DANE vinculada: **102**
- Municipios incluidos en la cuadrícula de modelado: **123**
- Fecha mínima: **2025-01-01**
- Fecha máxima: **2025-12-31**
- Filas duplicadas exactas: **812**
- Grupos de filas duplicadas exactas: **521**

## Faltantes

No se encontraron faltantes.

## Diagnóstico de duplicados

Se identificaron **812** filas repetidas después de la primera aparición, agrupadas en **521** patrones exactos.

No se eliminaron automáticamente. El archivo no contiene un identificador único de caso; por tanto, dos filas idénticas pueden representar dos hechos distintos ocurridos bajo las mismas categorías. Para el análisis municipal-mensual se conservan y se agregan mediante la suma de `CANTIDAD`.

## Hurtos por mes

|   mes |   registros |
|------:|------------:|
|     1 |         283 |
|     2 |         256 |
|     3 |         230 |
|     4 |         227 |
|     5 |         291 |
|     6 |         264 |
|     7 |         339 |
|     8 |         296 |
|     9 |         252 |
|    10 |         317 |
|    11 |         253 |
|    12 |         301 |

## Municipios con más hurtos

| municipio             |   registros |
|:----------------------|------------:|
| Tunja                 |        1178 |
| Sogamoso              |         630 |
| Duitama               |         478 |
| Chiquinquirá          |         217 |
| Puerto Boyacá         |          97 |
| Paipa                 |          73 |
| Moniquirá             |          52 |
| Villa de Leyva        |          44 |
| Nobsa                 |          38 |
| Ventaquemada          |          27 |
| Samacá                |          24 |
| Tibasosa              |          20 |
| Garagoa               |          19 |
| Motavita              |          19 |
| Santa Rosa de Viterbo |          17 |

## Municipios con mayor tasa (mínimo 10 hurtos)

| municipio      |   tasa_x_100k |
|:---------------|--------------:|
| Tunja          |       621.111 |
| Sogamoso       |       457.055 |
| Chiquinquirá   |       372.423 |
| Motavita       |       364.054 |
| Duitama        |       351.494 |
| Villa de Leyva |       224.112 |
| Nobsa          |       222.339 |
| Moniquirá      |       217.901 |
| Arcabuco       |       216.752 |
| Soracá         |       209.239 |
| Puerto Boyacá  |       202.92  |
| Paipa          |       189.448 |
| Ventaquemada   |       157.425 |
| Tibasosa       |       146.542 |
| Tuta           |       145.79  |

## Medio empleado

| medio                       |   registros |
|:----------------------------|------------:|
| SIN EMPLEO DE ARMAS         |        2599 |
| ARMA BLANCA / CORTOPUNZANTE |         387 |
| CONTUNDENTES                |         138 |
| ARMA DE FUEGO               |         127 |
| NO REPORTADO                |          54 |
| ESCOPOLAMINA                |           4 |

## Género

| género    |   registros |
|:----------|------------:|
| MASCULINO |        1869 |
| FEMENINO  |        1440 |

## Grupo de edad

| grupo_edad       |   registros |
|:-----------------|------------:|
| DE 18 AÑOS Y MÁS |        3252 |
| DE 14 A 17 AÑOS  |          54 |
| DE 0 A 14 AÑOS   |           3 |

## Observaciones iniciales

- La suma de `CANTIDAD` se utilizará como conteo para la tabla municipio-mes.
- Las filas duplicadas exactas se conservan por ausencia de un identificador único de caso; se documentan en `duplicados_boyaca_diagnostico.csv`.
- La población incorporada corresponde a la proyección municipal 2025 del DANE, área geográfica Total.
- El archivo cubre 2025; no permite calcular variación interanual sin datos de otro año.
