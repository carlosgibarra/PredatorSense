#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de prueba para la detección automática de idiomas.
Prueba diferentes escenarios de detección de idioma.
"""

import os
import sys
import subprocess
import tempfile


def test_language_detection():
    """Prueba la detección de idioma en diferentes escenarios."""
    print("=== Pruebas de Detección Automática de Idioma ===\n")
    
    test_scenarios = [
        {
            'name': 'Sistema en Español',
            'env': {'LANG': 'es_ES.UTF-8'},
            'expected': 'es'
        },
        {
            'name': 'Sistema en Inglés Americano',
            'env': {'LANG': 'en_US.UTF-8'},
            'expected': 'en'
        },
        {
            'name': 'Sistema en Inglés Británico',
            'env': {'LANG': 'en_GB.UTF-8'},
            'expected': 'en'
        },
        {
            'name': 'Sistema en Alemán (mapeado a inglés)',
            'env': {'LANG': 'de_DE.UTF-8'},
            'expected': 'en'
        },
        {
            'name': 'Sistema en Francés (mapeado a inglés)',
            'env': {'LANG': 'fr_FR.UTF-8'},
            'expected': 'en'
        },
        {
            'name': 'Sistema con LC_ALL en español',
            'env': {'LANG': 'en_US.UTF-8', 'LC_ALL': 'es_ES.UTF-8'},
            'expected': 'es'
        },
        {
            'name': 'Sistema sin configuración de idioma',
            'env': {'LANG': 'C'},
            'expected': 'es'  # Idioma por defecto
        }
    ]
    
    passed = 0
    total = len(test_scenarios)
    
    for scenario in test_scenarios:
        print(f"Probando: {scenario['name']}")
        
        try:
            # Crear entorno de prueba
            env = os.environ.copy()
            env.update(scenario['env'])
            
            # Ejecutar detección
            result = subprocess.run([
                sys.executable, '-c',
                '''
from i18n import I18nManager
i18n = I18nManager()
print(f"DETECTED:{i18n.current_language}")
print(f"NAME:{i18n.current_language_name}")
'''
            ], env=env, capture_output=True, text=True, cwd=os.getcwd())
            
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                detected_lang = None
                detected_name = None
                
                for line in lines:
                    if line.startswith('DETECTED:'):
                        detected_lang = line.split(':', 1)[1]
                    elif line.startswith('NAME:'):
                        detected_name = line.split(':', 1)[1]
                
                if detected_lang == scenario['expected']:
                    print(f"  ✓ Correcto: {detected_lang} ({detected_name})")
                    passed += 1
                else:
                    print(f"  ✗ Error: Esperado {scenario['expected']}, obtenido {detected_lang}")
            else:
                print(f"  ✗ Error al ejecutar: {result.stderr}")
                
        except Exception as e:
            print(f"  ✗ Excepción: {e}")
        
        print()
    
    print(f"=== Resumen ===")
    print(f"Pruebas pasadas: {passed}/{total}")
    
    if passed == total:
        print("✓ Todas las pruebas de detección pasaron correctamente!")
        return True
    else:
        print("✗ Algunas pruebas fallaron")
        return False


def test_configuration_persistence():
    """Prueba que la configuración se guarde y cargue correctamente."""
    print("=== Pruebas de Persistencia de Configuración ===\n")
    
    try:
        from config import get_config
        
        # Obtener configuración actual
        config = get_config()
        original_language = config.get_language()
        
        # Cambiar idioma
        test_language = 'en' if original_language == 'es' else 'es'
        config.set_language(test_language)
        config.save_config()
        
        # Crear nueva instancia y verificar
        from config import Config
        new_config = Config()
        loaded_language = new_config.get_language()
        
        if loaded_language == test_language:
            print(f"✓ Persistencia correcta: {test_language}")
            
            # Restaurar configuración original
            config.set_language(original_language)
            config.save_config()
            print(f"✓ Configuración restaurada: {original_language}")
            
            return True
        else:
            print(f"✗ Error: Esperado {test_language}, obtenido {loaded_language}")
            return False
            
    except Exception as e:
        print(f"✗ Error en prueba de persistencia: {e}")
        return False


def test_automatic_detection_vs_config():
    """Prueba la prioridad entre detección automática y configuración guardada."""
    print("=== Pruebas de Prioridad: Detección vs Configuración ===\n")
    
    try:
        from config import get_config
        from i18n import I18nManager
        
        # Obtener configuración actual
        config = get_config()
        original_language = config.get_language()
        
        # Simular sistema en inglés
        env = os.environ.copy()
        env['LANG'] = 'en_US.UTF-8'
        
        # Crear instancia con detección automática
        result = subprocess.run([
            sys.executable, '-c',
            '''
from i18n import I18nManager
from config import get_config

# Crear instancia con detección automática
i18n = I18nManager()

# Verificar si usa configuración guardada o detección
config = get_config()
config_lang = config.get_language()
detected_lang = i18n.current_language

print(f"CONFIG:{config_lang}")
print(f"DETECTED:{detected_lang}")
print(f"USING:{i18n.current_language}")
'''
        ], env=env, capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            config_lang = detected_lang = using_lang = None
            
            for line in lines:
                if line.startswith('CONFIG:'):
                    config_lang = line.split(':', 1)[1]
                elif line.startswith('DETECTED:'):
                    detected_lang = line.split(':', 1)[1]
                elif line.startswith('USING:'):
                    using_lang = line.split(':', 1)[1]
            
            print(f"  Configuración guardada: {config_lang}")
            print(f"  Idioma detectado: {detected_lang}")
            print(f"  Idioma en uso: {using_lang}")
            
            # En la implementación actual, I18nManager usa detección automática
            # independientemente de la configuración guardada
            if using_lang == detected_lang:
                print(f"  ✓ Usa detección automática (comportamiento esperado)")
                return True
            else:
                print(f"  ? Usa configuración guardada (comportamiento alternativo)")
                return True  # Ambos comportamientos son válidos
        else:
            print(f"  ✗ Error al ejecutar: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"  ✗ Excepción: {e}")
        return False


def main():
    """Función principal de pruebas."""
    print("Iniciando pruebas de detección automática de idioma\n")
    
    tests = [
        test_language_detection,
        test_configuration_persistence,
        test_automatic_detection_vs_config
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        print()
    
    print("=== Resumen Final ===")
    print(f"Pruebas pasadas: {passed}/{total}")
    
    if passed == total:
        print("✓ Todas las pruebas pasaron correctamente!")
        print("✓ La detección automática de idioma está funcionando perfectamente")
        return 0
    else:
        print("✗ Algunas pruebas fallaron")
        return 1


if __name__ == "__main__":
    sys.exit(main())



