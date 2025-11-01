# -*- coding: utf-8 -*-
"""
Monitor de sensores del sistema PredatorSense.
Maneja la lectura de temperaturas, voltajes y velocidades de ventiladores.
"""

import logging
import threading
import time
from typing import Dict, Any, Optional, Callable
from PyQt5.QtCore import QObject, pyqtSignal, QTimer

from core.constants import ECS, CHART_CONFIG
from ecwrite import ECWrite
from utils import parse_msr_voltage_output


class SensorData:
    """Clase para almacenar datos de sensores."""
    
    def __init__(self):
        self.cpu_temp = 0
        self.gpu_temp = 0
        self.sys_temp = 0
        self.cpu_fan_speed = 0
        self.gpu_fan_speed = 0
        self.voltage = 0.5
        self.min_voltage = 2.0
        self.max_voltage = 0.0
        self.timestamp = time.time()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte los datos a diccionario."""
        return {
            'cpu_temp': self.cpu_temp,
            'gpu_temp': self.gpu_temp,
            'sys_temp': self.sys_temp,
            'cpu_fan_speed': self.cpu_fan_speed,
            'gpu_fan_speed': self.gpu_fan_speed,
            'voltage': self.voltage,
            'min_voltage': self.min_voltage,
            'max_voltage': self.max_voltage,
            'timestamp': self.timestamp
        }
    
    def update_voltage_range(self, voltage: float) -> None:
        """Actualiza los valores mínimo y máximo de voltaje."""
        if voltage < self.min_voltage:
            self.min_voltage = voltage
        if voltage > self.max_voltage:
            self.max_voltage = voltage


class SensorMonitor(QObject):
    """
    Monitor de sensores del sistema.
    Proporciona lecturas periódicas de sensores y notificaciones de cambios.
    """
    
    # Señales Qt para notificar cambios
    data_updated = pyqtSignal(dict)  # Emite datos actualizados
    voltage_updated = pyqtSignal(float)  # Emite nuevo voltaje
    temperature_updated = pyqtSignal(str, int)  # Emite (tipo, valor)
    fan_speed_updated = pyqtSignal(str, int)  # Emite (tipo, valor)
    
    def __init__(self, ec_handler: ECWrite):
        """
        Inicializa el monitor de sensores.
        
        Args:
            ec_handler: Instancia del controlador EC
        """
        super().__init__()
        self.ec_handler = ec_handler
        self.sensor_data = SensorData()
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_sensors)
        self.is_monitoring = False
        
        # Callbacks personalizados
        self._callbacks: Dict[str, list] = {
            'data_updated': [],
            'voltage_updated': [],
            'temperature_updated': [],
            'fan_speed_updated': []
        }
    
    def start_monitoring(self, interval_ms: int = 1000) -> None:
        """
        Inicia el monitoreo de sensores.
        
        Args:
            interval_ms: Intervalo de actualización en milisegundos
        """
        if not self.is_monitoring:
            self.timer.start(interval_ms)
            self.is_monitoring = True
            logging.info(f"Monitoreo de sensores iniciado con intervalo de {interval_ms}ms")
    
    def stop_monitoring(self) -> None:
        """Detiene el monitoreo de sensores."""
        if self.is_monitoring:
            self.timer.stop()
            self.is_monitoring = False
            logging.info("Monitoreo de sensores detenido")
    
    def _update_sensors(self) -> None:
        """Actualiza las lecturas de todos los sensores."""
        try:
            # Refrescar registros EC antes de leer
            self.ec_handler.ec_refresh()
            
            # Leer temperaturas
            self._read_temperatures()
            
            # Leer velocidades de ventiladores
            self._read_fan_speeds()
            
            # Leer voltaje
            self._read_voltage()
            
            # Actualizar timestamp
            self.sensor_data.timestamp = time.time()
            
            # Emitir señales
            self.data_updated.emit(self.sensor_data.to_dict())
            
            # Ejecutar callbacks
            for callback in self._callbacks['data_updated']:
                try:
                    callback(self.sensor_data)
                except Exception as e:
                    logging.warning(f"Error en callback de datos: {e}")
                    
        except Exception as e:
            logging.error(f"Error al actualizar sensores: {e}")
    
    def _read_temperatures(self) -> None:
        """Lee las temperaturas del sistema."""
        try:
            cpu_temp = self.ec_handler.ec_read(int(ECS.CPUTEMP.value, 0))
            gpu_temp = self.ec_handler.ec_read(int(ECS.GPUTEMP.value, 0))
            sys_temp = self.ec_handler.ec_read(int(ECS.SYSTEMP.value, 0))
            
            if cpu_temp != self.sensor_data.cpu_temp:
                self.sensor_data.cpu_temp = cpu_temp
                self.temperature_updated.emit('cpu', cpu_temp)
            
            if gpu_temp != self.sensor_data.gpu_temp:
                self.sensor_data.gpu_temp = gpu_temp
                self.temperature_updated.emit('gpu', gpu_temp)
            
            if sys_temp != self.sensor_data.sys_temp:
                self.sensor_data.sys_temp = sys_temp
                self.temperature_updated.emit('sys', sys_temp)
                
        except Exception as e:
            logging.warning(f"Error al leer temperaturas: {e}")
    
    def _read_fan_speeds(self) -> None:
        """Lee las velocidades de los ventiladores."""
        try:
            # CPU Fan
            cpu_high = self.ec_handler.ec_read(int(ECS.CPUFANSPEEDHIGHBITS.value, 0))
            cpu_low = self.ec_handler.ec_read(int(ECS.CPUFANSPEEDLOWBITS.value, 0))
            cpu_speed = (cpu_high << 8) | cpu_low
            
            # GPU Fan
            gpu_high = self.ec_handler.ec_read(int(ECS.GPUFANSPEEDHIGHBITS.value, 0))
            gpu_low = self.ec_handler.ec_read(int(ECS.GPUFANSPEEDLOWBITS.value, 0))
            gpu_speed = (gpu_high << 8) | gpu_low
            
            if cpu_speed != self.sensor_data.cpu_fan_speed:
                self.sensor_data.cpu_fan_speed = cpu_speed
                self.fan_speed_updated.emit('cpu', cpu_speed)
            
            if gpu_speed != self.sensor_data.gpu_fan_speed:
                self.sensor_data.gpu_fan_speed = gpu_speed
                self.fan_speed_updated.emit('gpu', gpu_speed)
                
        except Exception as e:
            logging.warning(f"Error al leer velocidades de ventiladores: {e}")
    
    def _read_voltage(self) -> None:
        """Lee el voltaje actual del sistema."""
        # Esta función mantendría la lógica de lectura de voltaje
        # Por ahora, se mantiene como placeholder
        pass
    
    def get_current_data(self) -> Dict[str, Any]:
        """
        Obtiene los datos actuales de los sensores.
        
        Returns:
            Diccionario con los datos actuales
        """
        return self.sensor_data.to_dict()
    
    def add_callback(self, event_type: str, callback: Callable) -> None:
        """
        Añade un callback para un tipo de evento específico.
        
        Args:
            event_type: Tipo de evento ('data_updated', 'voltage_updated', etc.)
            callback: Función a llamar cuando ocurra el evento
        """
        if event_type in self._callbacks:
            self._callbacks[event_type].append(callback)
        else:
            logging.warning(f"Tipo de evento desconocido: {event_type}")
    
    def remove_callback(self, event_type: str, callback: Callable) -> None:
        """
        Remueve un callback específico.
        
        Args:
            event_type: Tipo de evento
            callback: Función a remover
        """
        if event_type in self._callbacks:
            try:
                self._callbacks[event_type].remove(callback)
            except ValueError:
                pass  # Callback no estaba en la lista

