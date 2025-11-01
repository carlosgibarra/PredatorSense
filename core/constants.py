# -*- coding: utf-8 -*-
"""
Constantes del sistema PredatorSense.
Contiene todas las constantes relacionadas con el control del hardware.
"""

import enum
from typing import Dict, Any


class ECS(enum.Enum):
    """Constantes de registro EC (Embedded Controller)."""
    
    # Control de ventiladores GPU
    GPU_FAN_MODE_CONTROL = '0x21'
    GPU_AUTO_MODE = '0x50'
    GPU_TURBO_MODE = '0x60'
    GPU_MANUAL_MODE = '0x70'
    GPU_MANUAL_SPEED_CONTROL = '0x3A'
    
    # Control de ventiladores CPU
    CPU_FAN_MODE_CONTROL = '0x22'
    CPU_AUTO_MODE = '0x54'
    CPU_TURBO_MODE = '0x58'
    CPU_MANUAL_MODE = '0x5C'
    CPU_MANUAL_SPEED_CONTROL = '0x37'
    
    # Control de teclado
    KB_30_SEC_AUTO = '0x06'
    KB_30_AUTO_OFF = '0x00'
    KB_30_AUTO_ON = '0x1E'
    
    # Control LED Turbo
    TURBO_LED_CONTROL = '0x5B'
    TURBO_LED_ON = '0x01'
    TURBO_LED_OFF = '0x00'
    
    # Lectura de velocidades de ventiladores
    CPUFANSPEEDHIGHBITS = '0x13'
    CPUFANSPEEDLOWBITS = '0x14'
    GPUFANSPEEDHIGHBITS = '0x15'
    GPUFANSPEEDLOWBITS = '0x16'
    
    # Lectura de temperaturas
    CPUTEMP = '0xB0'
    GPUTEMP = '0xB7'
    SYSTEMP = '0xB3'
    
    # Estado de energía
    POWERSTATUS = '0x00'
    POWERPLUGGEDIN = '0x01'
    POWERUNPLUGGED = '0x00'
    
    # Control de batería
    BATTERYCHARGELIMIT = '0x03'
    BATTERYLIMITON = '0x51'
    BATTERYLIMITOFF = '0x11'
    
    BATTERYSTATUS = '0xC1'
    BATTERYPLUGGEDINANDCHARGING = '0x02'
    BATTERYDRAINING = '0x01'
    BATTERYOFF = '0x00'
    
    # Carga USB
    POWEROFFUSBCHARGING = '0x08'
    USBCHARGINGON = '0x0F'
    USBCHARGINGOFF = '0x1F'
    
    # Overdrive LCD
    LCDOVERDRIVE = '0x21'  # (0x_0 = off, 0x_8 = on) - high bit
    
    # Modos Predator
    PREDATORMODE = '0x2C'
    QUIETMODE = '0x00'
    DEFAULTMODE = '0x01'
    EXTREMEMODE = '0x04'
    TURBOMODE = '0x05'
    
    # Trackpad
    TRACKPADSTATUS = '0xA1'
    TRACKPADENABLED = '0x00'
    TRACKPADDISABLED = '0x04'


class PFS(enum.Enum):
    """Estados de ventiladores del procesador."""
    Manual = 0
    Auto = 1
    Turbo = 2


class PredatorMode(enum.Enum):
    """Modos de operación Predator."""
    QUIET = 0
    DEFAULT = 1
    EXTREME = 4
    TURBO = 5


class PowerStatus(enum.Enum):
    """Estados de energía."""
    PLUGGED = 1
    UNPLUGGED = 0


class BatteryStatus(enum.Enum):
    """Estados de batería."""
    CHARGING = 2
    DISCHARGING = 1
    OFF = 0


# Constantes de undervolting
UNDERVOLT_PATH = "<user_path>/.local/lib/python3.8/site-packages/undervolt.py"
COREOFFSET = 80  # mV
CACHEOFFSET = 80  # mV
UPDATE_INTERVAL = 1000  # 1 segundo

# Configuración de gráficos
CHART_CONFIG = {
    'voltage': {
        'sample_count': 64,
        'area_series_color': '#80FF0000',
        'line_series_color': '#E74C3C',
        'axis_x_range': (0, 64),
        'axis_y_range': (0.5, 1.2),
    },
    'cpu_temp': {
        'sample_count': 64,
        'area_series_color': '#800000ff',
        'line_series_color': '#0E86D4',
        'axis_x_range': (0, 64),
        'axis_y_range': (0, 110),
    },
    'gpu_temp': {
        'sample_count': 64,
        'area_series_color': '#8000ff00',
        'line_series_color': '#0E8600',
        'axis_x_range': (0, 64),
        'axis_y_range': (0, 110),
    },
    'sys_temp': {
        'sample_count': 64,
        'area_series_color': '#8000ffff',
        'line_series_color': '#0Effff',
        'axis_x_range': (0, 64),
        'axis_y_range': (0, 110),
    },
    'cpu_fan': {
        'sample_count': 64,
        'area_series_color': '#800080ff',
        'line_series_color': '#0E80ff',
        'axis_x_range': (0, 64),
        'axis_y_range': (0, 5660),
    },
    'gpu_fan': {
        'sample_count': 64,
        'area_series_color': '#8000ff80',
        'line_series_color': '#0Eff80',
        'axis_x_range': (0, 64),
        'axis_y_range': (0, 5660),
    }
}



