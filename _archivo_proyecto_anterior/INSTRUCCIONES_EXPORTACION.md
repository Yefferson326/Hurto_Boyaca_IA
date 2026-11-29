# Instrucciones de instalación y ejecución

## 1. Requisitos

- Python 3.10 o superior.
- Terminal.
- macOS, Linux o Windows.

## 2. Crear el entorno virtual

Desde la carpeta raíz del proyecto:

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## 3. Regenerar el análisis

```bash
python desarrollo/01_eda_boyaca.py
python desarrollo/02_modelos_boyaca.py
python desarrollo/03_clustering_boyaca.py
```

Estos comandos actualizan las tablas, métricas, predicciones, perfiles y gráficos de `salidas/`.

## 4. Regenerar los diagramas

```bash
python diagramas/generar_diagramas.py
```

## 5. Ejecutar el dashboard

```bash
python app/dashboard.py
```

Abrir en el navegador:

```text
http://127.0.0.1:5000/
```

Para detenerlo, regresar a la Terminal y presionar `Ctrl+C`.

## 6. Contenido del proyecto

- `recursos/`: fuentes policiales, población DANE y documentos de contexto.
- `desarrollo/`: scripts de EDA, modelos y clustering.
- `salidas/`: CSV, métricas, predicciones, reportes y gráficos.
- `app/`: dashboard Flask con Bootstrap y Plotly.
- `diagramas/`: arquitectura, flujo, clases, relaciones y estructura CSV.
- `informe_tecnico.md`: informe técnico.
- `presentacion.md`: guion para la socialización.

## 7. Alcance

El proyecto analiza registros de `Hurto a personas` en el departamento de Boyacá durante 2025. Las cifras corresponden a delitos denunciados y deben interpretarse considerando subregistro y diferencias en los patrones de denuncia.

El modelo no clasifica personas ni debe usarse como mecanismo automático de vigilancia individual.
