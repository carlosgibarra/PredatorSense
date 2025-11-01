# -*- coding: utf-8 -*-
"""
Controlador de ventiladores del sistema PredatorSense.
Maneja el control de velocidades y modos de ventiladores CPU y GPU.
"""

import logging
from typing import Dict, Any, Optional
from PyQt5.QtCore import QObject, pyqtSignal

from core.constants import ECS, PFS
from ecwrite import ECWrite


class FanController(QObject):
    """
    Controlador de ventiladores del sistema.
    Maneja el control de ventiladores CPU y GPU con diferentes modos.
    """
    
    # Señales Qt para notificar cambios
    fan_mode_changed = pyqtSignal(str, int)  # Emite (tipo_fan, modo)
    fan_speed_changed = pyqtSignal(str, int)  # Emite (tipo_fan, velocidad)
    
    def __init__(self, ec_handler: ECWrite):
        """
        Inicializa el controlador de ventiladores.
        
        Args:
            ec_handler: Instancia del controlador EC
        """
        super().__init__()
        self.ec_handler = ec_handler
        
        # Estados actuales
        self.cpu_mode = ECS.CPU_AUTO_MODE.value
        self.gpu_mode = ECS.GPU_AUTO_MODE.value
        self.cpu_fan_mode = PFS.Auto
        self.gpu_fan_mode = PFS.Auto
        self.turbo_enabled = False
        
        # Velocidades manuales
        self.cpu_manual_speed = 30  # Porcentaje (0-100)
        self.gpu_manual_speed = 30
        
        # Leer estados iniciales
        self._read_initial_states()
    
    def _read_initial_states(self) -> None:
        """Lee los estados iniciales de los ventiladores desde el EC."""
        try:
            self.cpu_mode = self.ec_handler.ec_read(int(ECS.CPU_FAN_MODE_CONTROL.value, 0))
            self.gpu_mode = self.ec_handler.ec_read(int(ECS.GPU_FAN_MODE_CONTROL.value, 0))
            
            # Determinar modos actuales
            self._update_cpu_fan_mode()
            self._update_gpu_fan_mode()
            
            logging.info(f"Estados iniciales - CPU: {self.cpu_fan_mode.name}, GPU: {self.gpu_fan_mode.name}")
            
        except Exception as e:
            logging.error(f"Error al leer estados iniciales de ventiladores: {e}")
    
    def _update_cpu_fan_mode(self) -> None:
        """Actualiza el modo del ventilador CPU basado en el registro EC."""
        if self.cpu_mode == int(ECS.CPU_AUTO_MODE.value, 0):
            self.cpu_fan_mode = PFS.Auto
        elif self.cpu_mode == int(ECS.CPU_TURBO_MODE.value, 0) or self.cpu_mode == int('0xA8', 0):
            self.cpu_fan_mode = PFS.Turbo
            self.turbo_enabled = True
        elif self.cpu_mode == int(ECS.CPU_MANUAL_MODE.value, 0):
            self.cpu_fan_mode = PFS.Manual
        else:
            logging.warning(f"Modo CPU desconocido: {hex(self.cpu_mode)}")
            self.cpu_fan_mode = PFS.Auto
    
    def _update_gpu_fan_mode(self) -> None:
        """Actualiza el modo del ventilador GPU basado en el registro EC."""
        if self.gpu_mode == int(ECS.GPU_AUTO_MODE.value, 0) or self.gpu_mode == int('0x00', 0):
            self.gpu_fan_mode = PFS.Auto
        elif self.gpu_mode == int(ECS.GPU_TURBO_MODE.value, 0):
            self.gpu_fan_mode = PFS.Turbo
        elif self.gpu_mode == int(ECS.GPU_MANUAL_MODE.value, 0):
            self.gpu_fan_mode = PFS.Manual
        else:
            logging.warning(f"Modo GPU desconocido: {hex(self.gpu_mode)}")
            self.gpu_fan_mode = PFS.Auto
    
    def set_cpu_mode(self, mode: PFS) -> bool:
        """
        Establece el modo del ventilador CPU.
        
        Args:
            mode: Modo a establecer (Auto, Manual, Turbo)
            
        Returns:
            True si se estableció correctamente
        """
        try:
            if mode == PFS.Auto:
                self.ec_handler.ec_write(int(ECS.CPU_FAN_MODE_CONTROL.value, 0), int(ECS.CPU_AUTO_MODE.value, 0))
                self.cpu_fan_mode = PFS.Auto
                logging.debug("CPU modo -> AUTO")
                
            elif mode == PFS.Turbo:
                self.ec_handler.ec_write(int(ECS.CPU_FAN_MODE_CONTROL.value, 0), int(ECS.CPU_TURBO_MODE.value, 0))
                self.cpu_fan_mode = PFS.Turbo
                self.turbo_enabled = True
                logging.debug("CPU modo -> TURBO")
                
            elif mode == PFS.Manual:
                self.ec_handler.ec_write(int(ECS.CPU_FAN_MODE_CONTROL.value, 0), int(ECS.CPU_MANUAL_MODE.value, 0))
                self.cpu_fan_mode = PFS.Manual
                # Aplicar velocidad manual actual
                self.set_cpu_manual_speed(self.cpu_manual_speed)
                logging.debug("CPU modo -> MANUAL")
            
            self.fan_mode_changed.emit('cpu', mode.value)
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer modo CPU: {e}")
            return False
    
    def set_gpu_mode(self, mode: PFS) -> bool:
        """
        Establece el modo del ventilador GPU.
        
        Args:
            mode: Modo a establecer (Auto, Manual, Turbo)
            
        Returns:
            True si se estableció correctamente
        """
        try:
            if mode == PFS.Auto:
                self.ec_handler.ec_write(int(ECS.GPU_FAN_MODE_CONTROL.value, 0), int(ECS.GPU_AUTO_MODE.value, 0))
                self.gpu_fan_mode = PFS.Auto
                logging.debug("GPU modo -> AUTO")
                
            elif mode == PFS.Turbo:
                self.ec_handler.ec_write(int(ECS.GPU_FAN_MODE_CONTROL.value, 0), int(ECS.GPU_TURBO_MODE.value, 0))
                self.gpu_fan_mode = PFS.Turbo
                logging.debug("GPU modo -> TURBO")
                
            elif mode == PFS.Manual:
                self.ec_handler.ec_write(int(ECS.GPU_FAN_MODE_CONTROL.value, 0), int(ECS.GPU_MANUAL_MODE.value, 0))
                self.gpu_fan_mode = PFS.Manual
                # Aplicar velocidad manual actual
                self.set_gpu_manual_speed(self.gpu_manual_speed)
                logging.debug("GPU modo -> MANUAL")
            
            self.fan_mode_changed.emit('gpu', mode.value)
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer modo GPU: {e}")
            return False
    
    def set_cpu_manual_speed(self, speed_percent: int) -> bool:
        """
        Establece la velocidad manual del ventilador CPU.
        
        Args:
            speed_percent: Velocidad en porcentaje (0-100)
            
        Returns:
            True si se estableció correctamente
        """
        try:
            # Convertir porcentaje a valor del registro (0-100 -> 0-1000)
            speed_value = int(speed_percent * 10)
            
            # Asegurar que estamos en modo manual
            if self.cpu_fan_mode != PFS.Manual:
                self.set_cpu_mode(PFS.Manual)
            
            self.ec_handler.ec_write(int(ECS.CPU_MANUAL_SPEED_CONTROL.value, 0), speed_value)
            self.cpu_manual_speed = speed_percent
            
            logging.debug(f"CPU velocidad manual -> {speed_percent}% ({speed_value})")
            self.fan_speed_changed.emit('cpu', speed_percent)
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer velocidad CPU: {e}")
            return False
    
    def set_gpu_manual_speed(self, speed_percent: int) -> bool:
        """
        Establece la velocidad manual del ventilador GPU.
        
        Args:
            speed_percent: Velocidad en porcentaje (0-100)
            
        Returns:
            True si se estableció correctamente
        """
        try:
            # Convertir porcentaje a valor del registro (0-100 -> 0-1000)
            speed_value = int(speed_percent * 10)
            
            # Asegurar que estamos en modo manual
            if self.gpu_fan_mode != PFS.Manual:
                self.set_gpu_mode(PFS.Manual)
            
            self.ec_handler.ec_write(int(ECS.GPU_MANUAL_SPEED_CONTROL.value, 0), speed_value)
            self.gpu_manual_speed = speed_percent
            
            logging.debug(f"GPU velocidad manual -> {speed_percent}% ({speed_value})")
            self.fan_speed_changed.emit('gpu', speed_percent)
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer velocidad GPU: {e}")
            return False
    
    def set_turbo_mode(self) -> bool:
        """
        Activa el modo turbo para ambos ventiladores.
        
        Returns:
            True si se activó correctamente
        """
        try:
            cpu_success = self.set_cpu_mode(PFS.Turbo)
            gpu_success = self.set_gpu_mode(PFS.Turbo)
            
            if cpu_success and gpu_success:
                self.turbo_enabled = True
                logging.info("Modo turbo activado para CPU y GPU")
                return True
            
            return False
            
        except Exception as e:
            logging.error(f"Error al activar modo turbo: {e}")
            return False
    
    def set_auto_mode(self) -> bool:
        """
        Activa el modo automático para ambos ventiladores.
        
        Returns:
            True si se activó correctamente
        """
        try:
            cpu_success = self.set_cpu_mode(PFS.Auto)
            gpu_success = self.set_gpu_mode(PFS.Auto)
            
            if cpu_success and gpu_success:
                self.turbo_enabled = False
                logging.info("Modo automático activado para CPU y GPU")
                return True
            
            return False
            
        except Exception as e:
            logging.error(f"Error al activar modo automático: {e}")
            return False
    
    def get_current_states(self) -> Dict[str, Any]:
        """
        Obtiene los estados actuales de los ventiladores.
        
        Returns:
            Diccionario con los estados actuales
        """
        return {
            'cpu_mode': self.cpu_fan_mode.name,
            'gpu_mode': self.gpu_fan_mode.name,
            'cpu_manual_speed': self.cpu_manual_speed,
            'gpu_manual_speed': self.gpu_manual_speed,
            'turbo_enabled': self.turbo_enabled
        }
    
    def refresh_states(self) -> None:
        """Refresca los estados desde el hardware."""
        try:
            self.cpu_mode = self.ec_handler.ec_read(int(ECS.CPU_FAN_MODE_CONTROL.value, 0))
            self.gpu_mode = self.ec_handler.ec_read(int(ECS.GPU_FAN_MODE_CONTROL.value, 0))
            
            self._update_cpu_fan_mode()
            self._update_gpu_fan_mode()
            
            # Leer velocidades manuales actuales
            if self.cpu_fan_mode == PFS.Manual:
                cpu_speed_reg = self.ec_handler.ec_read(int(ECS.CPU_MANUAL_SPEED_CONTROL.value, 0))
                self.cpu_manual_speed = int(cpu_speed_reg / 10)
            
            if self.gpu_fan_mode == PFS.Manual:
                gpu_speed_reg = self.ec_handler.ec_read(int(ECS.GPU_MANUAL_SPEED_CONTROL.value, 0))
                self.gpu_manual_speed = int(gpu_speed_reg / 10)
                
        except Exception as e:
            logging.error(f"Error al refrescar estados de ventiladores: {e}")

