# -*- coding: utf-8 -*-
"""
Módulo de internacionalización para PredatorSense.
Maneja la carga y gestión de idiomas soportados.
"""

import json
import os
import locale
import logging
from typing import Dict, Optional, Any
from utils import get_resource_path


class I18nManager:
    """Gestor de internacionalización para la aplicación."""
    
    # Idiomas soportados
    SUPPORTED_LANGUAGES = {
        'es': 'Español',
        'en': 'English'
    }
    
    # Idioma por defecto
    DEFAULT_LANGUAGE = 'es'
    
    def __init__(self, language: str = None):
        """
        Inicializa el gestor de internacionalización.
        
        Args:
            language: Código del idioma a cargar. Si es None, detecta automáticamente.
        """
        if language is None:
            language = self.detect_system_language()
        
        self._current_language = language
        self._translations: Dict[str, Any] = {}
        self._load_language(self._current_language)
    
    def detect_system_language(self) -> str:
        """
        Detecta el idioma del sistema operativo.
        
        Returns:
            Código del idioma detectado o idioma por defecto si no se encuentra soporte
        """
        try:
            # Intentar obtener el idioma del sistema
            system_locale = locale.getdefaultlocale()[0]
            
            if system_locale:
                # Extraer código de idioma (ej: 'es_ES' -> 'es')
                language_code = system_locale.split('_')[0].lower()
                
                # Verificar si el idioma está soportado
                if language_code in self.SUPPORTED_LANGUAGES:
                    logging.info(f"Idioma del sistema detectado: {language_code} ({self.SUPPORTED_LANGUAGES[language_code]})")
                    return language_code
                
                # Intentar mapear idiomas similares
                mapped_language = self._map_similar_language(language_code)
                if mapped_language:
                    logging.info(f"Idioma mapeado: {language_code} -> {mapped_language}")
                    return mapped_language
            
            # Intentar obtener desde variables de entorno
            env_lang = os.getenv('LANG', '').split('.')[0].split('_')[0].lower()
            if env_lang:
                if env_lang in self.SUPPORTED_LANGUAGES:
                    logging.info(f"Idioma desde variable LANG: {env_lang}")
                    return env_lang
                else:
                    # Intentar mapear
                    mapped_lang = self._map_similar_language(env_lang)
                    if mapped_lang:
                        logging.info(f"Idioma mapeado desde LANG: {env_lang} -> {mapped_lang}")
                        return mapped_lang
            
            # Intentar obtener desde LC_ALL
            lc_all = os.getenv('LC_ALL', '').split('.')[0].split('_')[0].lower()
            if lc_all:
                if lc_all in self.SUPPORTED_LANGUAGES:
                    logging.info(f"Idioma desde LC_ALL: {lc_all}")
                    return lc_all
                else:
                    # Intentar mapear
                    mapped_lang = self._map_similar_language(lc_all)
                    if mapped_lang:
                        logging.info(f"Idioma mapeado desde LC_ALL: {lc_all} -> {mapped_lang}")
                        return mapped_lang
            
            logging.warning(f"No se pudo detectar idioma soportado. Sistema reporta: {system_locale}")
            return self.DEFAULT_LANGUAGE
            
        except Exception as e:
            logging.error(f"Error al detectar idioma del sistema: {e}")
            return self.DEFAULT_LANGUAGE
    
    def _map_similar_language(self, language_code: str) -> Optional[str]:
        """
        Mapea idiomas similares a idiomas soportados.
        
        Args:
            language_code: Código del idioma a mapear
            
        Returns:
            Código del idioma soportado o None si no hay mapeo
        """
        # Mapeo de idiomas similares
        language_mapping = {
            # Variantes de español
            'es': 'es',  # Español estándar
            # Variantes de inglés
            'en': 'en',  # Inglés estándar
            'us': 'en',  # Inglés americano
            'gb': 'en',  # Inglés británico
            'ca': 'en',  # Inglés canadiense
            'au': 'en',  # Inglés australiano
            # Otros idiomas que podrían mapear a inglés
            'de': 'en',  # Alemán -> Inglés (temporal, hasta que se agregue alemán)
            'fr': 'en',  # Francés -> Inglés (temporal, hasta que se agregue francés)
            'it': 'en',  # Italiano -> Inglés (temporal, hasta que se agregue italiano)
            'pt': 'en',  # Portugués -> Inglés (temporal, hasta que se agregue portugués)
        }
        
        return language_mapping.get(language_code)
    
    def _load_language(self, language_code: str) -> None:
        """
        Carga las traducciones desde el archivo JSON correspondiente.
        
        Args:
            language_code: Código del idioma a cargar.
        """
        if language_code not in self.SUPPORTED_LANGUAGES:
            logging.warning(f"Idioma '{language_code}' no soportado, usando '{self.DEFAULT_LANGUAGE}'")
            language_code = self.DEFAULT_LANGUAGE
        
        lang_file = get_resource_path(f'lang/{language_code}.json')
        
        try:
            with open(lang_file, 'r', encoding='utf-8') as f:
                self._translations = json.load(f)
            self._current_language = language_code
            logging.info(f"Idioma cargado: {self.SUPPORTED_LANGUAGES[language_code]}")
        except FileNotFoundError:
            logging.error(f"Archivo de idioma no encontrado: {lang_file}")
            self._load_default_fallback()
        except json.JSONDecodeError as e:
            logging.error(f"Error al parsear archivo de idioma {lang_file}: {e}")
            self._load_default_fallback()
        except Exception as e:
            logging.error(f"Error inesperado al cargar idioma {language_code}: {e}")
            self._load_default_fallback()
    
    def _load_default_fallback(self) -> None:
        """Carga traducciones por defecto en caso de error."""
        self._translations = {
            "app": {"title": "Linux PredatorSense", "window_title": "Predator Sense™"},
            "buttons": {"exit": "Exit", "reset": "Reset", "undervolt": "Undervolt"}
        }
        self._current_language = self.DEFAULT_LANGUAGE
        logging.warning("Usando traducciones por defecto")
    
    def get_text(self, key: str, default: str = None) -> str:
        """
        Obtiene el texto traducido para una clave dada.
        
        Args:
            key: Clave de traducción (ej: 'app.title', 'buttons.exit')
            default: Texto por defecto si no se encuentra la clave
            
        Returns:
            Texto traducido o el valor por defecto
        """
        if default is None:
            default = key  # Usar la clave como fallback
            
        try:
            keys = key.split('.')
            value = self._translations
            
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return default
            
            return str(value) if value is not None else default
            
        except Exception as e:
            logging.warning(f"Error al obtener traducción para '{key}': {e}")
            return default
    
    def change_language(self, language_code: str) -> bool:
        """
        Cambia el idioma actual.
        
        Args:
            language_code: Código del nuevo idioma
            
        Returns:
            True si el cambio fue exitoso, False en caso contrario
        """
        if language_code == self._current_language:
            return True
            
        old_language = self._current_language
        old_translations = self._translations.copy()
        
        try:
            self._load_language(language_code)
            return True
        except Exception as e:
            logging.error(f"Error al cambiar idioma a '{language_code}': {e}")
            self._current_language = old_language
            self._translations = old_translations
            return False
    
    @property
    def current_language(self) -> str:
        """Retorna el código del idioma actual."""
        return self._current_language
    
    @property
    def current_language_name(self) -> str:
        """Retorna el nombre del idioma actual."""
        return self.SUPPORTED_LANGUAGES.get(self._current_language, self._current_language)
    
    @property
    def supported_languages(self) -> Dict[str, str]:
        """Retorna diccionario de idiomas soportados."""
        return self.SUPPORTED_LANGUAGES.copy()
    
    def get_available_languages(self) -> Dict[str, str]:
        """
        Retorna los idiomas disponibles basados en archivos existentes.
        
        Returns:
            Diccionario con códigos de idioma como claves y nombres como valores
        """
        available = {}
        
        for lang_code, lang_name in self.SUPPORTED_LANGUAGES.items():
            lang_file = get_resource_path(f'lang/{lang_code}.json')
            if os.path.exists(lang_file):
                available[lang_code] = lang_name
        
        return available
    
    def get_system_language_info(self) -> Dict[str, str]:
        """
        Obtiene información sobre el idioma del sistema.
        
        Returns:
            Diccionario con información del idioma del sistema
        """
        info = {
            'detected_language': 'unknown',
            'system_locale': 'unknown',
            'env_lang': 'unknown',
            'env_lc_all': 'unknown',
            'final_choice': 'unknown'
        }
        
        try:
            # Información del sistema
            system_locale = locale.getdefaultlocale()[0]
            if system_locale:
                info['system_locale'] = system_locale
                detected = system_locale.split('_')[0].lower()
                info['detected_language'] = detected
            
            # Variables de entorno
            info['env_lang'] = os.getenv('LANG', 'not_set')
            info['env_lc_all'] = os.getenv('LC_ALL', 'not_set')
            
            # Elección final
            info['final_choice'] = self._current_language
            
        except Exception as e:
            info['error'] = str(e)
        
        return info


# Instancia global del gestor de internacionalización
_i18n_manager: Optional[I18nManager] = None


def get_i18n() -> I18nManager:
    """
    Obtiene la instancia global del gestor de internacionalización.
    
    Returns:
        Instancia del I18nManager
    """
    global _i18n_manager
    if _i18n_manager is None:
        _i18n_manager = I18nManager()
    return _i18n_manager


def _(key: str, default: str = None) -> str:
    """
    Función de conveniencia para obtener traducciones.
    
    Args:
        key: Clave de traducción
        default: Texto por defecto
        
    Returns:
        Texto traducido
    """
    return get_i18n().get_text(key, default)


def set_language(language_code: str) -> bool:
    """
    Cambia el idioma global de la aplicación.
    
    Args:
        language_code: Código del nuevo idioma
        
    Returns:
        True si el cambio fue exitoso
    """
    return get_i18n().change_language(language_code)
