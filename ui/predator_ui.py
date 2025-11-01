# -*- coding: utf-8 -*-
"""
Interfaz de usuario de PredatorSense.
Contiene la definición de la UI generada desde Qt Designer.
"""

from PyQt5 import QtCore, QtGui, QtWidgets
from .widgets import CustomChart
from utils import get_resource_path

# Estilos CSS para la aplicación
logo_path = get_resource_path('PredatorLogo.png').replace('\\', '/')
stylesheet = '''
QWidget #tab, #monitoring_tab {
    background-image: url(''' + logo_path + ''');
    background-repeat: no-repeat;
    background-position: top center;
    background-color: #252525;
}
QGroupBox {
    color: blue;
    font: bold;
    border: 1px solid silver;
    border-radius: 6px;
    margin-top: 6px;
}
QGroupBox#monitoring_box {
    border: 0px dotted gray;
    margin: 0 0 0 0;
}
QGroupBox #powerStatusLabel, #batteryStatusLabel, #batteryChargeLimitLabel, 
#predatorModeLabel, #cpuTempLabel, #gpuTempLabel, #sysTempLabel, #cpuFanSpeedLabel, 
#gpuFanSpeedLabel, #voltageLabel, #voltageMinMaxLabel, #voltageAverageLabel {
    color: gray;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top center;
    color: white;
}
'''


class Ui_PredatorSense(object):
    """Clase que define la interfaz de usuario de PredatorSense."""

    WIDTH = 600
    HEIGHT = 730

    def setupUI(self, PredatorSense):
        """Configura la interfaz de usuario."""
        
        # Crear ventana
        PredatorSense.setObjectName("PredatorSense")
        PredatorSense.setWindowTitle("Predator Sense™")
        PredatorSense.setWindowModality(QtCore.Qt.NonModal)
        
        # Configurar fuentes
        font = QtGui.QFont()
        font.setFamily("TT Squares")
        font.setWeight(QtGui.QFont.Light)

        boldfont = QtGui.QFont()
        boldfont.setFamily("DejaVu Sans")
        boldfont.setWeight(QtGui.QFont.Black)

        # Widget principal de pestañas
        container_layout = QtWidgets.QVBoxLayout(PredatorSense)
        container_layout.setContentsMargins(0, 0, 0, 0)

        self.fan_control_tab = QtWidgets.QTabWidget(PredatorSense)
        self.fan_control_tab.setFont(font)
        self.fan_control_tab.setAccessibleName("Predator Sense")
        self.fan_control_tab.setObjectName("tabWidget")
        self.fan_control_tab.setMinimumSize(self.WIDTH, self.HEIGHT)

        # Pestaña principal
        self.tab = QtWidgets.QWidget(PredatorSense)
        self.tab.setObjectName("tab")

        # Pestaña de monitoreo
        self.monitoring_tab = QtWidgets.QWidget(PredatorSense)
        self.monitoring_tab.setObjectName("monitoring_tab")
        
        # Añadir pestañas
        self.fan_control_tab.addTab(self.tab, "Home")
        self.fan_control_tab.addTab(self.monitoring_tab, "Monitoring")

        container_layout.addWidget(self.fan_control_tab)

        # Aplicar estilos
        self.tab.setStyleSheet(stylesheet)
        self.monitoring_tab.setStyleSheet(stylesheet)

        # Layout principal de la pestaña Home
        self.mainLayout = QtWidgets.QVBoxLayout(self.tab)
        self.mainLayout.setContentsMargins(20, 80, 20, 20)
        self.mainLayout.setSpacing(12)

        # Crear todos los widgets de la interfaz
        self._create_status_group(PredatorSense, font, boldfont)

        self.middleLayout = QtWidgets.QHBoxLayout()
        self.middleLayout.setSpacing(12)
        self.mainLayout.addLayout(self.middleLayout)
        self._create_temperature_group(PredatorSense, font, boldfont)
        self._create_fan_group(PredatorSense, font, boldfont)
        self._create_misc_group(PredatorSense, font, boldfont)
        self.middleLayout.setStretch(0, 1)
        self.middleLayout.setStretch(1, 1)
        self.middleLayout.setStretch(2, 1)

        self._create_undervolt_group(PredatorSense, font, boldfont)

        self.controlsLayout = QtWidgets.QHBoxLayout()
        self.controlsLayout.setSpacing(12)
        self.mainLayout.addLayout(self.controlsLayout)
        self._create_cpu_fan_group(PredatorSense, font, boldfont)
        self._create_global_group(PredatorSense, font, boldfont)
        self._create_gpu_fan_group(PredatorSense, font, boldfont)
        self.controlsLayout.setStretch(0, 1)
        self.controlsLayout.setStretch(1, 1)
        self.controlsLayout.setStretch(2, 1)

        self._create_buttons(PredatorSense, font, boldfont)

        self.mainLayout.addStretch()

        self._create_monitoring_tab(PredatorSense, font, boldfont)

        # Conectar señales de ventiladores
        self._connect_fan_signals()

        # Configurar textos iniciales
        self._set_initial_texts()

    def _create_status_group(self, parent, font, boldfont):
        """Crea el grupo de estado del sistema."""
        status_layout = QtWidgets.QHBoxLayout()
        status_layout.setSpacing(12)

        self.status_box = QtWidgets.QGroupBox(self.tab)
        self.status_box.setFont(boldfont)
        self.status_box.setObjectName("status_box")
        status_grid = QtWidgets.QGridLayout(self.status_box)
        status_grid.setContentsMargins(12, 16, 12, 12)
        status_grid.setHorizontalSpacing(16)
        status_grid.setVerticalSpacing(6)
        status_grid.setColumnStretch(1, 1)

        self.powerStatusLabel = QtWidgets.QLabel(self.status_box)
        self.powerStatusLabel.setObjectName("powerStatusLabel")
        self.powerStatusLabel.setFont(boldfont)
        self.powerStatusLabel.setText("Power Status:")
        self.powerStatusValue = QtWidgets.QLabel(self.status_box)
        self.powerStatusValue.setObjectName("powerStatusValue")
        self.powerStatusValue.setFont(font)
        self.powerStatusValue.setMinimumWidth(220)
        status_grid.addWidget(self.powerStatusLabel, 0, 0)
        status_grid.addWidget(self.powerStatusValue, 0, 1)

        self.batteryStatusLabel = QtWidgets.QLabel(self.status_box)
        self.batteryStatusLabel.setObjectName("batteryStatusLabel")
        self.batteryStatusLabel.setFont(boldfont)
        self.batteryStatusLabel.setText("Battery Status:")
        self.batteryStatusValue = QtWidgets.QLabel(self.status_box)
        self.batteryStatusValue.setObjectName("batteryStatusValue")
        self.batteryStatusValue.setFont(font)
        self.batteryStatusValue.setMinimumWidth(220)
        status_grid.addWidget(self.batteryStatusLabel, 1, 0)
        status_grid.addWidget(self.batteryStatusValue, 1, 1)

        self.batteryChargeLimitLabel = QtWidgets.QLabel(self.status_box)
        self.batteryChargeLimitLabel.setObjectName("batteryChargeLimitLabel")
        self.batteryChargeLimitLabel.setFont(boldfont)
        self.batteryChargeLimitLabel.setText("Charge Limit:")
        self.batteryChargeLimitValue = QtWidgets.QLabel(self.status_box)
        self.batteryChargeLimitValue.setObjectName("batteryChargeLimitValue")
        self.batteryChargeLimitValue.setFont(font)
        self.batteryChargeLimitValue.setMinimumWidth(220)
        status_grid.addWidget(self.batteryChargeLimitLabel, 2, 0)
        status_grid.addWidget(self.batteryChargeLimitValue, 2, 1)

        self.predatorModeLabel = QtWidgets.QLabel(self.status_box)
        self.predatorModeLabel.setObjectName("predatorModeLabel")
        self.predatorModeLabel.setFont(boldfont)
        self.predatorModeLabel.setText("Predator Mode:")
        self.predatorModeValue = QtWidgets.QLabel(self.status_box)
        self.predatorModeValue.setObjectName("predatorModeValue")
        self.predatorModeValue.setFont(font)
        self.predatorModeValue.setMinimumWidth(220)
        status_grid.addWidget(self.predatorModeLabel, 3, 0)
        status_grid.addWidget(self.predatorModeValue, 3, 1)

        status_layout.addWidget(self.status_box, stretch=2)

        self.predMode = QtWidgets.QGroupBox(self.tab)
        self.predMode.setFont(boldfont)
        self.predMode.setObjectName("predMode")
        mode_layout = QtWidgets.QVBoxLayout(self.predMode)
        mode_layout.setContentsMargins(12, 16, 12, 12)
        mode_layout.setSpacing(6)

        self.quietModeCB = QtWidgets.QRadioButton(self.predMode)
        self.quietModeCB.setFont(font)
        self.quietModeCB.setObjectName("quietModeCB")
        mode_layout.addWidget(self.quietModeCB)

        self.defaultModeCB = QtWidgets.QRadioButton(self.predMode)
        self.defaultModeCB.setFont(font)
        self.defaultModeCB.setObjectName("defaultModeCB")
        mode_layout.addWidget(self.defaultModeCB)

        self.extremeModeCB = QtWidgets.QRadioButton(self.predMode)
        self.extremeModeCB.setFont(font)
        self.extremeModeCB.setObjectName("extremeModeCB")
        mode_layout.addWidget(self.extremeModeCB)

        self.turboModeCB = QtWidgets.QRadioButton(self.predMode)
        self.turboModeCB.setFont(font)
        self.turboModeCB.setObjectName("turboModeCB")
        mode_layout.addWidget(self.turboModeCB)
        mode_layout.addStretch()

        status_layout.addWidget(self.predMode, stretch=1)
        self.mainLayout.addLayout(status_layout)

    def _create_misc_group(self, parent, font, boldfont):
        """Crea el grupo de configuraciones misceláneas."""
        self.misc_box = QtWidgets.QGroupBox(self.tab)
        self.misc_box.setFont(boldfont)
        self.misc_box.setObjectName("misc_box")

        layout = QtWidgets.QVBoxLayout(self.misc_box)
        layout.setContentsMargins(12, 16, 12, 12)
        layout.setSpacing(6)

        self.KBTimerCB = QtWidgets.QCheckBox(self.misc_box)
        self.KBTimerCB.setFont(font)
        self.KBTimerCB.setObjectName("global_KBTimer")
        layout.addWidget(self.KBTimerCB)

        self.LCDOverdriveCB = QtWidgets.QCheckBox(self.misc_box)
        self.LCDOverdriveCB.setFont(font)
        self.LCDOverdriveCB.setObjectName("LCDOverdrive")
        layout.addWidget(self.LCDOverdriveCB)

        self.usbChargingCB = QtWidgets.QCheckBox(self.misc_box)
        self.usbChargingCB.setFont(font)
        self.usbChargingCB.setObjectName("usbCharging")
        layout.addWidget(self.usbChargingCB)

        self.chargeLimit = QtWidgets.QCheckBox(self.misc_box)
        self.chargeLimit.setFont(font)
        self.chargeLimit.setObjectName("ChargeLimit")
        layout.addWidget(self.chargeLimit)

        layout.addStretch()
        self.middleLayout.addWidget(self.misc_box, stretch=1)

    def _create_temperature_group(self, parent, font, boldfont):
        """Crea el grupo de temperaturas."""
        self.temp_box = QtWidgets.QGroupBox(self.tab)
        self.temp_box.setFont(boldfont)
        self.temp_box.setObjectName("temp_box")

        temp_layout = QtWidgets.QFormLayout(self.temp_box)
        temp_layout.setContentsMargins(12, 16, 12, 12)
        temp_layout.setHorizontalSpacing(20)
        temp_layout.setVerticalSpacing(6)

        self.cpuTempLabel = QtWidgets.QLabel(self.temp_box)
        self.cpuTempLabel.setObjectName("cpuTempLabel")
        self.cpuTempLabel.setText("CPU:")
        self.cpuTempLabel.setFont(boldfont)
        self.cpuTempValue = QtWidgets.QLabel(self.temp_box)
        self.cpuTempValue.setObjectName("cpuTempValue")
        self.cpuTempValue.setFont(font)
        temp_layout.addRow(self.cpuTempLabel, self.cpuTempValue)

        self.gpuTempLabel = QtWidgets.QLabel(self.temp_box)
        self.gpuTempLabel.setObjectName("gpuTempLabel")
        self.gpuTempLabel.setText("GPU:")
        self.gpuTempLabel.setFont(boldfont)
        self.gpuTempValue = QtWidgets.QLabel(self.temp_box)
        self.gpuTempValue.setObjectName("gpuTempValue")
        self.gpuTempValue.setFont(font)
        temp_layout.addRow(self.gpuTempLabel, self.gpuTempValue)

        self.sysTempLabel = QtWidgets.QLabel(self.temp_box)
        self.sysTempLabel.setObjectName("sysTempLabel")
        self.sysTempLabel.setText("SYS:")
        self.sysTempLabel.setFont(boldfont)
        self.sysTempValue = QtWidgets.QLabel(self.temp_box)
        self.sysTempValue.setObjectName("sysTempValue")
        self.sysTempValue.setFont(font)
        temp_layout.addRow(self.sysTempLabel, self.sysTempValue)

        self.middleLayout.addWidget(self.temp_box, stretch=1)

    def _create_fan_group(self, parent, font, boldfont):
        """Crea el grupo de velocidades de ventiladores."""
        self.fan_box = QtWidgets.QGroupBox(self.tab)
        self.fan_box.setFont(boldfont)
        self.fan_box.setObjectName("fan_box")

        fan_layout = QtWidgets.QFormLayout(self.fan_box)
        fan_layout.setContentsMargins(12, 16, 12, 12)
        fan_layout.setHorizontalSpacing(20)
        fan_layout.setVerticalSpacing(6)

        self.cpuFanSpeedLabel = QtWidgets.QLabel(self.fan_box)
        self.cpuFanSpeedLabel.setObjectName("cpuFanSpeedLabel")
        self.cpuFanSpeedLabel.setText("CPU:")
        self.cpuFanSpeedLabel.setFont(boldfont)
        self.cpuFanSpeedValue = QtWidgets.QLabel(self.fan_box)
        self.cpuFanSpeedValue.setObjectName("cpuFanSpeedValue")
        self.cpuFanSpeedValue.setFont(font)
        self.cpuFanSpeedValue.setMinimumWidth(110)
        fan_layout.addRow(self.cpuFanSpeedLabel, self.cpuFanSpeedValue)

        self.gpuFanSpeedLabel = QtWidgets.QLabel(self.fan_box)
        self.gpuFanSpeedLabel.setObjectName("gpuFanSpeedLabel")
        self.gpuFanSpeedLabel.setText("GPU:")
        self.gpuFanSpeedLabel.setFont(boldfont)
        self.gpuFanSpeedValue = QtWidgets.QLabel(self.fan_box)
        self.gpuFanSpeedValue.setObjectName("gpuFanSpeedValue")
        self.gpuFanSpeedValue.setFont(font)
        self.gpuFanSpeedValue.setMinimumWidth(110)
        fan_layout.addRow(self.gpuFanSpeedLabel, self.gpuFanSpeedValue)

        self.middleLayout.addWidget(self.fan_box, stretch=1)

    def _create_undervolt_group(self, parent, font, boldfont):
        """Crea el grupo de undervolting."""
        self.undervolt_box = QtWidgets.QGroupBox(self.tab)
        self.undervolt_box.setFont(boldfont)
        self.undervolt_box.setObjectName("undervolt_box")

        self.undervoltLayout = QtWidgets.QVBoxLayout(self.undervolt_box)
        self.undervoltLayout.setContentsMargins(12, 18, 12, 12)
        self.undervoltLayout.setSpacing(10)
        self.undervoltLayout.setObjectName("undervoltLayout")

        header_layout = QtWidgets.QHBoxLayout()
        header_layout.setSpacing(20)

        self.voltageLabel = QtWidgets.QLabel(self.undervolt_box)
        self.voltageLabel.setText("Voltage:")
        self.voltageLabel.setObjectName("voltageLabel")
        self.voltageLabel.setFont(boldfont)
        header_layout.addWidget(self.voltageLabel)

        self.voltageValue = QtWidgets.QLabel(self.undervolt_box)
        self.voltageValue.setObjectName("voltageValue")
        self.voltageValue.setFont(font)
        header_layout.addWidget(self.voltageValue)

        header_layout.addStretch()

        self.voltageMinMaxLabel = QtWidgets.QLabel(self.undervolt_box)
        self.voltageMinMaxLabel.setText("Min / Max:")
        self.voltageMinMaxLabel.setObjectName("voltageMinMaxLabel")
        self.voltageMinMaxLabel.setFont(boldfont)
        header_layout.addWidget(self.voltageMinMaxLabel)

        self.voltageMinMaxValue = QtWidgets.QLabel(self.undervolt_box)
        self.voltageMinMaxValue.setObjectName("voltageMinMaxValue")
        self.voltageMinMaxValue.setFont(font)
        header_layout.addWidget(self.voltageMinMaxValue)

        header_layout.addStretch()
        self.undervoltLayout.addLayout(header_layout)

        self.undervoltStatus = QtWidgets.QTextBrowser(self.undervolt_box)
        self.undervoltStatus.setObjectName("undervoltStatus")
        self.undervoltStatus.setMinimumHeight(140)
        self.undervoltLayout.addWidget(self.undervoltStatus)

        self.undervoltDetailsLabel = QtWidgets.QLabel(self.undervolt_box)
        self.undervoltDetailsLabel.setObjectName("undervoltDetailsLabel")
        self.undervoltDetailsLabel.setFont(font)
        self.undervoltLayout.addWidget(self.undervoltDetailsLabel)

        self.undervoltTable = QtWidgets.QTableWidget(self.undervolt_box)
        self.undervoltTable.setObjectName("undervoltTable")
        self.undervoltTable.setColumnCount(2)
        self.undervoltTable.setRowCount(0)
        self.undervoltTable.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.undervoltTable.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self.undervoltTable.setFocusPolicy(QtCore.Qt.NoFocus)
        self.undervoltTable.verticalHeader().setVisible(False)
        self.undervoltTable.setHorizontalHeaderLabels(["Metric", "Value"])
        self.undervoltTable.setMinimumHeight(120)
        self.undervoltLayout.addWidget(self.undervoltTable)

        self.mainLayout.addWidget(self.undervolt_box)

    def _create_global_group(self, parent, font, boldfont):
        """Crea el grupo de control global."""
        self.global_box = QtWidgets.QGroupBox(self.tab)
        self.global_box.setFont(boldfont)
        self.global_box.setObjectName("global_box")

        global_layout = QtWidgets.QVBoxLayout(self.global_box)
        global_layout.setContentsMargins(12, 16, 12, 12)
        global_layout.setSpacing(6)

        self.global_auto = QtWidgets.QRadioButton(self.global_box)
        self.global_auto.setFont(font)
        self.global_auto.setChecked(True)
        self.global_auto.setObjectName("global_auto")
        global_layout.addWidget(self.global_auto)

        self.global_turbo = QtWidgets.QRadioButton(self.global_box)
        self.global_turbo.setFont(font)
        self.global_turbo.setObjectName("global_turbo")
        global_layout.addWidget(self.global_turbo)

        global_layout.addStretch()
        self.controlsLayout.addWidget(self.global_box)

    def _create_cpu_fan_group(self, parent, font, boldfont):
        """Crea el grupo de control del ventilador CPU."""
        self.cpu_box = QtWidgets.QGroupBox(self.tab)
        self.cpu_box.setFont(boldfont)
        self.cpu_box.setObjectName("cpu_box")

        cpu_layout = QtWidgets.QHBoxLayout(self.cpu_box)
        cpu_layout.setContentsMargins(12, 16, 12, 12)
        cpu_layout.setSpacing(12)

        buttons_layout = QtWidgets.QVBoxLayout()
        buttons_layout.setSpacing(6)

        self.cpu_auto = QtWidgets.QRadioButton(self.cpu_box)
        self.cpu_auto.setChecked(True)
        self.cpu_auto.setObjectName("cpu_auto")
        self.cpu_auto.setFont(font)
        buttons_layout.addWidget(self.cpu_auto)

        self.cpu_manual = QtWidgets.QRadioButton(self.cpu_box)
        self.cpu_manual.setObjectName("cpu_manual")
        self.cpu_manual.setFont(font)
        buttons_layout.addWidget(self.cpu_manual)

        self.cpu_turbo = QtWidgets.QRadioButton(self.cpu_box)
        self.cpu_turbo.setObjectName("cpu_turbo")
        self.cpu_turbo.setFont(font)
        buttons_layout.addWidget(self.cpu_turbo)

        buttons_layout.addStretch()
        cpu_layout.addLayout(buttons_layout)

        self.cpuManualSlider = QtWidgets.QSlider(QtCore.Qt.Vertical, self.cpu_box)
        self.cpuManualSlider.setEnabled(False)
        self.cpuManualSlider.setTickInterval(1)
        self.cpuManualSlider.setTickPosition(QtWidgets.QSlider.TicksAbove)
        self.cpuManualSlider.setMaximum(10)
        self.cpuManualSlider.setProperty("value", 3)
        self.cpuManualSlider.setValue(3)
        self.cpuManualSlider.setObjectName("cpuManualSlider")
        cpu_layout.addWidget(self.cpuManualSlider)

        self.controlsLayout.addWidget(self.cpu_box, stretch=1)

    def _create_gpu_fan_group(self, parent, font, boldfont):
        """Crea el grupo de control del ventilador GPU."""
        self.gpu_box = QtWidgets.QGroupBox(self.tab)
        self.gpu_box.setFont(boldfont)
        self.gpu_box.setObjectName("gpu_box")

        gpu_layout = QtWidgets.QHBoxLayout(self.gpu_box)
        gpu_layout.setContentsMargins(12, 16, 12, 12)
        gpu_layout.setSpacing(12)

        buttons_layout = QtWidgets.QVBoxLayout()
        buttons_layout.setSpacing(6)

        self.gpu_auto = QtWidgets.QRadioButton(self.gpu_box)
        self.gpu_auto.setChecked(True)
        self.gpu_auto.setObjectName("gpu_auto")
        self.gpu_auto.setFont(font)
        buttons_layout.addWidget(self.gpu_auto)

        self.gpu_manual = QtWidgets.QRadioButton(self.gpu_box)
        self.gpu_manual.setObjectName("gpu_manual")
        self.gpu_manual.setFont(font)
        buttons_layout.addWidget(self.gpu_manual)

        self.gpu_turbo = QtWidgets.QRadioButton(self.gpu_box)
        self.gpu_turbo.setObjectName("gpu_turbo")
        self.gpu_turbo.setFont(font)
        buttons_layout.addWidget(self.gpu_turbo)

        buttons_layout.addStretch()
        gpu_layout.addLayout(buttons_layout)

        self.gpuManualSlider = QtWidgets.QSlider(QtCore.Qt.Vertical, self.gpu_box)
        self.gpuManualSlider.setEnabled(False)
        self.gpuManualSlider.setTickInterval(1)
        self.gpuManualSlider.setTickPosition(QtWidgets.QSlider.TicksAbove)
        self.gpuManualSlider.setMaximum(10)
        self.gpuManualSlider.setProperty("value", 3)
        self.gpuManualSlider.setValue(3)
        self.gpuManualSlider.setObjectName("gpuManualSlider")
        gpu_layout.addWidget(self.gpuManualSlider)

        self.controlsLayout.addWidget(self.gpu_box, stretch=1)

    def _create_buttons(self, parent, font, boldfont):
        """Crea los botones de acción."""
        buttons_layout = QtWidgets.QHBoxLayout()
        buttons_layout.setSpacing(12)

        self.reset_button = QtWidgets.QPushButton(self.tab)
        self.reset_button.setFont(font)
        self.reset_button.setObjectName("restPushButton")
        self.reset_button.setText("Reset")

        self.undervolt_button = QtWidgets.QPushButton(self.tab)
        self.undervolt_button.setFont(font)
        self.undervolt_button.setObjectName("undervoltPushButton")
        self.undervolt_button.setText("Undervolt")

        self.exit_button = QtWidgets.QPushButton(self.tab)
        self.exit_button.setFont(boldfont)
        self.exit_button.setObjectName("pushButton")
        self.exit_button.setText("Exit")

        buttons_layout.addStretch()
        buttons_layout.addWidget(self.reset_button)
        buttons_layout.addWidget(self.undervolt_button)
        buttons_layout.addWidget(self.exit_button)
        buttons_layout.addStretch()

        self.mainLayout.addLayout(buttons_layout)

    def _create_monitoring_tab(self, parent, font, boldfont):
        """Crea la pestaña de monitoreo con gráficos."""
        self.chart_box = QtWidgets.QGroupBox(self.monitoring_tab)
        self.chart_box.setGeometry(QtCore.QRect(0, 0, self.WIDTH, self.HEIGHT-30))
        self.chart_box.setObjectName("monitoring_box")

        self.vchart = QtWidgets.QVBoxLayout(self.chart_box)
        self.vchart.setSpacing(0)
        self.vchart.setContentsMargins(0, 0, 0, 0)

    def _connect_fan_signals(self):
        """Conecta las señales de sincronización de ventiladores."""
        self.global_turbo.clicked['bool'].connect(self.cpu_turbo.setChecked)
        self.global_turbo.clicked['bool'].connect(self.gpu_turbo.setChecked)
        self.global_auto.clicked['bool'].connect(self.cpu_auto.setChecked)
        self.global_auto.clicked['bool'].connect(self.gpu_auto.setChecked)

        self.cpu_manual.toggled['bool'].connect(self.cpuManualSlider.setEnabled)
        self.gpu_manual.toggled['bool'].connect(self.gpuManualSlider.setEnabled)

        # Prevenir desactivación individual en modo turbo
        self.global_turbo.toggled['bool'].connect(self.cpu_auto.setDisabled)
        self.global_turbo.toggled['bool'].connect(self.cpu_manual.setDisabled)
        self.global_turbo.toggled['bool'].connect(self.gpu_auto.setDisabled)
        self.global_turbo.toggled['bool'].connect(self.gpu_manual.setDisabled)

    def _set_initial_texts(self):
        """Establece los textos iniciales de la interfaz."""
        # Window title
        self.fan_control_tab.window().setWindowTitle("Linux PredatorSense")

        # Status values
        self.powerStatusValue.setText("0")
        self.batteryStatusValue.setText("Battery Not In Use")
        self.batteryChargeLimitValue.setText("Off")
        self.predatorModeValue.setText("Default")

        # Mode texts
        self.predMode.setTitle("Mode")
        self.quietModeCB.setText("Quiet")
        self.defaultModeCB.setText("Default")
        self.extremeModeCB.setText("Extreme")
        self.turboModeCB.setText("Turbo")

        # Fan box
        self.fan_box.setTitle("Fan RPM")

        # Temp box
        self.temp_box.setTitle("Temperatures")

        # Initial sensor values
        self.cpuFanSpeedValue.setText("5660 RPM")
        self.gpuFanSpeedValue.setText("5660 RPM")
        self.cpuTempValue.setText("100°")
        self.gpuTempValue.setText("100°")
        self.sysTempValue.setText("100°")

        # Misc box
        self.misc_box.setTitle("Misc")
        self.KBTimerCB.setText("KB Timeout")
        self.LCDOverdriveCB.setText("LCD Overdrive")
        self.usbChargingCB.setText("USB Charging")
        self.chargeLimit.setText("Charge Limit")

        # Status box
        self.status_box.setTitle("Status")

        # Undervolt box
        self.undervolt_box.setTitle("Undervolt")
        self.voltageValue.setText("0.00")
        self.voltageMinMaxValue.setText("0.00")

        # Global box
        self.global_box.setTitle("Global")
        self.global_auto.setText("Auto")
        self.global_turbo.setText("Turbo")

        # CPU box
        self.cpu_box.setTitle("CPU Fan")
        self.cpu_auto.setText("Auto")
        self.cpu_manual.setText("Manual")
        self.cpu_turbo.setText("Max speed")

        # GPU box
        self.gpu_box.setTitle("GPU Fan")
        self.gpu_auto.setText("Auto")
        self.gpu_manual.setText("Manual")
        self.gpu_turbo.setText("Max speed")

