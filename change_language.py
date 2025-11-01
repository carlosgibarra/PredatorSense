#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de utilidad para cambiar el idioma de PredatorSense.
Permite cambiar el idioma desde la línea de comandos.
"""

import sys
import argparse
from i18n import get_i18n, set_language
from config import get_config


def list_available_languages():
    """Lista los idiomas disponibles."""
    i18n = get_i18n()
    available = i18n.get_available_languages()
    
    print("Idiomas disponibles:")
    for code, name in available.items():
        current = " (actual)" if code == i18n.current_language else ""
        print(f"  {code}: {name}{current}")


def change_language(language_code: str) -> bool:
    """
    Cambia el idioma de la aplicación.
    
    Args:
        language_code: Código del idioma a establecer
        
    Returns:
        True si se cambió correctamente
    """
    i18n = get_i18n()
    
    # Verificar que el idioma esté disponible
    if language_code not in i18n.get_available_languages():
        print(f"Error: Idioma '{language_code}' no está disponible.")
        print("Usa --list para ver los idiomas disponibles.")
        return False
    
    # Cambiar idioma en el gestor i18n
    if not set_language(language_code):
        print(f"Error: No se pudo cambiar el idioma a '{language_code}'")
        return False
    
    # Guardar en configuración
    config = get_config()
    if not config.set_language(language_code):
        print("Error: No se pudo guardar la configuración")
        return False
    
    if not config.save_config():
        print("Error: No se pudo guardar el archivo de configuración")
        return False
    
    print(f"Idioma cambiado exitosamente a: {i18n.current_language_name}")
    return True


def show_current_language():
    """Muestra el idioma actual."""
    i18n = get_i18n()
    config = get_config()
    
    current_code = i18n.current_language
    current_name = i18n.current_language_name
    config_code = config.get_language()
    
    print(f"Idioma actual: {current_code} ({current_name})")
    
    if current_code != config_code:
        print(f"Advertencia: El idioma en memoria ({current_code}) no coincide con la configuración ({config_code})")
    
    # Mostrar información de detección del sistema
    print("\nInformación de detección del idioma del sistema:")
    system_info = i18n.get_system_language_info()
    for key, value in system_info.items():
        print(f"  {key}: {value}")


def show_detection_info():
    """Muestra información detallada sobre la detección del idioma del sistema."""
    print("=== Información de Detección del Idioma del Sistema ===")
    
    try:
        # Crear una nueva instancia para probar la detección
        from i18n import I18nManager
        
        # Mostrar información del sistema
        import locale
        import os
        
        print("Información del sistema:")
        print(f"  locale.getdefaultlocale(): {locale.getdefaultlocale()}")
        print(f"  Variable LANG: {os.getenv('LANG', 'not_set')}")
        print(f"  Variable LC_ALL: {os.getenv('LC_ALL', 'not_set')}")
        print(f"  Variable LANGUAGE: {os.getenv('LANGUAGE', 'not_set')}")
        
        print("\nDetección automática:")
        # Crear instancia temporal para mostrar la detección
        temp_i18n = I18nManager()
        system_info = temp_i18n.get_system_language_info()
        
        for key, value in system_info.items():
            print(f"  {key}: {value}")
        
        print(f"\nIdioma detectado: {temp_i18n.current_language_name}")
        
        # Mostrar idiomas soportados
        print(f"\nIdiomas soportados: {list(temp_i18n.supported_languages.keys())}")
        
    except Exception as e:
        print(f"Error al obtener información de detección: {e}")


def main():
    """Función principal del script."""
    parser = argparse.ArgumentParser(
        description="Cambiar idioma de PredatorSense",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python change_language.py --list                    # Listar idiomas disponibles
  python change_language.py --current                 # Mostrar idioma actual
  python change_language.py --set es                  # Cambiar a español
  python change_language.py --set en                  # Cambiar a inglés
        """
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        '--list', '-l',
        action='store_true',
        help='Listar idiomas disponibles'
    )
    group.add_argument(
        '--current', '-c',
        action='store_true',
        help='Mostrar idioma actual'
    )
    group.add_argument(
        '--detect', '-d',
        action='store_true',
        help='Mostrar información de detección del idioma del sistema'
    )
    group.add_argument(
        '--set', '-s',
        metavar='LANGUAGE_CODE',
        help='Cambiar idioma (código: es, en, etc.)'
    )
    
    args = parser.parse_args()
    
    try:
        if args.list:
            list_available_languages()
        elif args.current:
            show_current_language()
        elif args.detect:
            show_detection_info()
        elif args.set:
            success = change_language(args.set)
            sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\nOperación cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"Error inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
