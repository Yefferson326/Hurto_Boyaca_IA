# Diagramas del proyecto

Imágenes técnicas generadas por `generar_diagramas.py`:

- `01_arquitectura.png`: componentes y capas del sistema.
- `02_clases_metodos.png`: responsabilidades lógicas y métodos principales.
- `03_flujo_ejecucion.png`: ejecución de una consulta municipal desde el navegador hasta la respuesta de Flask.
- `04_bd_relaciones.png`: entidades, claves y relaciones del modelo lógico.
- `05_csv_modelado.png`: columnas y uso del CSV municipio-mes.
- `06_pipeline_decision.png`: recorrido de extremo a extremo.

Para regenerarlas:

```bash
source .venv/bin/activate
python diagramas/generar_diagramas.py
```
