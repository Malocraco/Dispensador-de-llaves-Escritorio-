#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
loading_dialog.py
- Diálogo de carga moderno y reutilizable
"""

from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QWidget, QGraphicsDropShadowEffect
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont

class LoadingDialog(QDialog):
    def __init__(self, parent=None, message="Cargando...", duration_ms=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowTitle("Cargando...")
        self.setModal(True)
        
        # Main container with rounded corners and shadow
        container = QWidget(self)
        container.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
                border-radius: 12px;
                border: 1px solid #e0e0e0;
            }
        """)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)
        
        # Spinner/Icon (Simulated with text for simplicity, or use a gif/movie if available)
        # Using a simple rotating-like emoji or just a clean icon
        self.icon_label = QLabel("⏳", container)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setStyleSheet("font-size: 48px; border: none; background: transparent;")
        layout.addWidget(self.icon_label)
        
        # Message Label
        self.msg_label = QLabel(message, container)
        self.msg_label.setAlignment(Qt.AlignCenter)
        self.msg_label.setStyleSheet("""
            QLabel {
                font-family: 'Segoe UI', sans-serif;
                font-size: 18px;
                color: #333333;
                font-weight: 600;
                border: none; 
                background: transparent;
            }
        """)
        layout.addWidget(self.msg_label)
        
        # Main layout for the dialog to center the container
        main_layout = QVBoxLayout(self)
        main_layout.addWidget(container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Shadow effect
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 60))
        container.setGraphicsEffect(shadow)
        
        # Auto-close timer if duration is specified
        if duration_ms:
            QTimer.singleShot(duration_ms, self.accept)

    def set_message(self, message):
        self.msg_label.setText(message)

    def show_and_wait(self, duration_ms):
        """Shows the dialog and automatically closes it after duration_ms"""
        QTimer.singleShot(duration_ms, self.accept)
        self.exec()
