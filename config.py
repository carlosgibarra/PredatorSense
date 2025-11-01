# -*- coding: utf-8 -*-
"""
Configuración de la aplicación PredatorSense.
Maneja configuraciones persistentes y preferencias del usuario.
"""

import json
import os
import logging
from typing import Dict, Any, Optional
from utils import get_resource_path


class Config:
    """Clase para manejar la configuración de la aplicación."""
    
    # Archivo de configuración
    CONFIG_FILE = "config.json"
    
    # Configuraciones por defecto
    DEFAULT_CONFIG = {
        "language": "es",  # Idioma por defecto: español
        "window": {
            "width": 480,
            "height": 680,
            "x": -1,  # -1 significa centrado
            "y": -1
        },
        "monitoring": {
            "update_interval": 1000,  # ms
            "chart_samples": 64
        },
        "fan_control": {
            "cpu_manual_speed": 30,
            "gpu_manual_speed": 30
        },
        "undervolt": {
            "core_offset": 80,
            "cache_offset": 80
        },
        "theme": {
            "dark_mode": True
        }
    }
    
    def __init__(self):
        """Inicializa el gestor de configuración."""
        self.config_file_path = get_resource_path(self.CONFIG_FILE)
        self._config = self.DEFAULT_CONFIG.copy()
        self.load_config()
    
    def load_config(self) -> None:
        """Carga la configuración desde el archivo."""
        try:
            if os.path.exists(self.config_file_path):
                with open(self.config_file_path, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                    self._config.update(file_config)
                    logging.info("Configuración cargada desde archivo")
            else:
                logging.info("Archivo de configuración no encontrado, usando valores por defecto")
                self.save_config()
        except Exception as e:
            logging.error(f"Error al cargar configuración: {e}")
            self._config = self.DEFAULT_CONFIG.copy()
    
    def save_config(self) -> bool:
        """
        Guarda la configuración en el archivo.
        
        Returns:
            True si se guardó correctamente
        """
        try:
            with open(self.config_file_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
            logging.info("Configuración guardada correctamente")
            return True
        except Exception as e:
            logging.error(f"Error al guardar configuración: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Obtiene un valor de configuración.
        
        Args:
            key: Clave de configuración (ej: 'language', 'window.width')
            default: Valor por defecto si no se encuentra la clave
            
        Returns:
            Valor de configuración o el valor por defecto
        """
        try:
            keys = key.split('.')
            value = self._config
            
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return default
            
            return value
        except Exception:
            return default
    
    def set(self, key: str, value: Any) -> bool:
        """
        Establece un valor de configuración.
        
        Args:
            key: Clave de configuración
            value: Valor a establecer
            
        Returns:
            True si se estableció correctamente
        """
        try:
            keys = key.split('.')
            config = self._config
            
            # Navegar hasta el penúltimo nivel
            for k in keys[:-1]:
                if k not in config or not isinstance(config[k], dict):
                    config[k] = {}
                config = config[k]
            
            # Establecer el valor final
            config[keys[-1]] = value
            return True
        except Exception as e:
            logging.error(f"Error al establecer configuración '{key}': {e}")
            return False
    
    def get_language(self) -> str:
        """Obtiene el idioma configurado."""
        return self.get('language', 'es')
    
    def set_language(self, language: str) -> bool:
        """
        Establece el idioma.
        
        Args:
            language: Código del idioma (ej: 'es', 'en')
            
        Returns:
            True si se estableció correctamente
        """
        return self.set('language', language)
    
    def get_window_config(self) -> Dict[str, Any]:
        """Obtiene la configuración de ventana."""
        return self.get('window', self.DEFAULT_CONFIG['window'])
    
    def set_window_config(self, width: int, height: int, x: int = -1, y: int = -1) -> bool:
        """
        Establece la configuración de ventana.
        
        Args:
            width: Ancho de ventana
            height: Alto de ventana
            x: Posición X (-1 para centrado)
            y: Posición Y (-1 para centrado)
            
        Returns:
            True si se estableció correctamente
        """
        return self.set('window', {
            'width': width,
            'height': height,
            'x': x,
            'y': y
        })
    
    def get_monitoring_config(self) -> Dict[str, Any]:
        """Obtiene la configuración de monitoreo."""
        return self.get('monitoring', self.DEFAULT_CONFIG['monitoring'])
    
    def set_monitoring_config(self, update_interval: int = 1000, chart_samples: int = 64) -> bool:
        """
        Establece la configuración de monitoreo.
        
        Args:
            update_interval: Intervalo de actualización en ms
            chart_samples: Número de muestras en gráficos
            
        Returns:
            True si se estableció correctamente
        """
        return self.set('monitoring', {
            'update_interval': update_interval,
            'chart_samples': chart_samples
        })
    
    def get_fan_config(self) -> Dict[str, Any]:
        """Obtiene la configuración de ventiladores."""
        return self.get('fan_control', self.DEFAULT_CONFIG['fan_control'])
    
    def set_fan_config(self, cpu_speed: int = 30, gpu_speed: int = 30) -> bool:
        """
        Establece la configuración de ventiladores.
        
        Args:
            cpu_speed: Velocidad manual por defecto del CPU (%)
            gpu_speed: Velocidad manual por defecto del GPU (%)
            
        Returns:
            True si se estableció correctamente
        """
        return self.set('fan_control', {
            'cpu_manual_speed': cpu_speed,
            'gpu_manual_speed': gpu_speed
        })
    
    def get_undervolt_config(self) -> Dict[str, Any]:
        """Obtiene la configuración de undervolting."""
        return self.get('undervolt', self.DEFAULT_CONFIG['undervolt'])
    
    def set_undervolt_config(self, core_offset: int = 80, cache_offset: int = 80) -> bool:
        """
        Establece la configuración de undervolting.
        
        Args:
            core_offset: Offset del core en mV
            cache_offset: Offset del cache en mV
            
        Returns:
            True si se estableció correctamente
        """
        return self.set('undervolt', {
            'core_offset': core_offset,
            'cache_offset': cache_offset
        })
    
    def get_theme_config(self) -> Dict[str, Any]:
        """Obtiene la configuración del tema."""
        return self.get('theme', self.DEFAULT_CONFIG['theme'])
    
    def set_theme_config(self, dark_mode: bool = True) -> bool:
        """
        Establece la configuración del tema.
        
        Args:
            dark_mode: True para tema oscuro, False para tema claro
            
        Returns:
            True si se estableció correctamente
        """
        return self.set('theme', {
            'dark_mode': dark_mode
        })
    
    def reset_to_defaults(self) -> bool:
        """
        Resetea toda la configuración a los valores por defecto.
        
        Returns:
            True si se reseteó correctamente
        """
        try:
            self._config = self.DEFAULT_CONFIG.copy()
            return self.save_config()
        except Exception as e:
            logging.error(f"Error al resetear configuración: {e}")
            return False
    
    def export_config(self, file_path: str) -> bool:
        """
        Exporta la configuración a un archivo.
        
        Args:
            file_path: Ruta del archivo de destino
            
        Returns:
            True si se exportó correctamente
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=2, ensure_ascii=False)
            logging.info(f"Configuración exportada a: {file_path}")
            return True
        except Exception as e:
            logging.error(f"Error al exportar configuración: {e}")
            return False
    
    def import_config(self, file_path: str) -> bool:
        """
        Importa la configuración desde un archivo.
        
        Args:
            file_path: Ruta del archivo de origen
            
        Returns:
            True si se importó correctamente
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
                self._config.update(imported_config)
            logging.info(f"Configuración importada desde: {file_path}")
            return self.save_config()
        except Exception as e:
            logging.error(f"Error al importar configuración: {e}")
            return False


# Instancia global de configuración
_config_instance: Optional[Config] = None


def get_config() -> Config:
    """
    Obtiene la instancia global de configuración.
    
    Returns:
        Instancia del gestor de configuración
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = Config()
    return _config_instance



