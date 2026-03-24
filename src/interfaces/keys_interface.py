#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
keys_interface.py
- Interfaz de visualización y gestión de llaves (PySide6)
- Permite registrar nuevas llaves, asignarles tags RFID (Arduino) y asociarlas a ambientes.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QMessageBox, QLineEdit, QDialog, QFormLayout, QComboBox, QDoubleSpinBox,
    QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation
from PySide6.QtGui import QColor

from src.interfaces.dialog_utils import CleanCloseDialog
from src.utils.db_utils import (
    get_all_keys_with_details,
    register_new_key,
    update_key_details,
    update_key_rfid_tag,
    get_unassigned_environments,
    assign_environment_to_key
)
from src.core.arduino_controller import ArduinoController

# Colores globales (similares a interfaces modernas)
PRIMARY    = "#2563EB"
BG         = "#F9FAFB"
WHITE      = "#ffffff"
TEXT_DARK  = "#1F2937"
TEXT_GRAY  = "#6B7280"
BORDER     = "#E5E7EB"
GREEN      = "#16A34A"
RED        = "#DC2626"
ORANGE     = "#D97706"

class KeysInterface:
    def __init__(self, parent):
        self.parent = parent
        self._all_keys = []
        self._table = None
        self.win = None
        
    def show(self):
        try:
            # Ventana
            self.win = CleanCloseDialog(self.parent)
            self.win.setWindowTitle("Gestión de Llaves")
            self.win.setModal(False)
            self.win.showMaximized()
            self.win.setStyleSheet(f"background-color: {BG};")
            
            root = QVBoxLayout(self.win)
            root.setContentsMargins(0, 0, 0, 0)
            root.setSpacing(0)

            # Header
            header = QWidget()
            header.setFixedHeight(60)
            header.setStyleSheet(f"background-color: {WHITE}; border-bottom: 1px solid {BORDER};")
            h_lay = QHBoxLayout(header)
            h_lay.setContentsMargins(24, 0, 24, 0)
            h_lay.setSpacing(16)

            title_lbl = QLabel("🔑  Gestión de Llaves")
            title_lbl.setStyleSheet(
                f"color: {TEXT_DARK}; font-size: 20px; font-weight: 700; "
                f"font-family: 'Segoe UI', Arial, sans-serif; border: none;"
            )
            h_lay.addWidget(title_lbl)
            h_lay.addStretch()

            back_btn = QPushButton("← Volver")
            back_btn.setCursor(Qt.PointingHandCursor)
            back_btn.setFixedHeight(38)
            back_btn.setStyleSheet(
                f"background-color: #F3F4F6; color: {TEXT_DARK}; border: none; "
                f"border-radius: 8px; padding: 0 16px; font-size: 14px; font-weight: 600;"
            )
            back_btn.clicked.connect(self.win.close)
            h_lay.addWidget(back_btn)
            root.addWidget(header)

            # Body
            body = QWidget()
            body.setStyleSheet(f"background-color: {BG};")
            b_lay = QVBoxLayout(body)
            b_lay.setContentsMargins(40, 32, 40, 32)
            b_lay.setSpacing(20)

            # Título y botón superior
            top_row = QWidget()
            t_row_lay = QHBoxLayout(top_row)
            t_row_lay.setContentsMargins(0, 0, 0, 0)
            
            main_title = QLabel("Inventario de Llaves")
            main_title.setStyleSheet(
                f"color: {TEXT_DARK}; font-size: 28px; font-weight: 800; "
                f"font-family: 'Segoe UI', Arial, sans-serif;"
            )
            t_row_lay.addWidget(main_title)
            t_row_lay.addStretch()
            
            new_btn = QPushButton("➕ Registrar Nueva Llave")
            new_btn.setCursor(Qt.PointingHandCursor)
            new_btn.setFixedHeight(40)
            new_btn.setStyleSheet(
                f"background-color: {GREEN}; color: {WHITE}; border: none; "
                f"border-radius: 8px; padding: 0 20px; font-size: 14px; font-weight: 700;"
            )
            new_btn.clicked.connect(self._show_register_modal)
            t_row_lay.addWidget(new_btn)
            
            b_lay.addWidget(top_row)
            
            search = QLineEdit()
            search.setPlaceholderText("🔍  Buscar llave por nombre, código o ambiente...")
            search.setFixedHeight(44)
            search.setStyleSheet(f"""
                QLineEdit {{
                    background-color: {WHITE};
                    border: 1.5px solid {BORDER};
                    border-radius: 10px;
                    padding: 0px 16px;
                    font-size: 15px;
                    color: {TEXT_DARK};
                    font-family: 'Segoe UI', Arial, sans-serif;
                }}
                QLineEdit:focus {{
                    border: 1.5px solid {PRIMARY};
                }}
            """)
            search.textChanged.connect(self._filter_table)
            self.search_input = search
            b_lay.addWidget(search)
            
            # Tabla
            self._table = QTableWidget()
            self._table.setColumnCount(7)
            self._table.setHorizontalHeaderLabels([
                "ID", "Nombre", "Código RFID", "Ángulo (grados)", "Estado", "Ambiente Asignado", "Acciones"
            ])
            self._table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
            self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
            self._table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)
            self._table.verticalHeader().setVisible(False)
            self._table.verticalHeader().setDefaultSectionSize(55) # Altura de fila más grande
            self._table.setAlternatingRowColors(True)
            self._table.setSelectionBehavior(QTableWidget.SelectRows)
            self._table.setEditTriggers(QTableWidget.NoEditTriggers)
            self._table.setShowGrid(False) # Quitar grid lines para look más limpio
            self._table.setFocusPolicy(Qt.NoFocus)
            self._table.setStyleSheet(f"""
                QTableWidget {{
                    background-color: {WHITE};
                    border: none;
                    border-radius: 8px;
                    font-size: 14px;
                    font-family: 'Segoe UI', Arial, sans-serif;
                    alternate-background-color: #F8FAFC;
                }}
                QHeaderView::section {{
                    background-color: {WHITE};
                    color: {TEXT_GRAY};
                    font-weight: 700;
                    font-size: 13px;
                    border: none;
                    border-bottom: 2px solid {BORDER};
                    padding: 12px 16px;
                    text-align: left;
                }}
                QTableWidget::item {{
                    padding: 4px 16px;
                    color: {TEXT_DARK};
                    border: none;
                    border-bottom: 1px solid #F1F5F9;
                }}
                QTableWidget::item:selected {{
                    background-color: #EFF6FF;
                    color: {PRIMARY};
                }}
            """)
            b_lay.addWidget(self._table, 1)

            root.addWidget(body, 1)

            self._load_data()
            self.win.showMaximized()

        except Exception as e:
            print(f"❌ Error mostrando interfaz de llaves: {e}")
            import traceback
            traceback.print_exc()
            self._show_toast("Error", f"Error iniciando llaves:\n{e}", "error")

    def _load_data(self):
        """Carga los datos de las llaves en la tabla."""
        self._all_keys = get_all_keys_with_details()
        self._filter_table(self.search_input.text())

    def _filter_table(self, query: str):
        """Filtra y renderiza la tabla."""
        query = query.strip().lower()
        filtered = []
        for row in self._all_keys:
            if (query in str(row.get('nombre_llave', '')).lower() or
                query in str(row.get('tag_code', '')).lower() or
                query in str(row.get('ambiente_nombre', '')).lower()):
                filtered.append(row)
        
        self._table.setRowCount(0)
        self._table.setRowCount(len(filtered))
        
        for i, row in enumerate(filtered):
            key_id = row.get('id', '')
            label = row.get('nombre_llave', '')
            tag = row.get('tag_code') or 'Sin asignar'
            angle = row.get('angulo', '')
            status = row.get('status', '')
            ambiente = row.get('ambiente_nombre') or 'Sin asignar'
            
            cells = [str(key_id), str(label), str(tag), str(angle), str(status), str(ambiente)]
            
            for j, val in enumerate(cells):
                item = QTableWidgetItem(val)
                item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
                if j == 4: # Color estado
                    if val.upper() in ('AVAILABLE', 'OK'):
                        item.setForeground(QColor(GREEN))
                    elif 'BUSY' in val.upper() or 'DISPENSED' in val.upper() or 'IN_USE' in val.upper():
                        item.setForeground(QColor(ORANGE))
                    else:
                        item.setForeground(QColor(RED))
                        
                self._table.setItem(i, j, item)
            
            # --- Celda de acciones ---
            actions_widget = QWidget()
            actions_widget.setMinimumWidth(380) # Obliga a la celda entera a tener espacio para los 3
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(8, 4, 8, 4)
            actions_layout.setSpacing(8)
            
            # Botón: Editar
            btn_edit = QPushButton("✏️ Editar")
            btn_edit.setCursor(Qt.PointingHandCursor)
            btn_edit.setFixedHeight(30)
            btn_edit.setStyleSheet("""
                QPushButton {
                    background-color: transparent; color: #4B5563; 
                    border: 1px solid #D1D5DB; border-radius: 15px; 
                    padding: 0 12px; font-weight: 600; font-size: 13px;
                }
                QPushButton:hover { background-color: #F3F4F6; color: #111827; }
            """)
            btn_edit.clicked.connect(lambda checked=False, r=row: self._show_edit_modal(r))
            
            # Botón: Asignar / Cambiar ambiente
            env_txt = "🚪 Cambiar" if ambiente != 'Sin asignar' else "🚪 Asignar"
            btn_env = QPushButton(env_txt)
            btn_env.setCursor(Qt.PointingHandCursor)
            btn_env.setFixedHeight(30)
            btn_env.setStyleSheet("""
                QPushButton {
                    background-color: transparent; color: #2563EB; 
                    border: 1px solid #BFDBFE; border-radius: 15px; 
                    padding: 0 12px; font-weight: 600; font-size: 13px;
                }
                QPushButton:hover { background-color: #EFF6FF; border-color: #60A5FA; }
            """)
            btn_env.clicked.connect(lambda checked=False, r=row: self._show_environment_modal(r))
            
            # Botón: Registrar / Actualizar Tag
            tag_txt = "🏷️ Actualizar" if tag != 'Sin asignar' else "🏷️ Registrar"
            tag_border = "#FDE68A" if tag != 'Sin asignar' else "#A7F3D0"
            tag_text_color = "#D97706" if tag != 'Sin asignar' else "#059669"
            tag_hover_bg = "#FEF3C7" if tag != 'Sin asignar' else "#D1FAE5"
            tag_hover_bd = "#F59E0B" if tag != 'Sin asignar' else "#10B981"
            
            btn_tag = QPushButton(tag_txt)
            btn_tag.setCursor(Qt.PointingHandCursor)
            btn_tag.setFixedHeight(30)
            btn_tag.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent; color: {tag_text_color}; 
                    border: 1px solid {tag_border}; border-radius: 15px; 
                    padding: 0 12px; font-weight: 600; font-size: 13px;
                }}
                QPushButton:hover {{ background-color: {tag_hover_bg}; border-color: {tag_hover_bd}; }}
            """)
            btn_tag.clicked.connect(lambda checked=False, r=row: self._start_rfid_registration(r))
            
            actions_layout.addWidget(btn_edit)
            actions_layout.addWidget(btn_env)
            actions_layout.addWidget(btn_tag)
            actions_layout.addStretch()
            
            self._table.setCellWidget(i, 6, actions_widget)


    def _create_overlay(self):
        """Crea un fondo oscuro superpuesto para difuminar la vista trasera."""
        overlay = QWidget(self.win)
        overlay.setStyleSheet("background-color: rgba(0, 0, 0, 0.45);") # Fondo negro semitransparente
        overlay.resize(self.win.size())
        overlay.show()
        return overlay

    def _show_toast(self, title, message, toast_type="success"):
        """Muestra una alerta flotante temporal profesional estilo SweetAlert2."""
        toast = QDialog(self.win)
        toast.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        toast.setAttribute(Qt.WA_TranslucentBackground)
        
        # Colors & Icons for SweetAlert2 style
        styles = {
            "success": ("#A5DC86", "#f8fff4", "✓"),
            "error": ("#F27474", "#fff6f6", "✕"),
            "warning": ("#F8BB86", "#fffcf5", "!"),
            "info": ("#3FC3EE", "#f4fcff", "i")
        }
        icon_color, bg_color, icon_char = styles.get(toast_type, styles["success"])
        
        container = QFrame(toast)
        container.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 16px;
                border: 1px solid #E5E7EB;
            }}
        """)
        shadow = QGraphicsDropShadowEffect(toast)
        shadow.setBlurRadius(30)
        shadow.setColor(QColor(0, 0, 0, 60))
        shadow.setOffset(0, 10)
        container.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(toast)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.addWidget(container)
        
        inner = QVBoxLayout(container)
        inner.setContentsMargins(35, 30, 35, 30)
        inner.setSpacing(15)
        inner.setAlignment(Qt.AlignCenter)
        
        # Icon Circle
        icon_circle = QLabel(icon_char)
        icon_circle.setFixedSize(70, 70)
        icon_circle.setAlignment(Qt.AlignCenter)
        icon_circle.setStyleSheet(f"""
            QLabel {{
                background-color: {bg_color};
                color: {icon_color};
                border: 4px solid {icon_color};
                border-radius: 35px;
                font-size: 35px;
                font-weight: bold;
                font-family: Arial, sans-serif;
            }}
        """)
        
        icon_lay = QHBoxLayout()
        icon_lay.addStretch()
        icon_lay.addWidget(icon_circle)
        icon_lay.addStretch()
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
        
        # Posicionar en el centro de la pantalla
        toast.adjustSize()
        geo = self.win.geometry()
        toast.move(
            geo.x() + (geo.width() - toast.width()) // 2,
            geo.y() + (geo.height() - toast.height()) // 2
        )
            
        toast.show()
        
        toast.setWindowOpacity(0.0)
        anim = QPropertyAnimation(toast, b"windowOpacity")
        anim.setDuration(300)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.start()
        
        setattr(toast, "anim_in", anim)
        
        def fade_out():
            anim2 = QPropertyAnimation(toast, b"windowOpacity")
            anim2.setDuration(300)
            anim2.setStartValue(1.0)
            anim2.setEndValue(0.0)
            anim2.finished.connect(toast.accept)
            anim2.start()
            setattr(toast, "anim_out", anim2)
            
        QTimer.singleShot(2800, fade_out)

    def _show_register_modal(self):
        """Modal para registrar una llave nueva con ángulo en wheel_slots."""
        overlay = self._create_overlay()
        
        dlg = QDialog(self.win)
        dlg.setWindowTitle("Registrar Nueva Llave")
        dlg.setFixedSize(450, 360)
        
        # Eliminamos el borde de OS por defecto para un look más moderno
        dlg.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        dlg.setAttribute(Qt.WA_TranslucentBackground)

        # Contenedor principal con sombra y bordes redondeados
        container = QFrame(dlg)
        container.setStyleSheet(f"""
            QFrame {{
                background-color: {WHITE};
                border-radius: 12px;
                border: 1px solid {BORDER};
            }}
            QLabel {{ font-family: 'Segoe UI', Arial, sans-serif; color: {TEXT_DARK}; font-size: 14px; }}
            QLineEdit, QDoubleSpinBox, QComboBox {{
                padding: 10px 14px;
                border: 1.5px solid #E5E7EB;
                border-radius: 8px;
                font-size: 14px;
                background-color: #F8FAFC;
                color: #1F2937;
            }}
            QLineEdit:focus, QDoubleSpinBox:focus, QComboBox:focus {{
                border: 1.5px solid #2563EB;
                background-color: #ffffff;
            }}
            QComboBox::drop-down {{ border: none; }}
            QListView {{
                background-color: #ffffff;
                color: #1F2937;
                selection-background-color: #EFF6FF;
                selection-color: #2563EB;
                border: 1px solid #E5E7EB;
                border-radius: 4px;
                outline: none;
            }}
            QListView::item {{
                padding: 10px 14px;
                min-height: 30px;
                color: #1F2937;
            }}
            QListView::item:hover {{
                background-color: #F8FAFC;
            }}
        """)
        container.setFixedSize(450, 360)
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)
        
        # Header del modal
        header_lay = QHBoxLayout()
        title = QLabel("Registrar Nueva Llave")
        title.setStyleSheet("font-size: 22px; font-weight: 800; color: #111827; border: none;")
        header_lay.addWidget(title)
        header_lay.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setFixedSize(32, 32)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; font-size: 16px; font-weight: bold; color: #9CA3AF; }
            QPushButton:hover { color: #EF4444; }
        """)
        close_btn.clicked.connect(dlg.reject)
        header_lay.addWidget(close_btn)
        
        layout.addLayout(header_lay)
        
        # Formulario
        form = QFormLayout()
        form.setSpacing(16)
        form.setVerticalSpacing(16)
        
        lbl_nombre = QLabel("Nombre de Llave:")
        lbl_nombre.setStyleSheet("font-weight: 600; border: none;")
        input_label = QLineEdit()
        input_label.setPlaceholderText("Ej: Llave Aula 101")
        
        lbl_tag = QLabel("Código Tag RFID:")
        lbl_tag.setStyleSheet("font-weight: 600; border: none;")
        input_tag = QLineEdit()
        input_tag.setPlaceholderText("Dejar vacío si se registra después")
        
        lbl_angle = QLabel("Ángulo dispensador:")
        lbl_angle.setStyleSheet("font-weight: 600; border: none;")
        input_angle = QComboBox()
        
        VALID_ANGLES = [
            20.77, 34.62, 48.46, 62.31, 76.15, 90.0, 103.85, 117.69, 131.54, 145.38,
            159.23, 173.08, 186.92, 200.77, 214.62, 228.46, 242.31, 256.15, 270.0,
            283.85, 297.69, 311.54, 325.38, 339.23, 353.08
        ]
        
        occupied_angles = []
        for row in self._all_keys:
            ang = row.get('angulo')
            if ang is not None and ang != '' and ang != 'None':
                try:
                    occupied_angles.append(float(ang))
                except:
                    pass
        
        available_angles = [a for a in VALID_ANGLES if not any(abs(a - occ) < 0.1 for occ in occupied_angles)]
        
        if not available_angles:
            input_angle.addItem("No hay ángulos disponibles", None)
            input_angle.setEnabled(False)
        else:
            for a in available_angles:
                input_angle.addItem(f"{a} °", a)
        
        form.addRow(lbl_nombre, input_label)
        form.addRow(lbl_tag, input_tag)
        form.addRow(lbl_angle, input_angle)
        
        layout.addLayout(form)
        layout.addStretch()
        
        # Botones inferiores
        btn_box = QHBoxLayout()
        btn_box.setSpacing(12)
        btn_box.addStretch()
        
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setFixedHeight(40)
        btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: {WHITE}; color: {TEXT_DARK}; 
                border: 1px solid {BORDER}; border-radius: 8px; 
                padding: 0 20px; font-size: 14px; font-weight: 600;
            }}
            QPushButton:hover {{ background-color: #F3F4F6; }}
        """)
        btn_cancel.clicked.connect(dlg.reject)
        
        btn_save = QPushButton("Guardar Llave")
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setFixedHeight(40)
        btn_save.setStyleSheet(f"""
            QPushButton {{
                background-color: {PRIMARY}; color: {WHITE}; 
                border: none; border-radius: 8px; 
                padding: 0 24px; font-size: 14px; font-weight: 700;
            }}
            QPushButton:hover {{ background-color: #1D4ED8; }}
        """)
        
        def save():
            label = input_label.text().strip()
            tag = input_tag.text().strip()
            angle = input_angle.currentData()
            if not label:
                self._show_toast("Atención", "El nombre de la llave es requerido.", "warning")
                return
            if angle is None:
                self._show_toast("Atención", "Debe seleccionar un ángulo válido.", "warning")
                return
            
            if register_new_key(label, tag, angle):
                self._show_toast("Éxito", "Llave registrada y asignada correctamente.", "success")
                self._load_data()
                dlg.accept()
            else:
                self._show_toast("Error", "No se pudo registrar la llave.", "error")
                
        btn_save.clicked.connect(save)
        
        btn_box.addWidget(btn_cancel)
        btn_box.addWidget(btn_save)
        layout.addLayout(btn_box)
        
        dlg.finished.connect(lambda: overlay.deleteLater())
        dlg.exec()

    def _show_edit_modal(self, key_row):
        """Modal para editar una llave existente (Nombre, Tag, Ángulo)."""
        overlay = self._create_overlay()
        
        dlg = QDialog(self.win)
        dlg.setWindowTitle("Editar Llave")
        dlg.setFixedSize(450, 360)
        
        dlg.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        dlg.setAttribute(Qt.WA_TranslucentBackground)

        container = QFrame(dlg)
        container.setStyleSheet(f"""
            QFrame {{
                background-color: {WHITE}; border-radius: 12px; border: 1px solid {BORDER};
            }}
            QLabel {{ font-family: 'Segoe UI', Arial, sans-serif; color: {TEXT_DARK}; font-size: 14px; }}
            QLineEdit, QDoubleSpinBox, QComboBox {{
                padding: 10px 14px; border: 1.5px solid #E5E7EB; border-radius: 8px;
                font-size: 14px; background-color: #F8FAFC; color: #1F2937;
            }}
            QLineEdit:focus, QDoubleSpinBox:focus, QComboBox:focus {{
                border: 1.5px solid #2563EB; background-color: #ffffff;
            }}
            QComboBox::drop-down {{ border: none; }}
            QListView {{
                background-color: #ffffff; color: #1F2937;
                selection-background-color: #EFF6FF; selection-color: #2563EB;
                border: 1px solid #E5E7EB; border-radius: 4px; outline: none;
            }}
            QListView::item {{ padding: 10px 14px; min-height: 30px; color: #1F2937; }}
            QListView::item:hover {{ background-color: #F8FAFC; }}
        """)
        container.setFixedSize(450, 360)
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)
        
        # Header del modal
        header_lay = QHBoxLayout()
        title = QLabel("Editar Llave")
        title.setStyleSheet("font-size: 22px; font-weight: 800; color: #111827; border: none;")
        header_lay.addWidget(title)
        header_lay.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setFixedSize(32, 32)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; font-size: 16px; font-weight: bold; color: #9CA3AF; }
            QPushButton:hover { color: #EF4444; }
        """)
        close_btn.clicked.connect(dlg.reject)
        header_lay.addWidget(close_btn)
        
        layout.addLayout(header_lay)
        
        # Formulario pre-llenado
        form = QFormLayout()
        form.setSpacing(16)
        
        lbl_nombre = QLabel("Nombre:")
        lbl_nombre.setStyleSheet("font-weight: 600; border: none;")
        input_label = QLineEdit(str(key_row.get('nombre_llave', '')))
        
        lbl_tag = QLabel("Tag RFID:")
        lbl_tag.setStyleSheet("font-weight: 600; border: none;")
        current_tag = key_row.get('tag_code')
        input_tag = QLineEdit(str(current_tag) if current_tag else "")
        
        lbl_angle = QLabel("Ángulo:")
        lbl_angle.setStyleSheet("font-weight: 600; border: none;")
        input_angle = QComboBox()
        
        current_raw_angle = key_row.get('angulo')
        current_float_angle = None
        if current_raw_angle is not None and current_raw_angle != 'None' and current_raw_angle != '':
            try:
                current_float_angle = float(current_raw_angle)
            except:
                pass

        VALID_ANGLES = [
            20.77, 34.62, 48.46, 62.31, 76.15, 90.0, 103.85, 117.69, 131.54, 145.38,
            159.23, 173.08, 186.92, 200.77, 214.62, 228.46, 242.31, 256.15, 270.0,
            283.85, 297.69, 311.54, 325.38, 339.23, 353.08
        ]
        
        occupied_angles = []
        for row in self._all_keys:
            if row.get('id') == key_row.get('id'):
                continue
            ang = row.get('angulo')
            if ang is not None and ang != '' and ang != 'None':
                try:
                    occupied_angles.append(float(ang))
                except:
                    pass
        
        available_angles = [a for a in VALID_ANGLES if not any(abs(a - occ) < 0.1 for occ in occupied_angles)]
        
        if current_float_angle is not None and not any(abs(current_float_angle - a) < 0.1 for a in available_angles):
            available_angles.append(current_float_angle)
            available_angles.sort()
            
        if not available_angles:
            input_angle.addItem("No hay ángulos disponibles", None)
            input_angle.setEnabled(False)
        else:
            for a in available_angles:
                input_angle.addItem(f"{a} °", a)
                
        if current_float_angle is not None:
            for i in range(input_angle.count()):
                val = input_angle.itemData(i)
                if val is not None and abs(val - current_float_angle) < 0.1:
                    input_angle.setCurrentIndex(i)
                    break
                
        form.addRow(lbl_nombre, input_label)
        form.addRow(lbl_tag, input_tag)
        form.addRow(lbl_angle, input_angle)
        
        layout.addLayout(form)
        layout.addStretch()
        
        btn_box = QHBoxLayout()
        btn_box.setSpacing(12)
        btn_box.addStretch()
        
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setFixedHeight(40)
        btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: {WHITE}; color: {TEXT_DARK}; border: 1px solid {BORDER}; border-radius: 8px; padding: 0 20px; font-weight: 600;
            }}
            QPushButton:hover {{ background-color: #F3F4F6; }}
        """)
        btn_cancel.clicked.connect(dlg.reject)
        
        btn_save = QPushButton("Actualizar")
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setFixedHeight(40)
        btn_save.setStyleSheet(f"""
            QPushButton {{
                background-color: {PRIMARY}; color: {WHITE}; border: none; border-radius: 8px; padding: 0 24px; font-weight: 700;
            }}
            QPushButton:hover {{ background-color: #1D4ED8; }}
        """)
        
        def save():
            new_lbl = input_label.text().strip()
            new_tag = input_tag.text().strip()
            new_ang = input_angle.currentData()
            if not new_lbl:
                self._show_toast("Atención", "El nombre no puede estar vacío.", "warning")
                return
            if new_ang is None:
                self._show_toast("Atención", "Debe seleccionar un ángulo válido.", "warning")
                return
            
            if update_key_details(key_row['id'], new_lbl, new_tag, new_ang):
                self._show_toast("Éxito", "Detalles actualizados correctamente.", "success")
                self._load_data()
                dlg.accept()
            else:
                self._show_toast("Error", "Fallo al actualizar los detalles.", "error")
                
        btn_save.clicked.connect(save)
        
        btn_box.addWidget(btn_cancel)
        btn_box.addWidget(btn_save)
        layout.addLayout(btn_box)
        
        dlg.finished.connect(lambda: overlay.deleteLater())
        dlg.exec()

    def _show_environment_modal(self, key_row):
        """Modal para asignar/cambiar ambiente de una llave."""
        envs = get_unassigned_environments()
        if not envs:
            self._show_toast("Información", "No hay ambientes (Aulas/Laboratorios) disponibles.", "info")
            return
            
        overlay = self._create_overlay()
        
        dlg = QDialog(self.win)
        dlg.setWindowTitle("Asignar Ambiente")
        dlg.setFixedSize(450, 240)
        
        dlg.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        dlg.setAttribute(Qt.WA_TranslucentBackground)

        container = QFrame(dlg)
        container.setStyleSheet(f"""
            QFrame {{
                background-color: {WHITE}; border-radius: 12px; border: 1px solid {BORDER};
            }}
            QLabel {{ font-family: 'Segoe UI', Arial, sans-serif; color: {TEXT_DARK}; font-size: 14px; }}
            QComboBox {{
                padding: 10px 14px; border: 1.5px solid {BORDER}; border-radius: 8px;
                font-size: 14px; background-color: #F8FAFC; color: {TEXT_DARK};
            }}
            QComboBox:focus {{ border: 1.5px solid {PRIMARY}; background-color: {WHITE}; }}
            QComboBox::drop-down {{ border: none; }}
            QListView {{
                background-color: {WHITE};
                color: {TEXT_DARK};
                selection-background-color: #EFF6FF;
                selection-color: {PRIMARY};
                border: 1px solid {BORDER};
                border-radius: 4px;
                outline: none;
            }}
            QListView::item {{
                padding: 10px 14px;
                min-height: 30px;
                color: {TEXT_DARK};
            }}
            QListView::item:hover {{
                background-color: #F8FAFC;
            }}
        """)
        container.setFixedSize(450, 240)
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)
        
        # Header
        header_lay = QHBoxLayout()
        title = QLabel(f"Asignar ambiente a: {key_row.get('nombre_llave')}")
        title.setStyleSheet("font-size: 18px; font-weight: 800; color: #111827; border: none;")
        header_lay.addWidget(title)
        header_lay.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setFixedSize(32, 32)
        close_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; font-size: 16px; font-weight: bold; color: #9CA3AF; }
            QPushButton:hover { color: #EF4444; }
        """)
        close_btn.clicked.connect(dlg.reject)
        header_lay.addWidget(close_btn)
        
        layout.addLayout(header_lay)
        
        combo = QComboBox()
        for e in envs:
            combo.addItem(f"{e['name']} ({e['clase']})", e['id'])
            
        layout.addWidget(combo)
        layout.addStretch()
        
        btn_box = QHBoxLayout()
        btn_box.setSpacing(12)
        btn_box.addStretch()
        
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setFixedHeight(40)
        btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: {WHITE}; color: {TEXT_DARK}; 
                border: 1px solid {BORDER}; border-radius: 8px; 
                padding: 0 20px; font-size: 14px; font-weight: 600;
            }}
            QPushButton:hover {{ background-color: #F3F4F6; }}
        """)
        btn_cancel.clicked.connect(dlg.reject)
        
        btn_save = QPushButton("Guardar Asignación")
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.setFixedHeight(40)
        btn_save.setStyleSheet(f"""
            QPushButton {{
                background-color: {PRIMARY}; color: {WHITE}; 
                border: none; border-radius: 8px; 
                padding: 0 24px; font-size: 14px; font-weight: 700;
            }}
            QPushButton:hover {{ background-color: #1D4ED8; }}
        """)
        
        def save():
            env_id = combo.currentData()
            if not env_id:
                return
                
            if assign_environment_to_key(key_row['id'], env_id):
                self._show_toast("Éxito", "Ambiente asignado correctamente a la llave.", "success")
                self._load_data()
                dlg.accept()
            else:
                self._show_toast("Error", "Fallo al asignar el ambiente.", "error")
                
        btn_save.clicked.connect(save)
        
        btn_box.addWidget(btn_cancel)
        btn_box.addWidget(btn_save)
        layout.addLayout(btn_box)
        
        dlg.finished.connect(lambda: overlay.deleteLater())
        dlg.exec()

    def _start_rfid_registration(self, key_row):
        """Abre un modal esperando la lectura RFID desde Arduino."""
        from src.core.arduino_controller import ArduinoController
        
        overlay = self._create_overlay()
        
        dlg = QDialog(self.win)
        dlg.setWindowTitle("Lector RFID")
        dlg.setFixedSize(400, 220)
        
        dlg.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        dlg.setAttribute(Qt.WA_TranslucentBackground)

        container = QFrame(dlg)
        container.setStyleSheet(f"""
            QFrame {{ background-color: {WHITE}; border-radius: 12px; border: 1px solid {BORDER}; }}
            QLabel {{ font-family: 'Segoe UI', Arial, sans-serif; color: {TEXT_DARK}; }}
        """)
        container.setFixedSize(400, 220)
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(16)
        
        title = QLabel(f"Registrando Tag para: {key_row.get('nombre_llave')}")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 16px; font-weight: 800; border: none;")
        layout.addWidget(title)
        
        info = QLabel("🛜 Acerque el llavero RFID al lector del dispensador...\n\nEsperando lectura...")
        info.setAlignment(Qt.AlignCenter)
        info.setStyleSheet("color: #2563EB; font-size: 14px; font-weight: 600; border: none;")
        layout.addWidget(info)
        
        layout.addStretch()
        
        btn_box = QHBoxLayout()
        btn_box.addStretch()
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setFixedHeight(40)
        btn_cancel.setStyleSheet(f"""
            QPushButton {{
                background-color: {WHITE}; color: {TEXT_DARK}; 
                border: 1px solid {BORDER}; border-radius: 8px; 
                padding: 0 20px; font-size: 14px; font-weight: 600;
            }}
            QPushButton:hover {{ background-color: #F3F4F6; }}
        """)
        btn_cancel.clicked.connect(dlg.reject)
        btn_box.addWidget(btn_cancel)
        btn_box.addStretch()
        layout.addLayout(btn_box)

        # Usar el ArduinoController si existe en principal
        is_shared_controller = False
        controller = None
        
        # Buscar el controlador iterando sobre los widgets principales de la app
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app:
            for widget in app.topLevelWidgets():
                if hasattr(widget, 'arduino_controller') and widget.arduino_controller is not None:
                    controller = widget.arduino_controller
                    break

        if controller:
            is_shared_controller = True
            if not controller.connected:
                controller.connect()
        else:
            controller = ArduinoController()
            if not controller.connect():
                overlay.deleteLater()
                self._show_toast("Error", "No se pudo conectar al lector Arduino. Verifique la conexión física.", "error")
                return

        def on_rfid_detected(tag_code):
            try:
                controller.signals.rfid_detected.disconnect(on_rfid_detected)
            except RuntimeError:
                pass # Ignorar si no estaba conectado
            
            if not is_shared_controller:
                controller.disconnect()
                
            if update_key_rfid_tag(key_row['id'], tag_code):
                self._show_toast("Éxito", f"Tag ({tag_code}) registrado correctamente.", "success")
                self._load_data()
                dlg.accept()
            else:
                self._show_toast("Error", "Error guardando el tag en la base de datos.", "error")
                dlg.reject()

        controller.signals.rfid_detected.connect(on_rfid_detected)
        
        def cleanup():
            overlay.deleteLater()
            try:
                controller.signals.rfid_detected.disconnect(on_rfid_detected)
            except RuntimeError:
                pass
            if not is_shared_controller:
                controller.disconnect()
        
        dlg.finished.connect(cleanup)
        dlg.exec()
