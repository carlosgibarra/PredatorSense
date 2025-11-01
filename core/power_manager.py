# -*- coding: utf-8 -*-
"""
Gestor de energía del sistema PredatorSense.
Maneja el control de batería, carga USB y límites de energía.
"""

import logging
from typing import Dict, Any, Optional
from PyQt5.QtCore import QObject, pyqtSignal

from core.constants import ECS, PowerStatus, BatteryStatus
from ecwrite import ECWrite


class PowerManager(QObject):
    """
    Gestor de energía del sistema.
    Maneja el control de batería, carga USB y límites de energía.
    """
    
    # Señales Qt para notificar cambios
    power_status_changed = pyqtSignal(bool)  # Emite estado de conexión
    battery_status_changed = pyqtSignal(int, str)  # Emite (estado, descripción)
    charge_limit_changed = pyqtSignal(bool)  # Emite límite activado/desactivado
    usb_charging_changed = pyqtSignal(bool)  # Emite carga USB activada/desactivada
    
    def __init__(self, ec_handler: ECWrite):
        """
        Inicializa el gestor de energía.
        
        Args:
            ec_handler: Instancia del controlador EC
        """
        super().__init__()
        self.ec_handler = ec_handler
        
        # Estados actuales
        self.power_plugged = False
        self.battery_status = BatteryStatus.OFF
        self.charge_limit_enabled = False
        self.usb_charging_enabled = True
        
        # Leer estados iniciales
        self._read_initial_states()
    
    def _read_initial_states(self) -> None:
        """Lee los estados iniciales de energía desde el EC."""
        try:
            # Estado de energía
            power_status = self.ec_handler.ec_read(int(ECS.POWERSTATUS.value, 0))
            self.power_plugged = power_status == int(ECS.POWERPLUGGEDIN.value, 0)
            
            # Estado de batería
            battery_status = self.ec_handler.ec_read(int(ECS.BATTERYSTATUS.value, 0))
            self.battery_status = self._parse_battery_status(battery_status)
            
            # Límite de carga
            charge_limit = self.ec_handler.ec_read(int(ECS.BATTERYCHARGELIMIT.value, 0))
            self.charge_limit_enabled = charge_limit == int(ECS.BATTERYLIMITON.value, 0)
            
            # Carga USB
            usb_charging = self.ec_handler.ec_read(int(ECS.POWEROFFUSBCHARGING.value, 0))
            self.usb_charging_enabled = usb_charging == int(ECS.USBCHARGINGON.value, 0)
            
            logging.info(f"Estados iniciales - Energía: {'Conectado' if self.power_plugged else 'Desconectado'}, "
                        f"Batería: {self._get_battery_status_description()}, "
                        f"Límite: {'Activado' if self.charge_limit_enabled else 'Desactivado'}")
            
        except Exception as e:
            logging.error(f"Error al leer estados iniciales de energía: {e}")
    
    def _parse_battery_status(self, status_value: int) -> BatteryStatus:
        """
        Parsea el valor del registro de batería a enum.
        
        Args:
            status_value: Valor del registro EC
            
        Returns:
            Estado de batería correspondiente
        """
        if status_value == int(ECS.BATTERYPLUGGEDINANDCHARGING.value, 0):
            return BatteryStatus.CHARGING
        elif status_value == int(ECS.BATTERYDRAINING.value, 0):
            return BatteryStatus.DISCHARGING
        elif status_value == int(ECS.BATTERYOFF.value, 0):
            return BatteryStatus.OFF
        else:
            logging.warning(f"Estado de batería desconocido: {hex(status_value)}")
            return BatteryStatus.OFF
    
    def _get_battery_status_description(self) -> str:
        """
        Obtiene la descripción del estado de batería actual.
        
        Returns:
            Descripción del estado
        """
        if self.battery_status == BatteryStatus.CHARGING:
            return "Cargando"
        elif self.battery_status == BatteryStatus.DISCHARGING:
            return "Descargando"
        elif self.battery_status == BatteryStatus.OFF:
            return "Batería No En Uso"
        else:
            return "Desconocido"
    
    def refresh_power_status(self) -> bool:
        """
        Actualiza el estado de energía desde el hardware.
        
        Returns:
            True si hubo cambios
        """
        try:
            power_status = self.ec_handler.ec_read(int(ECS.POWERSTATUS.value, 0))
            new_power_plugged = power_status == int(ECS.POWERPLUGGEDIN.value, 0)
            
            if new_power_plugged != self.power_plugged:
                self.power_plugged = new_power_plugged
                self.power_status_changed.emit(self.power_plugged)
                logging.debug(f"Estado de energía cambiado: {'Conectado' if self.power_plugged else 'Desconectado'}")
                return True
            
            return False
            
        except Exception as e:
            logging.error(f"Error al refrescar estado de energía: {e}")
            return False
    
    def refresh_battery_status(self) -> bool:
        """
        Actualiza el estado de batería desde el hardware.
        
        Returns:
            True si hubo cambios
        """
        try:
            battery_status = self.ec_handler.ec_read(int(ECS.BATTERYSTATUS.value, 0))
            new_battery_status = self._parse_battery_status(battery_status)
            
            if new_battery_status != self.battery_status:
                old_description = self._get_battery_status_description()
                self.battery_status = new_battery_status
                new_description = self._get_battery_status_description()
                
                self.battery_status_changed.emit(self.battery_status.value, new_description)
                logging.debug(f"Estado de batería cambiado: {old_description} -> {new_description}")
                return True
            
            return False
            
        except Exception as e:
            logging.error(f"Error al refrescar estado de batería: {e}")
            return False
    
    def set_charge_limit(self, enabled: bool) -> bool:
        """
        Establece el límite de carga de batería.
        
        Args:
            enabled: True para activar el límite, False para desactivarlo
            
        Returns:
            True si se estableció correctamente
        """
        try:
            if enabled:
                self.ec_handler.ec_write(int(ECS.BATTERYCHARGELIMIT.value, 0), int(ECS.BATTERYLIMITON.value, 0))
                logging.debug("Límite de carga activado")
            else:
                self.ec_handler.ec_write(int(ECS.BATTERYCHARGELIMIT.value, 0), int(ECS.BATTERYLIMITOFF.value, 0))
                logging.debug("Límite de carga desactivado")
            
            self.charge_limit_enabled = enabled
            self.charge_limit_changed.emit(enabled)
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer límite de carga: {e}")
            return False
    
    def set_usb_charging(self, enabled: bool) -> bool:
        """
        Establece la carga USB mientras el sistema está apagado.
        
        Args:
            enabled: True para activar la carga USB, False para desactivarla
            
        Returns:
            True si se estableció correctamente
        """
        try:
            if enabled:
                self.ec_handler.ec_write(int(ECS.POWEROFFUSBCHARGING.value, 0), int(ECS.USBCHARGINGON.value, 0))
                logging.debug("Carga USB activada")
            else:
                self.ec_handler.ec_write(int(ECS.POWEROFFUSBCHARGING.value, 0), int(ECS.USBCHARGINGOFF.value, 0))
                logging.debug("Carga USB desactivada")
            
            self.usb_charging_enabled = enabled
            self.usb_charging_changed.emit(enabled)
            return True
            
        except Exception as e:
            logging.error(f"Error al establecer carga USB: {e}")
            return False
    
    def refresh_all_states(self) -> Dict[str, bool]:
        """
        Actualiza todos los estados de energía.
        
        Returns:
            Diccionario indicando qué estados cambiaron
        """
        changes = {
            'power_changed': self.refresh_power_status(),
            'battery_changed': self.refresh_battery_status(),
            'charge_limit_changed': False,
            'usb_charging_changed': False
        }
        
        # También verificar límite de carga y USB si es necesario
        try:
            charge_limit = self.ec_handler.ec_read(int(ECS.BATTERYCHARGELIMIT.value, 0))
            new_charge_limit = charge_limit == int(ECS.BATTERYLIMITON.value, 0)
            if new_charge_limit != self.charge_limit_enabled:
                self.charge_limit_enabled = new_charge_limit
                changes['charge_limit_changed'] = True
            
            usb_charging = self.ec_handler.ec_read(int(ECS.POWEROFFUSBCHARGING.value, 0))
            new_usb_charging = usb_charging == int(ECS.USBCHARGINGON.value, 0)
            if new_usb_charging != self.usb_charging_enabled:
                self.usb_charging_enabled = new_usb_charging
                changes['usb_charging_changed'] = True
                
        except Exception as e:
            logging.error(f"Error al refrescar estados adicionales: {e}")
        
        return changes
    
    def get_current_states(self) -> Dict[str, Any]:
        """
        Obtiene los estados actuales de energía.
        
        Returns:
            Diccionario con los estados actuales
        """
        return {
            'power_plugged': self.power_plugged,
            'battery_status': self.battery_status.value,
            'battery_description': self._get_battery_status_description(),
            'charge_limit_enabled': self.charge_limit_enabled,
            'usb_charging_enabled': self.usb_charging_enabled
        }

