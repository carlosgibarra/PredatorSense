# -*- coding: utf-8 -*-
"""
Controlador principal del sistema PredatorSense.
Coordina todos los subsistemas y maneja los modos Predator.
"""

import logging
from typing import Dict, Any, Optional, Callable
from PyQt5.QtCore import QObject, pyqtSignal

from core.constants import ECS, PredatorMode
from core.fan_controller import FanController
from core.power_manager import PowerManager
from core.sensor_monitor import SensorMonitor
from ecwrite import ECWrite


class PredatorController(QObject):
    """
    Controlador principal del sistema PredatorSense.
    Coordina todos los subsistemas y maneja la lógica de alto nivel.
    """
    
    # Señales Qt para notificar cambios
    predator_mode_changed = pyqtSignal(int, str)  # Emite (modo, descripción)
    system_state_changed = pyqtSignal(dict)  # Emite estado completo del sistema
    
    def __init__(self, ec_handler: ECWrite):
        """
        Inicializa el controlador principal.
        
        Args:
            ec_handler: Instancia del controlador EC
        """
        super().__init__()
        self.ec_handler = ec_handler
        
        # Subsistemas
        self.fan_controller = FanController(ec_handler)
        self.power_manager = PowerManager(ec_handler)
        self.sensor_monitor = SensorMonitor(ec_handler)
        
        # Estado actual
        self.current_mode = PredatorMode.DEFAULT
        self.kb_timeout_enabled = False
        self.lcd_overdrive_enabled = False
        self.trackpad_enabled = True
        
        # Conectar señales de subsistemas
        self._connect_subsystem_signals()
        
        # Leer estado inicial
        self._read_initial_state()
    
    def _connect_subsystem_signals(self) -> None:
        """Conecta las señales de los subsistemas."""
        # Conectar señales de ventiladores
        self.fan_controller.fan_mode_changed.connect(self._on_fan_mode_changed)
        self.fan_controller.fan_speed_changed.connect(self._on_fan_speed_changed)
        
        # Conectar señales de energía
        self.power_manager.power_status_changed.connect(self._on_power_status_changed)
        self.power_manager.battery_status_changed.connect(self._on_battery_status_changed)
        self.power_manager.charge_limit_changed.connect(self._on_charge_limit_changed)
        self.power_manager.usb_charging_changed.connect(self._on_usb_charging_changed)
        
        # Conectar señales de sensores
        self.sensor_monitor.data_updated.connect(self._on_sensor_data_updated)
        self.sensor_monitor.temperature_updated.connect(self._on_temperature_updated)
        self.sensor_monitor.fan_speed_updated.connect(self._on_fan_speed_updated)
    
    def _read_initial_state(self) -> None:
        """Lee el estado inicial del sistema desde el hardware."""
        try:
            # Leer modo Predator actual
            predator_mode = self.ec_handler.ec_read(int(ECS.PREDATORMODE.value, 0))
            self.current_mode = self._parse_predator_mode(predator_mode)
            
            # Leer configuraciones misceláneas
            kb_timeout = self.ec_handler.ec_read(int(ECS.KB_30_SEC_AUTO.value, 0))
            self.kb_timeout_enabled = kb_timeout == int(ECS.KB_30_AUTO_ON.value, 0)
            
            lcd_overdrive = self.ec_handler.ec_read(int(ECS.LCDOVERDRIVE.value, 0))
            self.lcd_overdrive_enabled = (lcd_overdrive & (1 << 3)) != 0
            
            trackpad = self.ec_handler.ec_read(int(ECS.TRACKPADSTATUS.value, 0))
            self.trackpad_enabled = trackpad == int(ECS.TRACKPADENABLED.value, 0)
            
            logging.info(f"Estado inicial - Modo: {self._get_mode_description()}, "
                        f"KB Timeout: {'Activado' if self.kb_timeout_enabled else 'Desactivado'}")
            
        except Exception as e:
            logging.error(f"Error al leer estado inicial: {e}")
    
    def _parse_predator_mode(self, mode_value: int) -> PredatorMode:
        """
        Parsea el valor del registro de modo Predator a enum.
        
        Args:
            mode_value: Valor del registro EC
            
        Returns:
            Modo Predator correspondiente
        """
        if mode_value == int(ECS.QUIETMODE.value, 0):
            return PredatorMode.QUIET
        elif mode_value == int(ECS.DEFAULTMODE.value, 0):
            return PredatorMode.DEFAULT
        elif mode_value == int(ECS.EXTREMEMODE.value, 0):
            return PredatorMode.EXTREME
        elif mode_value == int(ECS.TURBOMODE.value, 0):
            return PredatorMode.TURBO
        else:
            logging.warning(f"Modo Predator desconocido: {hex(mode_value)}")
            return PredatorMode.DEFAULT
    
    def _get_mode_description(self) -> str:
        """
        Obtiene la descripción del modo Predator actual.
        
        Returns:
            Descripción del modo
        """
        mode_descriptions = {
            PredatorMode.QUIET: "Silencioso",
            PredatorMode.DEFAULT: "Por Defecto",
            PredatorMode.EXTREME: "Extremo",
            PredatorMode.TURBO: "Turbo"
        }
        return mode_descriptions.get(self.current_mode, "Desconocido")
    
    def set_predator_mode(self, mode: PredatorMode) -> bool:
        """
        Establece el modo Predator del sistema.
        
        Args:
            mode: Modo a establecer
            
        Returns:
            True si se estableció correctamente
        """
        try:
            mode_value = int(ECS.QUIETMODE.value, 0)  # Default
            
            if mode == PredatorMode.QUIET:
                mode_value = int(ECS.QUIETMODE.value, 0)
            elif mode == PredatorMode.DEFAULT:
                mode_value = int(ECS.DEFAULTMODE.value, 0)
            elif mode == PredatorMode.EXTREME:
                mode_value = int(ECS.EXTREMEMODE.value, 0)
            elif mode == PredatorMode.TURBO:
                mode_value = int(ECS.TURBOMODE.value, 0)
            
            self.ec_handler.ec_write(int(ECS.PREDATORMODE.value, 0), mode_value)
            self.current_mode = mode
            
            # Ajustar ventiladores según el modo
            self._adjust_fans_for_mode(mode)
            
            # Actualizar LED turbo
            self._update_turbo_led()
            
            self.predator_mode_changed.emit(mode.value, self._get_mode_description())
            logging.info(f"Modo Predator cambiado a: {self._get_mode_description()}")
            
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer modo Predator: {e}")
            return False
    
    def _adjust_fans_for_mode(self, mode: PredatorMode) -> None:
        """
        Ajusta los ventiladores según el modo Predator seleccionado.
        
        Args:
            mode: Modo Predator seleccionado
        """
        if mode == PredatorMode.TURBO:
            # Modo turbo: ventiladores al máximo
            self.fan_controller.set_turbo_mode()
        else:
            # Otros modos: ventiladores automáticos
            self.fan_controller.set_auto_mode()
    
    def _update_turbo_led(self) -> None:
        """Actualiza el LED turbo según el estado actual."""
        try:
            turbo_led_enabled = self.ec_handler.ec_read(int(ECS.TURBO_LED_CONTROL.value, 0)) == int(ECS.TURBO_LED_ON.value, 0)
            should_be_enabled = self.current_mode == PredatorMode.TURBO or self.fan_controller.turbo_enabled
            
            if should_be_enabled and not turbo_led_enabled:
                self.ec_handler.ec_write(int(ECS.TURBO_LED_CONTROL.value, 0), int(ECS.TURBO_LED_ON.value, 0))
            elif not should_be_enabled and turbo_led_enabled:
                self.ec_handler.ec_write(int(ECS.TURBO_LED_CONTROL.value, 0), int(ECS.TURBO_LED_OFF.value, 0))
                
        except Exception as e:
            logging.error(f"Error al actualizar LED turbo: {e}")
    
    def set_kb_timeout(self, enabled: bool) -> bool:
        """
        Establece el timeout de teclado.
        
        Args:
            enabled: True para activar el timeout de 30 segundos
            
        Returns:
            True si se estableció correctamente
        """
        try:
            if enabled:
                self.ec_handler.ec_write(int(ECS.KB_30_SEC_AUTO.value, 0), int(ECS.KB_30_AUTO_ON.value, 0))
            else:
                self.ec_handler.ec_write(int(ECS.KB_30_SEC_AUTO.value, 0), int(ECS.KB_30_AUTO_OFF.value, 0))
            
            self.kb_timeout_enabled = enabled
            logging.debug(f"Timeout KB {'activado' if enabled else 'desactivado'}")
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer timeout KB: {e}")
            return False
    
    def set_lcd_overdrive(self, enabled: bool) -> bool:
        """
        Establece el overdrive LCD.
        
        Args:
            enabled: True para activar overdrive
            
        Returns:
            True si se estableció correctamente
        """
        try:
            current_value = self.ec_handler.ec_read(int(ECS.LCDOVERDRIVE.value, 0))
            
            if enabled:
                new_value = current_value | (1 << 3)
            else:
                new_value = current_value & ~(1 << 3)
            
            self.ec_handler.ec_write(int(ECS.LCDOVERDRIVE.value, 0), new_value)
            self.lcd_overdrive_enabled = enabled
            
            logging.debug(f"LCD Overdrive {'activado' if enabled else 'desactivado'}")
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer LCD Overdrive: {e}")
            return False
    
    def start_monitoring(self, interval_ms: int = 1000) -> None:
        """
        Inicia el monitoreo de todos los subsistemas.
        
        Args:
            interval_ms: Intervalo de actualización en milisegundos
        """
        self.sensor_monitor.start_monitoring(interval_ms)
        logging.info("Monitoreo del sistema iniciado")
    
    def stop_monitoring(self) -> None:
        """Detiene el monitoreo de todos los subsistemas."""
        self.sensor_monitor.stop_monitoring()
        logging.info("Monitoreo del sistema detenido")
    
    def refresh_all_states(self) -> Dict[str, Any]:
        """
        Refresca todos los estados del sistema.
        
        Returns:
            Diccionario con los estados actuales
        """
        try:
            # Refrescar estados de subsistemas
            power_changes = self.power_manager.refresh_all_states()
            self.fan_controller.refresh_states()
            
            # Refrescar modo Predator
            predator_mode = self.ec_handler.ec_read(int(ECS.PREDATORMODE.value, 0))
            new_mode = self._parse_predator_mode(predator_mode)
            mode_changed = new_mode != self.current_mode
            
            if mode_changed:
                self.current_mode = new_mode
            
            # Obtener estado completo
            system_state = self.get_system_state()
            
            # Notificar cambios si los hay
            if mode_changed:
                self.predator_mode_changed.emit(self.current_mode.value, self._get_mode_description())
            
            if any(power_changes.values()) or mode_changed:
                self.system_state_changed.emit(system_state)
            
            return system_state
            
        except Exception as e:
            logging.error(f"Error al refrescar estados: {e}")
            return {}
    
    def get_system_state(self) -> Dict[str, Any]:
        """
        Obtiene el estado completo del sistema.
        
        Returns:
            Diccionario con el estado completo
        """
        return {
            'predator_mode': {
                'mode': self.current_mode.value,
                'description': self._get_mode_description()
            },
            'fans': self.fan_controller.get_current_states(),
            'power': self.power_manager.get_current_states(),
            'sensors': self.sensor_monitor.get_current_data(),
            'misc': {
                'kb_timeout_enabled': self.kb_timeout_enabled,
                'lcd_overdrive_enabled': self.lcd_overdrive_enabled,
                'trackpad_enabled': self.trackpad_enabled
            }
        }
    
    def shutdown(self) -> None:
        """Cierra el sistema de forma segura."""
        try:
            self.stop_monitoring()
            self.ec_handler.shutdownEC()
            logging.info("Sistema cerrado correctamente")
        except Exception as e:
            logging.error(f"Error al cerrar el sistema: {e}")
    
    # Handlers de señales de subsistemas
    def _on_fan_mode_changed(self, fan_type: str, mode: int) -> None:
        """Maneja cambios en el modo de ventiladores."""
        logging.debug(f"Modo de ventilador {fan_type} cambiado a: {mode}")
        self._update_turbo_led()
    
    def _on_fan_speed_changed(self, fan_type: str, speed: int) -> None:
        """Maneja cambios en la velocidad de ventiladores."""
        logging.debug(f"Velocidad de ventilador {fan_type} cambiada a: {speed}")
    
    def _on_power_status_changed(self, plugged: bool) -> None:
        """Maneja cambios en el estado de energía."""
        logging.debug(f"Estado de energía: {'Conectado' if plugged else 'Desconectado'}")
    
    def _on_battery_status_changed(self, status: int, description: str) -> None:
        """Maneja cambios en el estado de batería."""
        logging.debug(f"Estado de batería: {description}")
    
    def _on_charge_limit_changed(self, enabled: bool) -> None:
        """Maneja cambios en el límite de carga."""
        logging.debug(f"Límite de carga: {'Activado' if enabled else 'Desactivado'}")
    
    def _on_usb_charging_changed(self, enabled: bool) -> None:
        """Maneja cambios en la carga USB."""
        logging.debug(f"Carga USB: {'Activada' if enabled else 'Desactivada'}")
    
    def _on_sensor_data_updated(self, data: Dict[str, Any]) -> None:
        """Maneja actualizaciones de datos de sensores."""
        # Los datos se procesan automáticamente por el sensor monitor
        pass
    
    def _on_temperature_updated(self, sensor_type: str, value: int) -> None:
        """Maneja actualizaciones de temperatura."""
        logging.debug(f"Temperatura {sensor_type}: {value}°C")
    
    def _on_fan_speed_updated(self, fan_type: str, value: int) -> None:
        """Maneja actualizaciones de velocidad de ventilador."""
        logging.debug(f"Velocidad {fan_type}: {value} RPM")

