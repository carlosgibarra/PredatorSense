# -*- coding: utf-8 -*-
"""
Punto de entrada principal de PredatorSense.
Inicializa la aplicación y configura el tema oscuro.
"""

import os
import sys
from PyQt5 import QtWidgets, QtGui
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPalette, QColor

from ui.main_window import MainWindow
from utils import setup_logging, get_resource_path
from i18n import get_i18n


def setup_dark_theme(app: QtWidgets.QApplication) -> None:
    """
    Configura el tema oscuro para la aplicación.
    
    Args:
        app: Instancia de la aplicación Qt
    """
    app.setStyle('Breeze')
    
    # Configurar paleta de colores oscura
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(53, 53, 53))
    palette.setColor(QPalette.WindowText, Qt.white)
    palette.setColor(QPalette.Base, QColor(25, 25, 25))
    palette.setColor(QPalette.AlternateBase, QColor(53, 53, 53))
    palette.setColor(QPalette.ToolTipBase, Qt.black)
    palette.setColor(QPalette.ToolTipText, Qt.white)
    palette.setColor(QPalette.Text, Qt.white)
    palette.setColor(QPalette.Button, QColor(53, 53, 53))
    palette.setColor(QPalette.ButtonText, Qt.white)
    palette.setColor(QPalette.BrightText, Qt.red)
    palette.setColor(QPalette.Link, QColor(42, 130, 218))
    palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.HighlightedText, Qt.black)
    
    app.setPalette(palette)


def main():
    """Función principal de la aplicación."""
    # Configurar logging
    setup_logging()
    
    # Inicializar internacionalización (detecta automáticamente el idioma del sistema)
    i18n = get_i18n()
    
    # Crear aplicación Qt
    app = QtWidgets.QApplication(sys.argv)
    
    # Configurar aplicación
    app.setApplicationName("Linux PredatorSense")
    app.setApplicationVersion("2.0.0")
    app.setOrganizationName("PredatorSense")
    app.setWindowIcon(QtGui.QIcon(get_resource_path('app_icon.ico')))
    
    # Configurar tema oscuro
    setup_dark_theme(app)
    
    try:
        # Crear ventana principal
        main_window = MainWindow()
        
        # Configurar ventana
        main_window.setFixedSize(main_window.WIDTH, main_window.HEIGHT)
        main_window.setWindowIcon(QtGui.QIcon(get_resource_path('app_icon.ico')))
        
        # Mostrar ventana
        main_window.show()
        
        # Ejecutar aplicación
        exit_code = app.exec_()
        
        # Cerrar recursos
        main_window.shutdown()
        
        return exit_code
        
    except Exception as e:
        print(f"Error fatal: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
