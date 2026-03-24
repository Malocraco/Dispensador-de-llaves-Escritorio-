#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dialog_utils.py
- Utilidades para diálogos que se cierran limpiamente
"""

from PySide6.QtWidgets import QDialog, QFrame, QGraphicsDropShadowEffect, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation
from PySide6.QtGui import QIcon, QColor


class CleanCloseDialog(QDialog):
    """QDialog personalizado que se cierra correctamente sin dejar procesos colgados"""
    def __init__(self, parent=None):
        super().__init__()  # Sin padre en Qt para que sea ventana top-level real
        self.parent_window = parent
        
        # Ocultar ventana padre si existe
        if self.parent_window:
            self.parent_window.hide()
            
        # Configurar como ventana principal sin decoraciones especiales
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self._is_closing = False
        
        # Forzar tamaño de pantalla completa
        from PySide6.QtWidgets import QApplication
        if QApplication.primaryScreen():
            self.setGeometry(QApplication.primaryScreen().geometry())
    
    def keyPressEvent(self, event):
        """Maneja eventos de teclado"""
        if event.key() == Qt.Key_Escape:
            print("🚪 Tecla ESC presionada - Cerrando ventana secundaria...")
            event.accept()
            self.close()
        else:
            super().keyPressEvent(event)
    
    def closeEvent(self, event):
        """Maneja el cierre limpio de la ventana"""
        # Evitar cierre recursivo
        if self._is_closing:
            event.accept()
            return
        
        self._is_closing = True
        try:
            print(f"🚪 Cerrando {self.windowTitle()}...")
            # Aceptar el evento de cierre
            event.accept()
            
            # Ocultar inmediatamente esta ventana
            self.hide()
            self.setVisible(False)
            
            # Restaurar la ventana principal si existe el método
            if self.parent_window:
                if hasattr(self.parent_window, 'show_main_window'):
                    try:
                        # Más corto para que sea más rápido
                        QTimer.singleShot(10, lambda: self.parent_window.show_main_window())
                        print("✅ Restaurando pantalla principal...")
                    except Exception as e:
                        print(f"⚠️ Error: {e}")
                elif hasattr(self.parent_window, 'showFullScreen'):
                    try:
                        QTimer.singleShot(10, lambda: self.parent_window.showFullScreen())
                        print("✅ Restaurando ventana anterior...")
                    except Exception as e:
                        print(f"⚠️ Error: {e}")
                else:
                    try:
                        QTimer.singleShot(10, lambda: self.parent_window.show())
                    except Exception as e:
                        pass
        except Exception as e:
            print(f"⚠️ Error cerrando: {e}")
            event.accept()

def show_toast(parent, title, message, toast_type="success"):
    """Muestra una alerta flotante temporal profesional estilo SweetAlert2."""
    toast = QDialog(parent)
    toast.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
    toast.setAttribute(Qt.WA_TranslucentBackground)
    
    styles = {
        "success": ("#A5DC86", "#f8fff4", "✓"),
        "error": ("#F27474", "#fff6f6", "✕"),
        "warning": ("#F8BB86", "#fffcf5", "!"),
        "info": ("#3FC3EE", "#f4fcff", "i")
    }
    icon_color, bg_color, icon_char = styles.get(toast_type, styles["success"])
    
    container = QFrame(toast)
    container.setStyleSheet("QFrame { background-color: white; border-radius: 16px; border: 1px solid #E5E7EB; }")
    shadow = QGraphicsDropShadowEffect(toast)
    shadow.setBlurRadius(30); shadow.setColor(QColor(0, 0, 0, 60)); shadow.setOffset(0, 10)
    container.setGraphicsEffect(shadow)
    
    layout = QVBoxLayout(toast)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.addWidget(container)
    
    inner = QVBoxLayout(container)
    inner.setContentsMargins(35, 30, 35, 30)
    inner.setSpacing(15)
    inner.setAlignment(Qt.AlignCenter)
    
    icon_circle = QLabel(icon_char)
    icon_circle.setFixedSize(70, 70)
    icon_circle.setAlignment(Qt.AlignCenter)
    icon_circle.setStyleSheet(f"QLabel {{ background-color: {bg_color}; color: {icon_color}; border: 4px solid {icon_color}; border-radius: 35px; font-size: 35px; font-weight: bold; font-family: Arial, sans-serif; }}")
    icon_lay = QHBoxLayout(); icon_lay.addStretch(); icon_lay.addWidget(icon_circle); icon_lay.addStretch()
    inner.addLayout(icon_lay)
    
    lbl_title = QLabel(title)
    lbl_title.setAlignment(Qt.AlignCenter)
    lbl_title.setStyleSheet("font-weight: 800; font-size: 24px; color: #545454; border: none; background: transparent;")
    inner.addWidget(lbl_title)
    
    lbl_msg = QLabel(message)
    lbl_msg.setAlignment(Qt.AlignCenter)
    lbl_msg.setWordWrap(True)
    lbl_msg.setStyleSheet("font-size: 15px; color: #545454; border: none; background: transparent; min-width: 280px;")
    inner.addWidget(lbl_msg)
    
    toast.adjustSize()
    geo = parent.geometry() if parent else None
    if geo:
        toast.move(geo.x() + (geo.width() - toast.width()) // 2, geo.y() + (geo.height() - toast.height()) // 2)
        
    toast.show()
    toast.setWindowOpacity(0.0)
    anim = QPropertyAnimation(toast, b"windowOpacity")
    anim.setDuration(300); anim.setStartValue(0.0); anim.setEndValue(1.0); anim.start()
    setattr(toast, "anim_in", anim)
    
    def fade_out():
        anim2 = QPropertyAnimation(toast, b"windowOpacity")
        anim2.setDuration(300); anim2.setStartValue(1.0); anim2.setEndValue(0.0)
        anim2.finished.connect(toast.accept); anim2.start()
        setattr(toast, "anim_out", anim2)
        
    QTimer.singleShot(2800, fade_out)

def show_confirm(parent, title, message, on_confirm_callback, confirm_text="Sí", on_cancel_callback=None):
    """Muestra un modal de confirmación bloqueante estilo SweetAlert2."""
    toast = QDialog(parent)
    toast.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
    toast.setAttribute(Qt.WA_TranslucentBackground)
    
    container = QFrame(toast)
    container.setStyleSheet("QFrame { background-color: white; border-radius: 16px; border: 1px solid #E5E7EB; }")
    shadow = QGraphicsDropShadowEffect(toast)
    shadow.setBlurRadius(30); shadow.setColor(QColor(0, 0, 0, 60)); shadow.setOffset(0, 10)
    container.setGraphicsEffect(shadow)
    
    layout = QVBoxLayout(toast)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.addWidget(container)
    
    inner = QVBoxLayout(container)
    inner.setContentsMargins(35, 30, 35, 30)
    inner.setSpacing(15)
    inner.setAlignment(Qt.AlignCenter)
    
    icon_color, bg_color = "#F8BB86", "#fffcf5"
    icon_circle = QLabel("?")
    icon_circle.setFixedSize(70, 70)
    icon_circle.setAlignment(Qt.AlignCenter)
    icon_circle.setStyleSheet(f"QLabel {{ background-color: {bg_color}; color: {icon_color}; border: 4px solid {icon_color}; border-radius: 35px; font-size: 35px; font-weight: bold; font-family: Arial, sans-serif; }}")
    icon_lay = QHBoxLayout(); icon_lay.addStretch(); icon_lay.addWidget(icon_circle); icon_lay.addStretch()
    inner.addLayout(icon_lay)
    
    lbl_title = QLabel(title)
    lbl_title.setAlignment(Qt.AlignCenter)
    lbl_title.setStyleSheet("font-weight: 800; font-size: 24px; color: #545454; border: none; background: transparent;")
    inner.addWidget(lbl_title)
    
    lbl_msg = QLabel(message)
    lbl_msg.setAlignment(Qt.AlignCenter)
    lbl_msg.setWordWrap(True)
    lbl_msg.setStyleSheet("font-size: 15px; color: #545454; border: none; background: transparent; min-width: 280px;")
    inner.addWidget(lbl_msg)
    
    btn_box = QHBoxLayout()
    btn_box.setSpacing(15)
    
    def do_cancel():
        toast.reject()
        if on_cancel_callback:
            on_cancel_callback()
            
    btn_cancel = QPushButton("Cancelar")
    btn_cancel.setCursor(Qt.PointingHandCursor)
    btn_cancel.setStyleSheet("QPushButton { background-color: #E5E7EB; color: #4B5563; border: none; border-radius: 6px; padding: 10px 20px; font-weight: 600; font-size: 14px;} QPushButton:hover { background-color: #D1D5DB; }")
    btn_cancel.clicked.connect(do_cancel)
    
    btn_confirm = QPushButton(confirm_text)
    btn_confirm.setCursor(Qt.PointingHandCursor)
    btn_confirm.setStyleSheet("QPushButton { background-color: #10B981; color: white; border: none; border-radius: 6px; padding: 10px 20px; font-weight: 600; font-size: 14px;} QPushButton:hover { background-color: #059669; }")
    
    def do_confirm():
        toast.accept()
        on_confirm_callback()
        
    btn_confirm.clicked.connect(do_confirm)
    
    btn_box.addStretch(); btn_box.addWidget(btn_cancel); btn_box.addWidget(btn_confirm); btn_box.addStretch()
    inner.addLayout(btn_box)
    
    toast.adjustSize()
    geo = parent.geometry() if parent else None
    if geo:
        toast.move(geo.x() + (geo.width() - toast.width()) // 2, geo.y() + (geo.height() - toast.height()) // 2)
    toast.exec()

def show_pin_input_dialog(parent, title, message, on_verify_callback):
    """Muestra un modal de ingreso de PIN estilo SweetAlert2."""
    from PySide6.QtWidgets import QLineEdit
    
    dlg = QDialog(parent)
    dlg.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
    dlg.setAttribute(Qt.WA_TranslucentBackground)
    
    container = QFrame(dlg)
    container.setStyleSheet("QFrame { background-color: white; border-radius: 16px; border: 1px solid #E5E7EB; }")
    shadow = QGraphicsDropShadowEffect(dlg)
    shadow.setBlurRadius(30)
    shadow.setColor(QColor(0, 0, 0, 60))
    shadow.setOffset(0, 10)
    container.setGraphicsEffect(shadow)
    
    layout = QVBoxLayout(dlg)
    layout.setContentsMargins(20, 20, 20, 20)
    layout.addWidget(container)
    
    inner = QVBoxLayout(container)
    inner.setContentsMargins(35, 30, 35, 30)
    inner.setSpacing(15)
    inner.setAlignment(Qt.AlignCenter)
    
    icon_color, bg_color = "#ef4444", "#fef2f2"
    icon_circle = QLabel("🚨")
    if "Nuevo" in title or "Cambiar" in title:
        icon_color, bg_color = "#3B82F6", "#EFF6FF"
        icon_circle.setText("🔢")
        
    icon_circle.setFixedSize(70, 70)
    icon_circle.setAlignment(Qt.AlignCenter)
    icon_circle.setStyleSheet(f"QLabel {{ background-color: {bg_color}; color: {icon_color}; border: 4px solid {icon_color}; border-radius: 35px; font-size: 35px; font-weight: bold; font-family: Arial, sans-serif; }}")
    icon_lay = QHBoxLayout(); icon_lay.addStretch(); icon_lay.addWidget(icon_circle); icon_lay.addStretch()
    inner.addLayout(icon_lay)
    
    lbl_title = QLabel(title)
    lbl_title.setAlignment(Qt.AlignCenter)
    lbl_title.setStyleSheet("font-weight: 800; font-size: 24px; color: #545454; border: none; background: transparent;")
    inner.addWidget(lbl_title)
    
    if message:
        lbl_msg = QLabel(message)
        lbl_msg.setAlignment(Qt.AlignCenter)
        lbl_msg.setWordWrap(True)
        lbl_msg.setStyleSheet("font-size: 15px; color: #545454; border: none; background: transparent; min-width: 280px;")
        inner.addWidget(lbl_msg)
        
    pin_input = QLineEdit()
    pin_input.setPlaceholderText("Ingrese PIN de 4 dígitos")
    pin_input.setEchoMode(QLineEdit.Password)
    pin_input.setMaxLength(4)
    pin_input.setStyleSheet("""
        QLineEdit {
            padding: 12px; 
            font-size: 20px; 
            color: #1F2937;
            background-color: #F9FAFB;
            border: 2px solid #E5E7EB; 
            border-radius: 8px;
            letter-spacing: 5px;
        }
        QLineEdit:focus {
            border: 2px solid #3B82F6;
            background-color: #FFFFFF;
        }
    """)
    pin_input.setAlignment(Qt.AlignCenter)
    inner.addWidget(pin_input)
    
    btn_box = QHBoxLayout()
    btn_box.setSpacing(15)
    
    btn_cancel = QPushButton("Cancelar")
    btn_cancel.setCursor(Qt.PointingHandCursor)
    btn_cancel.setStyleSheet("QPushButton { background-color: #E5E7EB; color: #4B5563; border: none; border-radius: 6px; padding: 10px 20px; font-weight: 600; font-size: 14px;} QPushButton:hover { background-color: #D1D5DB; }")
    btn_cancel.clicked.connect(dlg.reject)
    
    confirm_text = "Verificar" if "Emergencia" in title and "Cambiar" not in title else "Guardar"
    btn_color = "#ef4444" if "Emergencia" in title and "Cambiar" not in title else "#3B82F6"
    btn_hover = "#dc2626" if "Emergencia" in title and "Cambiar" not in title else "#2563EB"
    
    btn_confirm = QPushButton(confirm_text)
    btn_confirm.setCursor(Qt.PointingHandCursor)
    btn_confirm.setStyleSheet(f"QPushButton {{ background-color: {btn_color}; color: white; border: none; border-radius: 6px; padding: 10px 20px; font-weight: 600; font-size: 14px;}} QPushButton:hover {{ background-color: {btn_hover}; }}")
    
    def do_confirm():
        pin = pin_input.text().strip()
        on_verify_callback(dlg, pin)
        
    btn_confirm.clicked.connect(do_confirm)
    pin_input.returnPressed.connect(do_confirm)
    
    btn_box.addStretch(); btn_box.addWidget(btn_cancel); btn_box.addWidget(btn_confirm); btn_box.addStretch()
    inner.addLayout(btn_box)
    
    dlg.adjustSize()
    geo = parent.geometry() if parent else None
    if geo:
        dlg.move(geo.x() + (geo.width() - dlg.width()) // 2, geo.y() + (geo.height() - dlg.height()) // 2)
    
    pin_input.setFocus()
    dlg.exec()
