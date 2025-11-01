# -*- coding: utf-8 -*-
"""
Ventana principal de PredatorSense.
Integra la interfaz de usuario con la lógica de negocio del core.
"""

import logging
import os
import sys
from typing import Dict, Any, Optional, List, Tuple
from PyQt5 import QtWidgets, QtGui
from PyQt5.QtCore import Qt, QTimer, QProcess, pyqtSlot
from PyQt5.QtGui import QPalette, QColor

from core import PredatorController
from ecwrite import ECWrite
from i18n import get_i18n, _
from core.constants import (
    CHART_CONFIG,
    PFS,
    PredatorMode,
    COREOFFSET,
    CACHEOFFSET,
    UNDERVOLT_PATH,
)
from utils import (
    setup_logging,
    parse_msr_voltage_output,
    get_resource_path,
    parse_undervolt_output,
)
from .widgets import CustomChart
from .predator_ui import Ui_PredatorSense


class MainWindow(QtWidgets.QDialog, Ui_PredatorSense):
    """
    Ventana principal de PredatorSense.
    Maneja la interfaz de usuario y la comunicación con el controlador principal.
    """

    WIDTH = 480
    HEIGHT = 680

    def __init__(self):
        """Inicializa la ventana principal."""
        super().__init__()
        
        # Configurar logging
        setup_logging()
        
        # Inicializar internacionalización
        self.i18n = get_i18n()
        
        # Inicializar controlador principal
        self.ec_handler = ECWrite()
        self.ec_handler.ec_refresh()
        self.controller = PredatorController(self.ec_handler)
        
        # Configurar UI
        self.setupUI(self)
        
        # Variables de estado
        self.voltage = 0.5
        self.min_voltage = 2.0
        self.max_voltage = 0.0
        self.undervolt_status = ""
        self.undervolt_metrics: List[Tuple[str, str]] = []
        self.undervolt_empty_message = ""
        
        # Proceso global para lectura de voltaje
        self.voltage_process = QProcess()

        # Determinar soporte de undervolt
        self.undervolt_supported = self.is_undervolt_supported()
        
        # Configurar interfaz
        self.setup_gui()
        
        # Obtener estado inicial de undervolt si está soportado
        if self.undervolt_supported:
            self.fetch_undervolt_status()
        else:
            self.handle_undervolt_error(_("undervolt.unsupported"), disable=False)
        
        # Conectar señales
        self.connect_signals()
        
        # Iniciar monitoreo
        self.controller.start_monitoring()
        
        # Configurar timer para actualización de voltaje
        self.setup_voltage_timer()
        
        logging.info("Ventana principal inicializada correctamente")

    def setup_gui(self) -> None:
        """Configura la interfaz gráfica inicial."""
        self.setup_undervolt_table()

        # Aplicar traducciones
        self.translate_ui()

        # Configurar controles según soporte
        self.setup_undervolt_controls()
        
        # Configurar gráficos
        self.setup_charts()
        
        # Configurar estado inicial de widgets
        self.setup_initial_state()

    def translate_ui(self) -> None:
        """Aplica las traducciones a la interfaz de usuario."""
        # Títulos de ventana
        self.setWindowTitle(_("app.window_title"))
        
        # Textos de pestañas
        self.fan_control_tab.setTabText(0, _("tabs.home"))
        self.fan_control_tab.setTabText(1, _("tabs.monitoring"))
        
        # Títulos de grupos
        self.status_box.setTitle(_("status.title"))
        self.temp_box.setTitle(_("temperatures.title"))
        self.fan_box.setTitle(_("fans.title"))
        self.misc_box.setTitle(_("misc.title"))
        self.undervolt_box.setTitle(_("undervolt.title"))
        self.global_box.setTitle(_("global.title"))
        self.cpu_box.setTitle(_("cpu_fan.title"))
        self.gpu_box.setTitle(_("gpu_fan.title"))
        self.predMode.setTitle(_("modes.title"))
        
        # Etiquetas de estado
        self.powerStatusLabel.setText(_("status.power_status"))
        self.batteryStatusLabel.setText(_("status.battery_status"))
        self.batteryChargeLimitLabel.setText(_("status.charge_limit"))
        self.predatorModeLabel.setText(_("status.predator_mode"))
        
        # Etiquetas de temperatura
        self.cpuTempLabel.setText(_("temperatures.cpu"))
        self.gpuTempLabel.setText(_("temperatures.gpu"))
        self.sysTempLabel.setText(_("temperatures.sys"))
        
        # Etiquetas de ventiladores
        self.cpuFanSpeedLabel.setText(_("fans.cpu"))
        self.gpuFanSpeedLabel.setText(_("fans.gpu"))
        
        # Etiquetas de undervolt
        self.voltageLabel.setText(_("undervolt.voltage"))
        self.voltageMinMaxLabel.setText(_("undervolt.min_max"))
        self.undervoltDetailsLabel.setText(_("undervolt.details"))
        self.undervolt_empty_message = _("undervolt.no_data")
        self.update_undervolt_table_translations()
        
        # Botones
        self.global_auto.setText(_("global.auto"))
        self.global_turbo.setText(_("global.turbo"))
        self.cpu_auto.setText(_("cpu_fan.auto"))
        self.cpu_manual.setText(_("cpu_fan.manual"))
        self.cpu_turbo.setText(_("cpu_fan.max_speed"))
        self.gpu_auto.setText(_("gpu_fan.auto"))
        self.gpu_manual.setText(_("gpu_fan.manual"))
        self.gpu_turbo.setText(_("gpu_fan.max_speed"))
        self.exit_button.setText(_("buttons.exit"))
        self.reset_button.setText(_("buttons.reset"))
        self.undervolt_button.setText(_("buttons.undervolt"))
        
        # Modos Predator
        self.quietModeCB.setText(_("modes.quiet"))
        self.defaultModeCB.setText(_("modes.default"))
        self.extremeModeCB.setText(_("modes.extreme"))
        self.turboModeCB.setText(_("modes.turbo"))
        
        # Misceláneo
        self.KBTimerCB.setText(_("misc.kb_timeout"))
        self.LCDOverdriveCB.setText(_("misc.lcd_overdrive"))
        self.usbChargingCB.setText(_("misc.usb_charging"))
        self.chargeLimit.setText(_("misc.charge_limit"))

    def setup_charts(self) -> None:
        """Configura los gráficos de monitoreo."""
        # Crear gráficos
        self.voltageChart = CustomChart(
            _("charts.voltage"), "voltage_box", **CHART_CONFIG['voltage']
        )
        self.cpuChart = CustomChart(
            _("charts.cpu_temp"), "cpuchart_box", **CHART_CONFIG['cpu_temp']
        )
        self.gpuChart = CustomChart(
            _("charts.gpu_temp"), "gpuchart_box", **CHART_CONFIG['gpu_temp']
        )
        self.sysChart = CustomChart(
            _("charts.sys_temp"), "syschart_box", **CHART_CONFIG['sys_temp']
        )
        self.cpuFanChart = CustomChart(
            _("charts.cpu_fan"), "cpufanchart_box", **CHART_CONFIG['cpu_fan']
        )
        self.gpuFanChart = CustomChart(
            _("charts.gpu_fan"), "gpufanchart_box", **CHART_CONFIG['gpu_fan']
        )
        
        # Configurar layout de gráficos
        self.vchart.addWidget(self.voltageChart.chartView)
        self.vchart.addWidget(self.cpuChart.chartView)
        self.vchart.addWidget(self.gpuChart.chartView)
        self.vchart.addWidget(self.sysChart.chartView)
        self.vchart.addWidget(self.cpuFanChart.chartView)
        self.vchart.addWidget(self.gpuFanChart.chartView)

    def setup_initial_state(self) -> None:
        """Configura el estado inicial de los widgets."""
        # Obtener estado del sistema
        system_state = self.controller.get_system_state()
        
        # Configurar modos de ventiladores
        self.update_fan_modes(system_state['fans'])
        
        # Configurar estado de energía
        self.update_power_status(system_state['power'])
        
        # Configurar modo Predator
        self.update_predator_mode(system_state['predator_mode'])
        
        # Configurar misceláneo
        self.update_misc_settings(system_state['misc'])

    def is_undervolt_supported(self) -> bool:
        """Determina si el entorno soporta comandos de undervolt."""
        if not UNDERVOLT_PATH:
            return False
        if '<' in UNDERVOLT_PATH:
            # Camino placeholder sin configurar
            return False
        if not os.path.exists(UNDERVOLT_PATH):
            logging.info("Undervolt no soportado: no existe %s", UNDERVOLT_PATH)
            return False
        return True

    def setup_undervolt_controls(self) -> None:
        """Oculta o muestra controles relacionados al undervolt según soporte."""
        self.undervolt_button.setVisible(self.undervolt_supported)
        self.reset_button.setVisible(self.undervolt_supported)
        if not self.undervolt_supported:
            self.undervolt_empty_message = _("undervolt.unsupported")
            self.populate_undervolt_table()

    def handle_undervolt_error(self, message: str, disable: bool = False) -> None:
        """Muestra un mensaje de error y, opcionalmente, deshabilita el soporte."""
        self.undervolt_status = message
        self.undervoltStatus.clear()
        self.undervolt_metrics = []
        self.undervolt_empty_message = message
        self.populate_undervolt_table()
        if disable and self.undervolt_supported:
            self.undervolt_supported = False
            self.setup_undervolt_controls()

    def setup_undervolt_table(self) -> None:
        """Configura la tabla que muestra los detalles de undervolt."""
        header = self.undervoltTable.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)

        self.undervoltTable.setAlternatingRowColors(True)
        self.undervoltTable.setWordWrap(True)
        self.undervoltTable.setShowGrid(False)

        self.populate_undervolt_table()

    def update_undervolt_table_translations(self) -> None:
        """Actualiza los textos traducibles relacionados al bloque de undervolt."""
        headers = [_("undervolt.metric"), _("undervolt.value")]
        self.undervoltTable.setHorizontalHeaderLabels(headers)
        self.populate_undervolt_table()

    def populate_undervolt_table(self) -> None:
        """Rellena la tabla con las métricas de undervolt actuales."""
        self.undervoltTable.setRowCount(0)

        if not self.undervolt_metrics:
            message = self.undervolt_empty_message or _("undervolt.no_data")
            self.undervoltDetailsLabel.setText(message)
            self.undervoltDetailsLabel.setVisible(True)
            self.undervoltTable.setVisible(False)
            return

        self.undervoltDetailsLabel.setText(_("undervolt.details"))
        self.undervoltDetailsLabel.setVisible(True)
        self.undervoltTable.setVisible(True)

        for row, (metric, value) in enumerate(self.undervolt_metrics):
            self.undervoltTable.insertRow(row)

            metric_item = QtWidgets.QTableWidgetItem(metric)
            metric_item.setFlags(Qt.ItemIsEnabled)

            value_item = QtWidgets.QTableWidgetItem(value)
            value_item.setFlags(Qt.ItemIsEnabled)

            self.undervoltTable.setItem(row, 0, metric_item)
            self.undervoltTable.setItem(row, 1, value_item)

    def fetch_undervolt_status(self) -> None:
        """Lee el estado actual de undervolt desde el script externo."""
        if not self.undervolt_supported:
            return

        try:
            process = QProcess()
            process.start('sudo', ['python', UNDERVOLT_PATH, '-r'])
            if not process.waitForFinished(10000):
                process.kill()
                logging.error("Tiempo de espera excedido al leer estado de undervolt")
                self.handle_undervolt_error(_("undervolt.timeout"))
                return

            exit_code = process.exitCode()
            stdout = bytes(process.readAllStandardOutput()).decode('utf-8', errors='ignore')
            stderr = bytes(process.readAllStandardError()).decode('utf-8', errors='ignore')
            process.close()

            if exit_code != 0:
                logging.error("Error al obtener estado de undervolt: %s", stderr or stdout)
                self.handle_undervolt_error(_("undervolt.error"), disable=True)
                return

            self.update_undervolt_display(stdout)
        except Exception as e:
            logging.error("Excepción al obtener estado de undervolt: %s", e)
            self.handle_undervolt_error(_("undervolt.error"), disable=True)

    def update_undervolt_display(self, data: str) -> None:
        """Actualiza los widgets asociados al bloque de undervolt."""
        self.undervolt_status = data or ""
        self.undervoltStatus.setText(self.undervolt_status)

        if self.undervolt_status.strip():
            self.undervolt_empty_message = _("undervolt.no_data")
            self.undervolt_metrics = parse_undervolt_output(self.undervolt_status)
        else:
            self.undervolt_metrics = []
        self.populate_undervolt_table()

    def connect_signals(self) -> None:
        """Conecta las señales de la interfaz con los métodos correspondientes."""
        # Botones globales
        self.global_auto.clicked.connect(self.set_global_auto)
        self.global_turbo.clicked.connect(self.set_global_turbo)
        
        # Botones de ventiladores CPU
        self.cpu_auto.clicked.connect(self.set_cpu_auto)
        self.cpu_manual.clicked.connect(self.set_cpu_manual)
        self.cpu_turbo.clicked.connect(self.set_cpu_turbo)
        self.cpuManualSlider.valueChanged.connect(self.cpu_manual_speed_changed)
        
        # Botones de ventiladores GPU
        self.gpu_auto.clicked.connect(self.set_gpu_auto)
        self.gpu_manual.clicked.connect(self.set_gpu_manual)
        self.gpu_turbo.clicked.connect(self.set_gpu_turbo)
        self.gpuManualSlider.valueChanged.connect(self.gpu_manual_speed_changed)
        
        # Modos Predator
        self.quietModeCB.clicked.connect(self.set_quiet_mode)
        self.defaultModeCB.clicked.connect(self.set_default_mode)
        self.extremeModeCB.clicked.connect(self.set_extreme_mode)
        self.turboModeCB.clicked.connect(self.set_turbo_mode)
        
        # Misceláneo
        self.KBTimerCB.clicked.connect(self.toggle_kb_timeout)
        self.LCDOverdriveCB.clicked.connect(self.toggle_lcd_overdrive)
        self.usbChargingCB.clicked.connect(self.toggle_usb_charging)
        self.chargeLimit.clicked.connect(self.toggle_charge_limit)
        
        # Botones de acción
        self.exit_button.clicked.connect(self.shutdown)
        self.reset_button.clicked.connect(self.reset_undervolt)
        self.undervolt_button.clicked.connect(self.apply_undervolt)
        
        # Conectar señales del controlador
        self.controller.predator_mode_changed.connect(self.on_predator_mode_changed)
        self.controller.system_state_changed.connect(self.on_system_state_changed)
        self.controller.sensor_monitor.data_updated.connect(self.on_sensor_data_updated)

    def setup_voltage_timer(self) -> None:
        """Configura el timer para la lectura de voltaje."""
        self.voltage_timer = QTimer()
        self.voltage_timer.timeout.connect(self.update_voltage)
        self.voltage_timer.start(1000)  # Actualizar cada segundo

    def update_voltage(self) -> None:
        """Actualiza la lectura de voltaje."""
        try:
            self.voltage_process.start('sudo rdmsr 0x198 -a -u --bitfield 47:32')
            self.voltage_process.waitForFinished()
            voltage_raw = self.voltage_process.readAll()

            if voltage_raw:
                try:
                    raw_str = voltage_raw.data().decode('utf-8', errors='ignore')
                except Exception:
                    raw_str = ''

                voltage_value = parse_msr_voltage_output(raw_str)
                if voltage_value is not None:
                    self.voltage = voltage_value
                    
                    # Actualizar min/max
                    if self.voltage < self.min_voltage:
                        self.min_voltage = self.voltage
                    if self.voltage > self.max_voltage:
                        self.max_voltage = self.voltage

                    # Actualizar UI
                    self.voltageValue.setText(f"{self.voltage:.2f}")
                    self.voltageMinMaxValue.setText(f"{self.min_voltage:.2f} / {self.max_voltage:.2f}")
                    
                    # Actualizar gráfico
                    self.voltageChart.update_data(self.voltage)

        except Exception as e:
            logging.error(f"Error al actualizar voltaje: {e}")

    # Métodos de control de ventiladores
    def set_global_auto(self) -> None:
        """Establece modo automático global."""
        success = self.controller.fan_controller.set_auto_mode()
        if success:
            self.global_auto.setChecked(True)
            self.cpu_auto.setChecked(True)
            self.gpu_auto.setChecked(True)

    def set_global_turbo(self) -> None:
        """Establece modo turbo global."""
        success = self.controller.fan_controller.set_turbo_mode()
        if success:
            self.global_turbo.setChecked(True)
            self.cpu_turbo.setChecked(True)
            self.gpu_turbo.setChecked(True)

    def set_cpu_auto(self) -> None:
        """Establece modo automático para ventilador CPU."""
        success = self.controller.fan_controller.set_cpu_mode(PFS.Auto)
        if success:
            self.cpu_auto.setChecked(True)

    def set_cpu_manual(self) -> None:
        """Establece modo manual para ventilador CPU."""
        success = self.controller.fan_controller.set_cpu_mode(PFS.Manual)
        if success:
            self.cpu_manual.setChecked(True)
            self.cpuManualSlider.setEnabled(True)

    def set_cpu_turbo(self) -> None:
        """Establece modo turbo para ventilador CPU."""
        success = self.controller.fan_controller.set_cpu_mode(PFS.Turbo)
        if success:
            self.cpu_turbo.setChecked(True)

    def set_gpu_auto(self) -> None:
        """Establece modo automático para ventilador GPU."""
        success = self.controller.fan_controller.set_gpu_mode(PFS.Auto)
        if success:
            self.gpu_auto.setChecked(True)

    def set_gpu_manual(self) -> None:
        """Establece modo manual para ventilador GPU."""
        success = self.controller.fan_controller.set_gpu_mode(PFS.Manual)
        if success:
            self.gpu_manual.setChecked(True)
            self.gpuManualSlider.setEnabled(True)

    def set_gpu_turbo(self) -> None:
        """Establece modo turbo para ventilador GPU."""
        success = self.controller.fan_controller.set_gpu_mode(PFS.Turbo)
        if success:
            self.gpu_turbo.setChecked(True)

    def cpu_manual_speed_changed(self, value: int) -> None:
        """Maneja cambios en la velocidad manual del CPU."""
        success = self.controller.fan_controller.set_cpu_manual_speed(value)
        if success:
            logging.debug(f"Velocidad CPU manual cambiada a: {value}%")

    def gpu_manual_speed_changed(self, value: int) -> None:
        """Maneja cambios en la velocidad manual del GPU."""
        success = self.controller.fan_controller.set_gpu_manual_speed(value)
        if success:
            logging.debug(f"Velocidad GPU manual cambiada a: {value}%")

    # Métodos de control de modos Predator
    def set_quiet_mode(self) -> None:
        """Establece modo silencioso."""
        success = self.controller.set_predator_mode(PredatorMode.QUIET)
        if success:
            self.quietModeCB.setChecked(True)

    def set_default_mode(self) -> None:
        """Establece modo por defecto."""
        success = self.controller.set_predator_mode(PredatorMode.DEFAULT)
        if success:
            self.defaultModeCB.setChecked(True)

    def set_extreme_mode(self) -> None:
        """Establece modo extremo."""
        success = self.controller.set_predator_mode(PredatorMode.EXTREME)
        if success:
            self.extremeModeCB.setChecked(True)

    def set_turbo_mode(self) -> None:
        """Establece modo turbo."""
        success = self.controller.set_predator_mode(PredatorMode.TURBO)
        if success:
            self.turboModeCB.setChecked(True)

    # Métodos de control misceláneo
    def toggle_kb_timeout(self, enabled: bool) -> None:
        """Activa/desactiva el timeout de teclado."""
        success = self.controller.set_kb_timeout(enabled)
        if not success:
            self.KBTimerCB.setChecked(not enabled)

    def toggle_lcd_overdrive(self, enabled: bool) -> None:
        """Activa/desactiva el overdrive LCD."""
        success = self.controller.set_lcd_overdrive(enabled)
        if not success:
            self.LCDOverdriveCB.setChecked(not enabled)

    def toggle_usb_charging(self, enabled: bool) -> None:
        """Activa/desactiva la carga USB."""
        success = self.controller.power_manager.set_usb_charging(enabled)
        if not success:
            self.usbChargingCB.setChecked(not enabled)

    def toggle_charge_limit(self, enabled: bool) -> None:
        """Activa/desactiva el límite de carga."""
        success = self.controller.power_manager.set_charge_limit(enabled)
        if not success:
            self.chargeLimit.setChecked(not enabled)

    # Métodos de undervolting
    def apply_undervolt(self) -> None:
        """Aplica undervolting con valores por defecto."""
        self._apply_undervolt(COREOFFSET, CACHEOFFSET)

    def reset_undervolt(self) -> None:
        """Resetea el undervolting."""
        self._apply_undervolt(0, 0)

    def _apply_undervolt(self, core: int, cache: int) -> None:
        """Aplica undervolting con valores específicos."""
        try:
            if not self.undervolt_supported:
                logging.info("Undervolt no soportado; se ignora la acción.")
                return

            args = ['python', UNDERVOLT_PATH]
            if core == 0 and cache == 0:
                args.append('-r')
            else:
                args.extend(['--core', f'-{core}', '--cache', f'-{cache}'])

            process = QProcess()
            process.start('sudo', args)
            if not process.waitForFinished(10000):
                process.kill()
                logging.error("Tiempo de espera excedido al aplicar undervolt")
                self.handle_undervolt_error(_("undervolt.timeout"))
                return

            exit_code = process.exitCode()
            stdout = bytes(process.readAllStandardOutput()).decode('utf-8', errors='ignore')
            stderr = bytes(process.readAllStandardError()).decode('utf-8', errors='ignore')
            process.close()

            if exit_code != 0:
                message = stderr or stdout or _("undervolt.error")
                logging.error("Error al aplicar undervolt: %s", message)
                self.handle_undervolt_error(message, disable=True)
                return

            if stdout.strip():
                self.undervoltStatus.setText(stdout.strip())

            logging.info("Undervolting aplicado - Core: %s, Cache: %s", core, cache)
            self.fetch_undervolt_status()
            
        except Exception as e:
            logging.error(f"Error al aplicar undervolting: {e}")

    # Métodos de actualización de UI
    def update_fan_modes(self, fan_state: Dict[str, Any]) -> None:
        """Actualiza la UI con el estado de los ventiladores."""
        # Actualizar CPU
        cpu_mode = fan_state['cpu_mode']
        if cpu_mode == 'Auto':
            self.cpu_auto.setChecked(True)
        elif cpu_mode == 'Manual':
            self.cpu_manual.setChecked(True)
        elif cpu_mode == 'Turbo':
            self.cpu_turbo.setChecked(True)
        
        # Actualizar GPU
        gpu_mode = fan_state['gpu_mode']
        if gpu_mode == 'Auto':
            self.gpu_auto.setChecked(True)
        elif gpu_mode == 'Manual':
            self.gpu_manual.setChecked(True)
        elif gpu_mode == 'Turbo':
            self.gpu_turbo.setChecked(True)
        
        # Actualizar velocidades manuales
        self.cpuManualSlider.setValue(fan_state['cpu_manual_speed'])
        self.gpuManualSlider.setValue(fan_state['gpu_manual_speed'])
        
        # Habilitar/deshabilitar sliders
        self.cpuManualSlider.setEnabled(cpu_mode == 'Manual')
        self.gpuManualSlider.setEnabled(gpu_mode == 'Manual')

    def update_power_status(self, power_state: Dict[str, Any]) -> None:
        """Actualiza la UI con el estado de energía."""
        self.powerStatusValue.setText(_("power.plugged") if power_state['power_plugged'] else _("power.unplugged"))
        self.batteryStatusValue.setText(power_state['battery_description'])
        self.batteryChargeLimitValue.setText(_("power.on") if power_state['charge_limit_enabled'] else _("power.off"))

    def update_predator_mode(self, mode_state: Dict[str, Any]) -> None:
        """Actualiza la UI con el modo Predator actual."""
        mode = mode_state['mode']
        if mode == 0:  # Quiet
            self.quietModeCB.setChecked(True)
        elif mode == 1:  # Default
            self.defaultModeCB.setChecked(True)
        elif mode == 4:  # Extreme
            self.extremeModeCB.setChecked(True)
        elif mode == 5:  # Turbo
            self.turboModeCB.setChecked(True)
        
        self.predatorModeValue.setText(mode_state['description'])

    def update_misc_settings(self, misc_state: Dict[str, Any]) -> None:
        """Actualiza la UI con configuraciones misceláneas."""
        self.KBTimerCB.setChecked(misc_state['kb_timeout_enabled'])
        self.LCDOverdriveCB.setChecked(misc_state['lcd_overdrive_enabled'])
        self.usbChargingCB.setChecked(misc_state.get('usb_charging_enabled', True))
        self.chargeLimit.setChecked(misc_state.get('charge_limit_enabled', False))

    # Slots para señales del controlador
    @pyqtSlot(int, str)
    def on_predator_mode_changed(self, mode: int, description: str) -> None:
        """Maneja cambios en el modo Predator."""
        self.predatorModeValue.setText(description)
        
        # Actualizar checkboxes
        for cb in [self.quietModeCB, self.defaultModeCB, self.extremeModeCB, self.turboModeCB]:
            cb.setChecked(False)
        
        if mode == 0:
            self.quietModeCB.setChecked(True)
        elif mode == 1:
            self.defaultModeCB.setChecked(True)
        elif mode == 4:
            self.extremeModeCB.setChecked(True)
        elif mode == 5:
            self.turboModeCB.setChecked(True)

    @pyqtSlot(dict)
    def on_system_state_changed(self, state: Dict[str, Any]) -> None:
        """Maneja cambios en el estado del sistema."""
        self.update_power_status(state['power'])
        self.update_fan_modes(state['fans'])
        self.update_predator_mode(state['predator_mode'])
        self.update_misc_settings(state['misc'])

    @pyqtSlot(dict)
    def on_sensor_data_updated(self, data: Dict[str, Any]) -> None:
        """Maneja actualizaciones de datos de sensores."""
        # Actualizar temperaturas
        self.cpuTempValue.setText(f"{data['cpu_temp']}{_('charts.temp_unit')}")
        self.gpuTempValue.setText(f"{data['gpu_temp']}{_('charts.temp_unit')}")
        self.sysTempValue.setText(f"{data['sys_temp']}{_('charts.temp_unit')}")
        
        # Actualizar velocidades de ventiladores
        self.cpuFanSpeedValue.setText(f"{data['cpu_fan_speed']} {_('charts.rpm_unit')}")
        self.gpuFanSpeedValue.setText(f"{data['gpu_fan_speed']} {_('charts.rpm_unit')}")
        
        # Actualizar gráficos
        self.cpuChart.update_data(data['cpu_temp'])
        self.gpuChart.update_data(data['gpu_temp'])
        self.sysChart.update_data(data['sys_temp'])
        self.cpuFanChart.update_data(data['cpu_fan_speed'])
        self.gpuFanChart.update_data(data['gpu_fan_speed'])

    def shutdown(self) -> None:
        """Cierra la aplicación de forma segura."""
        try:
            self.controller.shutdown()
            self.voltage_process.close()
            self.voltage_timer.stop()
            logging.info("Aplicación cerrada correctamente")
            exit(0)
        except Exception as e:
            logging.error(f"Error al cerrar la aplicación: {e}")
            exit(1)

