# -*- coding: utf-8 -*-
"""
Widgets personalizados para la interfaz de usuario.
Contiene componentes reutilizables como gráficos personalizados.
"""

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtChart import QChart, QLineSeries, QAreaSeries, QChartView
from PyQt5.QtGui import QPen
from PyQt5.QtCore import Qt

from utils import get_resource_path


class CustomChart:
    """Clase para crear gráficos personalizados con diferentes configuraciones."""
    
    def __init__(
        self,
        title="Voltage Chart",
        object_name="cusChart",
        sample_count=64,
        area_series_color="#80FF0000",
        line_series_color="#E74C3C",
        axis_x_label="Samples",
        axis_y_label="Voltage",
        axis_x_range=(0, 64),
        axis_y_range=(0.5, 1.2),
        **chart_kwargs,
    ):
        """
        Inicializa un gráfico personalizado.
        
        Args:
            title: Título del gráfico
            object_name: Nombre del objeto para Qt
            sample_count: Número de muestras a mostrar
            area_series_color: Color del área del gráfico
            line_series_color: Color de la línea
            axis_x_label: Etiqueta del eje X
            axis_y_label: Etiqueta del eje Y
            axis_x_range: Rango del eje X (min, max)
            axis_y_range: Rango del eje Y (min, max)
            **chart_kwargs: Argumentos adicionales para personalización
        """
        self.samples = [0.0] * sample_count
        self.sample_count = sample_count
        self.axis_y_range = axis_y_range

        # Crear elementos del gráfico
        self.chart = QChart()
        self.chartView = QChartView(self.chart)
        self.upperSeries = QLineSeries()
        self.lowerSeries = QLineSeries()
        self.areaSeries = QAreaSeries(self.upperSeries, self.lowerSeries)
        self.lineSeries = QLineSeries()
        self.lineSeriesShadow = QLineSeries()

        # Añadir series al gráfico
        self.chart.addSeries(self.areaSeries)
        self.chart.addSeries(self.lineSeries)
        self.chart.addSeries(self.lineSeriesShadow)

        # Personalizar apariencia del gráfico
        self.chart.setTheme(QChart.ChartThemeDark)
        self.chart.setBackgroundRoundness(0)
        self.chart.legend().hide()
        self.chart.createDefaultAxes()
        self.chart.setMargins(QtCore.QMargins(0, 0, 0, 0))
        self.chart.layout().setContentsMargins(0, 0, 0, 0)
        self.chart.setTitle(title)
        self.chart.setTitleFont(QtGui.QFont("Arial", 8))

        # Establecer colores de series
        self.areaSeries.setBrush(QtGui.QColor(area_series_color))

        pen = self.lineSeries.pen()
        pen.setBrush(QtGui.QColor(line_series_color))
        pen.setStyle(Qt.PenStyle.DotLine)
        self.lineSeries.setPen(pen)

        # Configurar ejes
        axis_x = self.chart.axes(QtCore.Qt.Horizontal)[0]
        axis_x.setTitleText(axis_x_label)
        axis_x.setRange(*axis_x_range)
        axis_x.setLabelsFont(QtGui.QFont("Arial", 6))
        axis_x.setTickCount(int(sample_count / 4))

        axis_y = self.chart.axes(QtCore.Qt.Vertical)[0]
        axis_y.setTitleText(axis_y_label)
        axis_y.setRange(*axis_y_range)
        axis_y.setLabelsFont(QtGui.QFont("Arial", 6))
        axis_y.setTickCount(4)

        # Aplicar personalizaciones adicionales
        for key, value in chart_kwargs.items():
            setattr(self.chart, key, value)
        
        self.chartView.setObjectName(object_name)
        self.chartView.setRenderHint(QtGui.QPainter.Antialiasing)

        # Configurar etiquetas de puntos
        self.lineSeriesShadow.setPointLabelsVisible(True)
        self.lineSeriesShadow.setPointLabelsClipping(False)
        self.lineSeriesShadow.setPointLabelsFormat("@yPoint")

    def update_data(self, sample: float) -> None:
        """
        Actualiza los datos del gráfico con una nueva muestra.
        
        Args:
            sample: Nueva muestra a añadir
        """
        if len(self.samples) >= self.sample_count - 1:
            self.samples.pop(0)
        self.samples.append(sample)

        self.upperSeries.clear()
        self.lowerSeries.clear()
        for i, value in enumerate(self.samples):
            self.upperSeries.append(i, value)
            self.lowerSeries.append(i, 0)

        # Hack para prevenir que las etiquetas se corten
        self.upperSeries.append(len(self.samples), self.axis_y_range[1] * 1.2)
        self.lowerSeries.append(len(self.samples), 0)

        self.lineSeries.clear()
        self.lineSeries.append(0, sample)
        self.lineSeries.append(self.sample_count - 1, sample)

        self.lineSeriesShadow.clear()
        self.lineSeriesShadow.append(20, sample)

    def set_title(self, title: str) -> None:
        """
        Establece el título del gráfico.
        
        Args:
            title: Nuevo título
        """
        self.chart.setTitle(title)

    def set_y_range(self, min_val: float, max_val: float) -> None:
        """
        Establece el rango del eje Y.
        
        Args:
            min_val: Valor mínimo
            max_val: Valor máximo
        """
        self.axis_y_range = (min_val, max_val)
        axis_y = self.chart.axes(QtCore.Qt.Vertical)[0]
        axis_y.setRange(min_val, max_val)

