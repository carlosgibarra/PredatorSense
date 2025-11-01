#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba para la nueva arquitectura de PredatorSense.
Verifica que todos los componentes funcionen correctamente.
"""

import sys
import os
import logging

# Configurar logging para las pruebas
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def test_i18n():
    """Prueba el sistema de internacionalización."""
    print("=== Probando Sistema de Internacionalización ===")
    
    try:
        from i18n import get_i18n, set_language
        
        # Obtener instancia
        i18n = get_i18n()
        print(f"✓ Idioma actual: {i18n.current_language_name}")
        
        # Probar traducciones
        title = i18n.get_text('app.title')
        print(f"✓ Título traducido: {title}")
        
        # Probar cambio de idioma
        if 'en' in i18n.get_available_languages():
            set_language('en')
            title_en = i18n.get_text('app.title')
            print(f"✓ Cambio a inglés: {title_en}")
            
            # Volver a español
            set_language('es')
            title_es = i18n.get_text('app.title')
            print(f"✓ Cambio a español: {title_es}")
        
        print("✓ Sistema de internacionalización funcionando correctamente\n")
        return True
        
    except Exception as e:
        print(f"✗ Error en sistema de internacionalización: {e}\n")
        return False

def test_config():
    """Prueba el sistema de configuración."""
    print("=== Probando Sistema de Configuración ===")
    
    try:
        from config import get_config
        
        config = get_config()
        
        # Probar lectura de configuración
        language = config.get_language()
        print(f"✓ Idioma configurado: {language}")
        
        window_config = config.get_window_config()
        print(f"✓ Configuración de ventana: {window_config}")
        
        # Probar escritura de configuración
        config.set('test.value', 'test_data')
        test_value = config.get('test.value')
        print(f"✓ Escritura/lectura de configuración: {test_value}")
        
        # Limpiar valor de prueba
        config.set('test.value', None)
        
        print("✓ Sistema de configuración funcionando correctamente\n")
        return True
        
    except Exception as e:
        print(f"✗ Error en sistema de configuración: {e}\n")
        return False

def test_core_imports():
    """Prueba las importaciones del core."""
    print("=== Probando Importaciones del Core ===")
    
    try:
        from core import PredatorController, SensorMonitor, FanController, PowerManager
        from core.constants import ECS, PFS, PredatorMode
        
        print("✓ PredatorController importado correctamente")
        print("✓ SensorMonitor importado correctamente")
        print("✓ FanController importado correctamente")
        print("✓ PowerManager importado correctamente")
        print("✓ Constantes importadas correctamente")
        
        # Probar constantes
        print(f"✓ Modo CPU AUTO: {ECS.CPU_AUTO_MODE.value}")
        print(f"✓ Estado ventilador Auto: {PFS.Auto.value}")
        print(f"✓ Modo Predator Default: {PredatorMode.DEFAULT.value}")
        
        print("✓ Módulos del core funcionando correctamente\n")
        return True
        
    except Exception as e:
        print(f"✗ Error en importaciones del core: {e}\n")
        return False

def test_ui_imports():
    """Prueba las importaciones de la UI."""
    print("=== Probando Importaciones de la UI ===")
    
    try:
        from ui import MainWindow, CustomChart
        from ui.widgets import CustomChart as WidgetChart
        from ui.predator_ui import Ui_PredatorSense
        
        print("✓ MainWindow importado correctamente")
        print("✓ CustomChart importado correctamente")
        print("✓ Ui_PredatorSense importado correctamente")
        
        print("✓ Módulos de UI funcionando correctamente\n")
        return True
        
    except Exception as e:
        print(f"✗ Error en importaciones de UI: {e}\n")
        return False

def test_language_files():
    """Prueba que los archivos de idioma existan y sean válidos."""
    print("=== Probando Archivos de Idioma ===")
    
    try:
        import json
        from utils import get_resource_path
        
        # Verificar archivos de idioma
        languages = ['es', 'en']
        for lang in languages:
            lang_file = get_resource_path(f'lang/{lang}.json')
            if os.path.exists(lang_file):
                with open(lang_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'app' in data and 'title' in data['app']:
                        print(f"✓ Archivo {lang}.json válido: {data['app']['title']}")
                    else:
                        print(f"✗ Archivo {lang}.json inválido: falta estructura básica")
                        return False
            else:
                print(f"✗ Archivo {lang}.json no encontrado")
                return False
        
        print("✓ Archivos de idioma funcionando correctamente\n")
        return True
        
    except Exception as e:
        print(f"✗ Error en archivos de idioma: {e}\n")
        return False

def test_script_utilities():
    """Prueba los scripts de utilidad."""
    print("=== Probando Scripts de Utilidad ===")
    
    try:
        # Probar script de cambio de idioma
        import subprocess
        result = subprocess.run([
            sys.executable, 'change_language.py', '--current'
        ], capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            print("✓ Script change_language.py funcionando")
        else:
            print(f"✗ Error en change_language.py: {result.stderr}")
            return False
        
        print("✓ Scripts de utilidad funcionando correctamente\n")
        return True
        
    except Exception as e:
        print(f"✗ Error en scripts de utilidad: {e}\n")
        return False

def main():
    """Función principal de pruebas."""
    print("Iniciando pruebas de la nueva arquitectura de PredatorSense\n")
    
    tests = [
        test_i18n,
        test_config,
        test_core_imports,
        test_ui_imports,
        test_language_files,
        test_script_utilities
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("=== Resumen de Pruebas ===")
    print(f"Pruebas pasadas: {passed}/{total}")
    
    if passed == total:
        print("✓ Todas las pruebas pasaron correctamente!")
        print("✓ La nueva arquitectura está funcionando correctamente")
        return 0
    else:
        print("✗ Algunas pruebas fallaron")
        print("✗ Revisar los errores mostrados arriba")
        return 1

if __name__ == "__main__":
    sys.exit(main())



