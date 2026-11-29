"""Genera las seis láminas técnicas en formato 16:9 desde la raíz del proyecto."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.transforms import Bbox

OUT = Path(__file__).resolve().parent
INK, GREEN, GREY = "#163545", "#08695F", "#425967"
PAPER, MINT, WHITE = "#F7F8F3", "#E2F2E9", "#FFFFFF"


class Lamina:
    def __init__(self, numero, titulo, subtitulo):
        self.fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=PAPER)
        self.ax = self.fig.add_axes([0, 0, 1, 1], xlim=(0, 1600), ylim=(900, 0))
        self.ax.axis("off")
        self.textos = []
        self.texto(70, 32, 1450, 38, f"BOYACÁ  /  DOCUMENTACIÓN TÉCNICA                                        {numero} DE 06", 14, GREEN, True)
        self.texto(70, 93, 1460, 90, titulo, 37, INK, True)
        self.texto(70, 183, 1460, 70, subtitulo, 19, GREY)

    def texto(self, x, y, w, h, cadena, tam=18, color=INK, negrita=False, mono=False):
        artista = self.ax.text(x, y, cadena, va="top", fontsize=tam, color=color,
                               family="DejaVu Sans Mono" if mono else "DejaVu Sans",
                               weight="bold" if negrita else "normal", linespacing=1.35)
        self.textos.append((artista, (x, y, w, h)))

    def caja(self, x, y, w, h, titulo, detalle, destacado=False):
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=12",
                          facecolor=MINT if destacado else WHITE, edgecolor="#B3C7BE", linewidth=1))
        self.texto(x+20, y+18, w-40, 46, titulo, 21, GREEN, True)
        self.texto(x+20, y+72, w-40, h-84, detalle, 17)

    def flecha(self, x, y, xx, yy):
        self.ax.add_patch(FancyArrowPatch((x,y),(xx,yy), arrowstyle="-|>", mutation_scale=18,
                          color=GREEN, linewidth=1.8, shrinkA=4, shrinkB=4))

    def tabla(self, anchos, cabecera, filas, alto=72):
        x0, y0 = 70, 278
        for i, fila in enumerate([cabecera, *filas]):
            y = y0 + i*alto
            self.ax.add_patch(Rectangle((x0,y), sum(anchos),alto,
                              facecolor=GREEN if i==0 else (WHITE if i%2 else MINT), edgecolor="none"))
            x = x0
            for j,(valor,ancho) in enumerate(zip(fila,anchos)):
                self.texto(x+15,y+16,ancho-26,alto-20,valor,16 if i else 15,
                           WHITE if i==0 else INK, i==0 or j==0)
                x += ancho

    def guardar(self, archivo, nota):
        self.texto(70, 817, 1460, 60, nota, 16, GREY)
        self.fig.canvas.draw()
        renderer = self.fig.canvas.get_renderer()
        anteriores = []
        for artista,(x,y,w,h) in self.textos:
            real = artista.get_window_extent(renderer)
            zona = Bbox.from_extents(*self.ax.transData.transform((x,y+h)),
                                     *self.ax.transData.transform((x+w,y)))
            if not zona.contains(*real.min) or not zona.contains(*real.max):
                raise ValueError(f"Texto fuera del espacio previsto: {artista.get_text()}")
            if any(real.overlaps(otro) for otro in anteriores):
                raise ValueError(f"Solapamiento: {artista.get_text()}")
            anteriores.append(real)
        self.fig.savefig(OUT / archivo, facecolor=PAPER)
        plt.close(self.fig)


def arquitectura():
    d = Lamina("01", "Arquitectura del proyecto", "Cada fila muestra qué lee un componente y qué entrega al siguiente usuario o proceso.")
    d.tabla([385,390,685], ["Entrada","Componente","Salida"], [
        ["Excel policial y DANE","01_eda_boyaca.py","CSV de conteos, población, tasas y tabla de modelado"],
        ["CSV municipio-mes","02_modelos_boyaca.py","Predicciones, métricas y gráfico de comparación"],
        ["Excel policial y DANE","03_clustering_boyaca.py","Grupos municipales, evaluación de K y gráfico PCA"],
        ["CSV del EDA y de grupos","Flask · dashboard.py","Página con indicadores y gráficos Plotly por municipio"],
    ],96)
    d.guardar("01_arquitectura.png","El tablero lee resultados guardados en salidas/ al recibir una consulta.")


def metodos():
    d = Lamina("02", "Funciones del proyecto y clases que utilizan", "Los módulos de Python coordinan las operaciones de pandas, scikit-learn, Flask y Plotly.")
    d.caja(70,280,706,220,"Preparación · main()","pandas.read_excel() carga las dos fuentes.\nDataFrame.groupby() agrega los conteos.\nDataFrame.merge() incorpora la población.")
    d.caja(822,280,706,220,"Predicción · main()","Pipeline.fit() entrena Poisson y Gradient Boosting.\nPipeline.predict() estima los conteos.\nmetrics() calcula los errores sobre la prueba.",True)
    d.caja(70,540,706,220,"Agrupamiento · main()","StandardScaler.fit_transform() escala las variables.\nKMeans.fit_predict() asigna los grupos.\nPCA.fit_transform() genera las coordenadas del gráfico.",True)
    d.caja(822,540,706,220,"Dashboard · index()","load_data() lee los CSV.\nfig_html() convierte cada gráfico Plotly a HTML.\nrender_template_string() devuelve la página.")
    d.guardar("02_clases_metodos.png","Cada main() pertenece a su propio script. Flask invoca index() cuando el navegador solicita la ruta principal.")


def ejecucion():
    d = Lamina("03","Ejecución de una consulta al dashboard","Ejemplo: el usuario selecciona Tunja con el servidor Flask en marcha.")
    d.tabla([105,360,995],["Orden","Quién interviene","Qué ocurre"],[
        ["01","Navegador","Envía GET /?municipio=Tunja al servidor local."],
        ["02","Flask · index()","Llama a load_data(), que abre los CSV de salidas/."],
        ["03","pandas","Filtra los registros municipales y calcula los indicadores de Tunja."],
        ["04","Plotly · fig_html()","Construye los gráficos y prepara su representación en HTML."],
        ["05","Flask y navegador","Flask devuelve la página. El navegador muestra el resultado."],
    ],82)
    d.guardar("03_flujo_ejecucion.png","Inicio del servidor desde la raíz del proyecto: python app/dashboard.py")


def relaciones():
    d = Lamina("04","Relaciones entre los datos","El proyecto guarda los datos en Excel y CSV. El código DANE identifica a cada municipio.")
    d.caja(70,275,660,165,"Población municipal","Un registro por municipio en 2025.\nClave: CODIGO DANE.",True)
    d.caja(870,275,660,165,"Registros policiales","Un municipio puede aparecer en muchos hechos.\nEl archivo carece de identificador único de caso.")
    d.flecha(730,357,870,357)
    d.caja(70,555,660,180,"Tabla de modelado","12 meses por cada municipio.\nClave compuesta: CODIGO DANE + MES.",True)
    d.caja(870,555,660,180,"Resumen anual","Una fila por municipio con denuncias.\nSuma CANTIDAD y vincula la población por código.")
    d.flecha(400,440,400,555)
    d.flecha(1200,440,1200,555)
    d.guardar("04_bd_relaciones.png","Ambas tablas de resultados combinan los conteos policiales con la proyección municipal del DANE.")


def csv():
    d = Lamina("05","Diccionario del CSV municipio-mes","modelado_boyaca_municipio_mes.csv   /   123 municipios × 12 meses de 2025")
    d.tabla([420,190,635,215],["Columna","Tipo lógico","Interpretación","Ejemplo"],[
        ["CODIGO DANE","Texto","Identificador territorial","15001"],
        ["MUNICIPIO","Texto","Nombre del municipio","Tunja"],
        ["MES","Entero","Mes del hecho (1 a 12)","1"],
        ["POBLACION_2025","Numérico","Población proyectada del municipio","189.660"],
        ["HURTOS","Entero","Conteo mensual registrado","80"],
        ["TASA_MENSUAL_X_100K","Decimal","HURTOS ÷ población × 100.000","42,18"],
    ],70)
    d.guardar("05_csv_modelado.png","El ejemplo corresponde a enero en Tunja. Un cero en HURTOS indica ausencia de registros en la fuente.")


def decision():
    d = Lamina("06","Cómo interpretar los resultados","Tres lecturas del mismo estudio apoyan preguntas distintas sobre Boyacá.")
    for x,titulo,detalle in [
        (70,"Volumen y tasa","Tunja registró 1.178 denuncias\nen 2025. Su tasa anual fue de\n621,1 por 100.000 habitantes."),
        (568,"Pronóstico mensual","El promedio histórico municipal\ntuvo el menor error absoluto\nmedio: 0,969 en la prueba."),
        (1066,"Perfiles municipales","K-Means agrupó los 102\nmunicipios con registros en dos\nperfiles, de 98 y 4 integrantes."),
    ]:
        d.caja(x,315,462,265,titulo,detalle, x==568)
    d.texto(70,653,1460,90,"¿Qué patrones de denuncia conviene revisar con los equipos locales?",24,INK,True)
    d.guardar("06_pipeline_decision.png","La interpretación depende del subregistro y de la cobertura temporal, limitada a 2025.")


if __name__ == "__main__":
    for dibujar in (arquitectura, metodos, ejecucion, relaciones, csv, decision):
        dibujar()

