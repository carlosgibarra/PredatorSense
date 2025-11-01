# PredatorSense - Nueva Arquitectura

## Descripción

PredatorSense es una aplicación para controlar y monitorear las funciones de hardware de laptops Acer Predator en Linux. La aplicación ha sido completamente reestructurada para mejorar la mantenibilidad, extensibilidad y soporte multilenguaje.

## Nueva Arquitectura

### Estructura del Proyecto

```
PredatorSense/
├── core/                    # Lógica de negocio
│   ├── __init__.py
│   ├── constants.py         # Constantes del sistema
│   ├── sensor_monitor.py    # Monitor de sensores
│   ├── fan_controller.py    # Control de ventiladores
│   ├── power_manager.py     # Gestión de energía
│   └── predator_controller.py # Controlador principal
├── ui/                      # Interfaz de usuario
│   ├── __init__.py
│   ├── main_window.py       # Ventana principal
│   ├── predator_ui.py       # Definición de UI
│   └── widgets.py           # Widgets personalizados
├── lang/                    # Archivos de idiomas
│   ├── es.json             # Español
│   └── en.json             # Inglés
├── i18n.py                 # Sistema de internacionalización
├── config.py               # Gestión de configuración
├── change_language.py      # Script para cambiar idiomas
├── main_new.py            # Punto de entrada principal
└── utils.py               # Utilidades comunes
```

### Separación de Responsabilidades

#### Core (Lógica de Negocio)
- **PredatorController**: Coordinador principal que maneja todos los subsistemas
- **SensorMonitor**: Monitoreo de temperaturas, voltajes y velocidades
- **FanController**: Control de ventiladores CPU y GPU
- **PowerManager**: Gestión de energía, batería y carga USB
- **Constants**: Todas las constantes del sistema centralizadas

#### UI (Interfaz de Usuario)
- **MainWindow**: Ventana principal que integra UI con lógica
- **PredatorUI**: Definición de la interfaz de usuario
- **CustomChart**: Widgets de gráficos personalizados
- Completamente separada de la lógica de negocio

#### Internacionalización
- **I18nManager**: Gestión de idiomas y traducciones
- Archivos JSON para cada idioma soportado
- Sistema extensible para agregar nuevos idiomas
- Configuración persistente de idioma

## Características Principales

### 1. Soporte Multilenguaje con Detección Automática
- **Español** (idioma por defecto)
- **Inglés**
- **Detección automática** del idioma del sistema operativo
- Mapeo inteligente de idiomas no soportados
- Sistema extensible para más idiomas
- Cambio de idioma en tiempo de ejecución
- Script de línea de comandos para cambio de idioma

### 2. Arquitectura Modular
- Lógica completamente separada de la interfaz
- Subsistemas independientes y comunicables
- Fácil mantenimiento y extensión
- Código más limpio y organizado

### 3. Gestión de Configuración
- Configuración persistente en JSON
- Valores por defecto sensatos
- Importación/exportación de configuraciones
- Reseteo a valores por defecto

### 4. Monitoreo en Tiempo Real
- Lectura continua de sensores
- Gráficos actualizados en tiempo real
- Notificaciones de cambios de estado
- Sistema de callbacks extensible

## Uso

### Ejecución Normal
```bash
python main_new.py
```

### Cambio de Idioma
```bash
# Listar idiomas disponibles
python change_language.py --list

# Cambiar a español
python change_language.py --set es

# Cambiar a inglés
python change_language.py --set en

# Ver idioma actual
python change_language.py --current

# Ver información de detección del idioma del sistema
python change_language.py --detect
```

### Configuración
La configuración se guarda automáticamente en `config.json`. Puedes:
- Modificar valores manualmente
- Exportar configuración: `config.export_config('backup.json')`
- Importar configuración: `config.import_config('backup.json')`
- Resetear a valores por defecto: `config.reset_to_defaults()`

## Detección Automática de Idioma

La aplicación detecta automáticamente el idioma del sistema operativo usando múltiples fuentes:

### Fuentes de Detección (en orden de prioridad)
1. **locale.getdefaultlocale()** - Idioma principal del sistema
2. **Variable LANG** - Variable de entorno estándar
3. **Variable LC_ALL** - Variable de entorno de localización
4. **Mapeo inteligente** - Idiomas no soportados se mapean a idiomas similares

### Mapeo de Idiomas
- **Español**: `es`, `es_ES`, `es_CO`, `es_MX`, etc. → `es`
- **Inglés**: `en`, `en_US`, `en_GB`, `en_CA`, etc. → `en`
- **Otros idiomas**: `de`, `fr`, `it`, `pt`, etc. → `en` (temporal)

### Ejemplos de Detección
```bash
# Sistema en español colombiano
LANG=es_CO.UTF-8 → Detectado: Español (es)

# Sistema en inglés americano  
LANG=en_US.UTF-8 → Detectado: English (en)

# Sistema en alemán (mapeado a inglés)
LANG=de_DE.UTF-8 → Detectado: English (en)

# Sistema sin configuración
LANG=C → Detectado: Español (es) - idioma por defecto
```

## Agregar Nuevos Idiomas

1. Crear archivo JSON en `lang/` con el código del idioma (ej: `fr.json` para francés)
2. Añadir el idioma a `I18nManager.SUPPORTED_LANGUAGES` en `i18n.py`
3. Actualizar el mapeo en `_map_similar_language()` para el nuevo idioma
4. Traducir todas las claves del archivo `es.json` al nuevo idioma

Ejemplo de estructura de archivo de idioma:
```json
{
  "app": {
    "title": "Linux PredatorSense",
    "window_title": "Predator Sense™"
  },
  "tabs": {
    "home": "Home",
    "monitoring": "Monitoring"
  }
  // ... más traducciones
}
```

## Ventajas de la Nueva Arquitectura

### Para Desarrolladores
- **Mantenibilidad**: Código organizado y modular
- **Extensibilidad**: Fácil agregar nuevas funcionalidades
- **Testabilidad**: Lógica separada permite pruebas unitarias
- **Reutilización**: Componentes independientes y reutilizables

### Para Usuarios
- **Multilenguaje**: Interfaz en su idioma preferido
- **Detección automática**: Se adapta al idioma del sistema automáticamente
- **Configuración**: Preferencias guardadas automáticamente
- **Estabilidad**: Arquitectura más robusta y confiable
- **Extensibilidad**: Fácil agregar nuevos idiomas

### Para el Proyecto
- **Escalabilidad**: Estructura que crece con el proyecto
- **Documentación**: Código autodocumentado y organizado
- **Colaboración**: Estructura clara para múltiples desarrolladores
- **Futuro**: Base sólida para nuevas funcionalidades

## Migración desde la Versión Anterior

La nueva arquitectura es completamente compatible con la funcionalidad existente, pero con mejoras significativas:

1. **Funcionalidad**: Todas las características originales se mantienen
2. **Interfaz**: Misma apariencia visual con mejor organización interna
3. **Rendimiento**: Mejor gestión de recursos y actualizaciones
4. **Configuración**: Sistema de configuración más robusto

## Desarrollo Futuro

La nueva arquitectura permite fácilmente:
- Agregar nuevos tipos de sensores
- Implementar nuevas funcionalidades de control
- Crear interfaces alternativas (CLI, web, etc.)
- Agregar más idiomas
- Implementar plugins o extensiones
- Mejorar el sistema de notificaciones

## Requisitos

- Python 3.6+
- PyQt5
- Módulos del sistema (ecwrite, undervolt)
- Permisos de root para control de hardware

## Licencia

Mantiene la misma licencia que la versión original.
