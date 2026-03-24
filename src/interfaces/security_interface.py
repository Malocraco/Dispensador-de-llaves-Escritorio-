#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
security_interface.py
- Interfaz de seguridad (PySide6)
"""

import os

from src.utils import styles
from src.config.config import *
from src.utils.utils import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QFontMetrics, QFont, QPixmap
from PySide6.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QWidget,
    QMessageBox,
    QPushButton,
    QDialog,
    QScrollArea,
    QFrame,
    QSizePolicy,
    QGridLayout,
    QLineEdit,
)
from src.core.key_manager import KeyManager
from src.core.desktop_alerts import desktop_alert_system
from src.utils.db_utils import get_available_keys, get_environments, assign_key_to_person, get_personal_by_id
from src.interfaces.dialog_utils import CleanCloseDialog

class SecurityInterface:
    def __init__(self, parent, user: dict | None = None):
        self.parent = parent
        self._km = KeyManager()
        try:
            if user and 'id' in user:
                full = get_personal_by_id(int(user['id']))
                if full:
                    self._km.current_user = full
        except Exception:
            pass

    def set_authenticated_user(self, user: dict | None):
        """Actualiza el usuario autenticado para la sesión de seguridad."""
        try:
            if user and 'id' in user:
                full = get_personal_by_id(int(user['id']))
                if full:
                    self._km.current_user = full
        except Exception:
            pass
        
    def show_security_interface(self):
        """Abre directamente el selector de ambientes"""
        try:
            # Ir directamente a la selección de ambientes
            self._open_environment_selector()
            print("✅ Interfaz de seguridad - Selector de ambientes mostrado")
        except Exception as e:
            QMessageBox.critical(self.parent, "Error", f"Error al mostrar la interfaz de seguridad:\n{e}")
            import traceback
            traceback.print_exc()

    def _open_environment_selector(self):
        """Abre el selector de ambientes con el diseño del administrador"""
        from src.utils.db_utils import get_available_environments_with_class
        
        try:
            PRIMARY   = "#136dec"
            BG        = "#f6f7f8"
            TEXT_DARK = "#111418"
            TEXT_GRAY = "#617289"
            BORDER    = "#f0f2f4"
            WHITE     = "#ffffff"

            aulas_data, labs_data = get_available_environments_with_class()
            all_data = aulas_data + labs_data

            # ── Ventana ──────────────────────────────────────────────────────
            dlg = CleanCloseDialog(self.parent)
            dlg.setWindowTitle("Seguridad - Selección de Ambientes")
            dlg.setModal(False)
            dlg.showFullScreen()
            dlg.setStyleSheet(f"background-color: {BG};")

            root_layout = QVBoxLayout(dlg)
            root_layout.setContentsMargins(0, 0, 0, 0)
            root_layout.setSpacing(0)

            # ── Header ───────────────────────────────────────────────────────
            header = QWidget()
            header.setFixedHeight(60)
            header.setStyleSheet(f"background-color: {WHITE}; border-bottom: 1px solid {BORDER};")
            h_lay = QHBoxLayout(header)
            h_lay.setContentsMargins(24, 0, 24, 0)
            h_lay.setSpacing(16)

            lbl_title = QLabel("🛡️  Seguridad - Selección de Ambientes")
            lbl_title.setStyleSheet(
                f"color: {TEXT_DARK}; font-size: 20px; font-weight: 700; "
                f"font-family: 'Segoe UI', Arial, sans-serif;"
            )
            h_lay.addWidget(lbl_title)
            h_lay.addStretch()

            # Botón Cambiar PIN
            pin_btn = QPushButton("Cambiar PIN")
            pin_btn.setFixedHeight(40)
            pin_btn.setCursor(Qt.PointingHandCursor)
            pin_btn.setStyleSheet(
                f"QPushButton {{"
                f"background-color: #ef4444; color: white; border: none; "
                f"border-radius: 8px; padding: 0 16px; font-size: 14px; font-weight: 600;"
                f"}} QPushButton:hover {{ background-color: #dc2626; }}"
            )
            pin_btn.clicked.connect(lambda: self._show_change_pin_modal(dlg))
            h_lay.addWidget(pin_btn)
            
            h_lay.addSpacing(10)

            back_btn = QPushButton("← Volver")
            back_btn.setFixedHeight(40)
            back_btn.setCursor(Qt.PointingHandCursor)
            back_btn.setStyleSheet(
                f"background-color: #F3F4F6; color: {TEXT_DARK}; border: none; "
                f"border-radius: 8px; padding: 0 16px; font-size: 14px; font-weight: 600;"
            )
            back_btn.clicked.connect(dlg.close)
            h_lay.addWidget(back_btn)
            root_layout.addWidget(header)

            # ── Body ─────────────────────────────────────────────────────────
            body = QWidget()
            body.setStyleSheet(f"background-color: {BG};")
            body_lay = QVBoxLayout(body)
            body_lay.setContentsMargins(40, 32, 40, 32)
            body_lay.setSpacing(20)

            # ── Tabs de filtro ────────────────────────────────────────────────
            active_tab = ["todos"]

            TABS = [
                ("todos",       "Todos"),
                ("aula",        "Aulas Convencionales"),
                ("laboratorio", "Laboratorios"),
            ]

            tab_bar = QWidget()
            tab_bar_lay = QHBoxLayout(tab_bar)
            tab_bar_lay.setContentsMargins(0, 0, 0, 0)
            tab_bar_lay.setSpacing(8)
            tab_bar_lay.setAlignment(Qt.AlignLeft)

            def _tab_style(is_active):
                if is_active:
                    return (
                        f"background-color: {PRIMARY}; color: {WHITE}; "
                        f"border: none; border-radius: 8px; "
                        f"padding: 8px 20px; font-size: 14px; font-weight: 700; "
                        f"font-family: 'Segoe UI', Arial, sans-serif;"
                    )
                return (
                    f"background-color: {WHITE}; color: {TEXT_DARK}; "
                    f"border: 1.5px solid {BORDER}; border-radius: 8px; "
                    f"padding: 8px 20px; font-size: 14px; font-weight: 600; "
                    f"font-family: 'Segoe UI', Arial, sans-serif;"
                )

            tab_buttons = {}
            for tab_key, tab_label in TABS:
                btn = QPushButton(tab_label)
                btn.setCursor(Qt.PointingHandCursor)
                btn.setFixedHeight(40)
                btn.setStyleSheet(_tab_style(tab_key == active_tab[0]))
                tab_buttons[tab_key] = btn
                tab_bar_lay.addWidget(btn)

            tab_bar_lay.addStretch()
            body_lay.addWidget(tab_bar)

            # ── Barra de búsqueda ─────────────────────────────────────────────
            search_box = QLineEdit()
            search_box.setPlaceholderText("🔍  Buscar ambiente por nombre...")
            search_box.setFixedHeight(44)
            search_box.setStyleSheet(f"""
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
            body_lay.addWidget(search_box)

            # ── Área de tarjetas ─────────────────────────────────────────────
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("background-color: transparent; border: none;")
            scroll.setFrameShape(QFrame.NoFrame)

            grid_holder = QWidget()
            grid_holder.setStyleSheet("background-color: transparent;")
            grid_lay = QGridLayout(grid_holder)
            grid_lay.setSpacing(16)
            grid_lay.setContentsMargins(4, 4, 4, 4)
            grid_lay.setAlignment(Qt.AlignTop)
            for c in range(4):
                grid_lay.setColumnStretch(c, 1)

            scroll.setWidget(grid_holder)
            body_lay.addWidget(scroll, 1)

            # ── Lógica de renderizado ────────────────────────────────────────
            CLASS_ICON = {"Aula Convencional": "🏫", "Laboratorio": "🔬"}
            CLASS_COLOR = {"Aula Convencional": "#2563EB", "Laboratorio": "#7C3AED"}

            def _clear_grid():
                while grid_lay.count():
                    item = grid_lay.takeAt(0)
                    if item.widget():
                        item.widget().deleteLater()

            def _render(data):
                _clear_grid()
                if not data:
                    empty = QLabel("No se encontraron ambientes")
                    empty.setAlignment(Qt.AlignCenter)
                    empty.setStyleSheet(f"color: {TEXT_GRAY}; font-size: 16px; padding: 40px;")
                    grid_lay.addWidget(empty, 0, 0, 1, 4)
                    return

                COLS = 4
                for idx, amb in enumerate(data):
                    row, col = divmod(idx, COLS)
                    clase = amb.get('clase') or 'Aula Convencional'
                    icon  = CLASS_ICON.get(clase, "📍")
                    color = CLASS_COLOR.get(clase, PRIMARY)

                    card = QFrame()
                    card.setCursor(Qt.PointingHandCursor)
                    card.setMinimumHeight(150)
                    card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                    card.setStyleSheet(f"""
                        QFrame {{
                            background-color: {WHITE};
                            border: 1.5px solid {BORDER};
                            border-radius: 12px;
                        }}
                        QFrame:hover {{
                            border: 1.5px solid {color};
                            background-color: #F0F7FF;
                        }}
                    """)

                    c_lay = QVBoxLayout(card)
                    c_lay.setContentsMargins(20, 18, 20, 18)
                    c_lay.setSpacing(6)
                    c_lay.setAlignment(Qt.AlignCenter)

                    badge = QLabel(f" {icon} {clase} ")
                    badge.setAlignment(Qt.AlignCenter)
                    badge.setStyleSheet(
                        f"background-color: {'#EFF6FF' if clase == 'Aula Convencional' else '#F5F3FF'}; "
                        f"color: {color}; border-radius: 6px; "
                        f"font-size: 11px; font-weight: 700; padding: 3px 8px; border: none;"
                    )
                    c_lay.addWidget(badge)

                    name_lbl = QLabel(amb['name'])
                    name_lbl.setAlignment(Qt.AlignCenter)
                    name_lbl.setWordWrap(True)
                    name_lbl.setStyleSheet(
                        f"color: {TEXT_DARK}; font-size: 17px; font-weight: 700; "
                        f"background: transparent; border: none;"
                    )
                    c_lay.addWidget(name_lbl)

                    if amb.get('description') and str(amb['description']).strip():
                        desc = str(amb['description'])[:60]
                        d_lbl = QLabel(desc + ('…' if len(str(amb['description'])) > 60 else ''))
                        d_lbl.setAlignment(Qt.AlignCenter)
                        d_lbl.setWordWrap(True)
                        d_lbl.setStyleSheet(
                            f"color: {TEXT_GRAY}; font-size: 12px; background: transparent; border: none;"
                        )
                        c_lay.addWidget(d_lbl)

                    # Action on click: use direct assignment alerts
                    card.mousePressEvent = (
                        lambda ev, eid=amb['id'], n=amb['name']:
                        self._select_environment(n, eid) if ev.button() == Qt.LeftButton else None
                    )
                    grid_lay.addWidget(card, row, col)

            _render(all_data)

            # ── Filtrado combinado (tab + búsqueda) ──────────────────────────
            def _apply_filters():
                query = search_box.text().strip().lower()
                tab   = active_tab[0]
                if tab == "aula":
                    base = aulas_data
                elif tab == "laboratorio":
                    base = labs_data
                else:
                    base = all_data
                if query:
                    base = [a for a in base if query in a['name'].lower()]
                _render(base)

            def _on_tab_click(key):
                active_tab[0] = key
                for k, b in tab_buttons.items():
                    b.setStyleSheet(_tab_style(k == key))
                _apply_filters()

            for tab_key, _ in TABS:
                tab_buttons[tab_key].clicked.connect(
                    lambda checked=False, k=tab_key: _on_tab_click(k)
                )

            search_box.textChanged.connect(lambda _: _apply_filters())

            root_layout.addWidget(body, 1)
            dlg.show()
            self._env_window = dlg

        except Exception as e:
            print(f"❌ Error mostrando interfaz de seguridad: {e}")
            import traceback
            traceback.print_exc()
            from src.interfaces.dialog_utils import show_toast
            show_toast(self.parent, "Error", f"Error iniciando vista de seguridad:\\n{e}", "error")
    

    def _show_change_pin_modal(self, parent_window):
        """Muestra el modal para cambiar el PIN de emergencia en seguridad"""
        from src.interfaces.dialog_utils import show_pin_input_dialog, show_toast
        from src.utils.db_utils import update_emergency_pin
        
        def handle_save(dlg, new_pin):
            if not new_pin or len(new_pin) != 4 or not new_pin.isdigit():
                show_toast(self.parent, "Error", "Por favor ingrese un PIN numérico válido de 4 dígitos.", "error")
                return
            
            if not self._km.current_user:
                show_toast(self.parent, "Error", "No hay un usuario autenticado.", "error")
                return
                
            success = update_emergency_pin(self._km.current_user['id'], new_pin)
            if success:
                show_toast(self.parent, "Éxito", "PIN actualizado correctamente.", "success")
                dlg.accept()
            else:
                show_toast(self.parent, "Error", "No se pudo actualizar el PIN.", "error")
        
        show_pin_input_dialog(
            parent=parent_window, 
            title="Cambiar PIN de Seguridad", 
            message="Ingrese su nuevo PIN numérico de 4 dígitos.", 
            on_verify_callback=handle_save
        )

    def _select_environment(self, env_name, ambiente_id=None):
        """Maneja la selección de un ambiente por Seguridad"""
        from src.interfaces.dialog_utils import show_toast, show_confirm
        
        if not ambiente_id:
            show_toast(self.parent, "Atención", "Este ambiente no tiene un ID válido.", "warning")
            return
            
        from src.utils.db_utils import get_key_data_for_environment, assign_key_to_person, get_active_key_assignment_by_key_id
        
        key_data = get_key_data_for_environment(ambiente_id)
        angle = key_data.get('angle_deg', 0.0) if key_data else 0.0
            
        if not key_data:
            show_toast(self.parent, "Atención", f"El ambiente {env_name} no tiene ninguna llave asignada en el sistema.", "warning")
            return
            
        key_id = key_data['id']
        key_code = key_data.get('codigo_llave', 'Sin código')
        slot_id = key_data.get('slot_id')
        
        if not slot_id:
            show_toast(self.parent, "Aviso", "Esta llave existe pero no está en el dispensador (sin slot).", "info")
            return
            
        if not self._km.current_user:
            try:
                if hasattr(self.parent, 'best') and self.parent.best:
                    pid, name, score = self.parent.best
                    from src.utils.db_utils import get_personal_by_id
                    user = get_personal_by_id(int(pid))
                    if user:
                        self._km.current_user = user
            except Exception:
                pass

        if not self._km.current_user:
            show_toast(self.parent, "Error", "No hay usuario de seguridad autenticado.", "error")
            return
            
        # Comprobar si está prestada actualmente
        is_borrowed = key_data.get('status') in ('dispensed', 'IN_USE')
        
        if is_borrowed:
            assignment = get_active_key_assignment_by_key_id(key_id)
            # Está prestada, ofrecer devolverla
            def do_return():
                if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                    show_toast(self.parent, "En proceso", f"Moviendo motor a {angle}° para devolución...", "info")
                    self.parent.arduino_controller.move_to_angle(angle)
                
                def proceed_after_sec_return():
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()
                    
                    ok = self._km.return_key_from_user(assignment['id'], "Devolución por seguridad")
                    if ok:
                        try:
                            from src.core.desktop_alerts import desktop_alert_system
                            desktop_alert_system.show_key_returned_alert(key_code, f"{self._km.current_user['nombres']} {self._km.current_user['apellidos']}")
                        except Exception:
                            show_toast(self.parent, "Devuelta", f"La llave de {env_name} ha ingresado al dispensador.", "success")
                    else:
                        show_toast(self.parent, "Error", "No se pudo registrar la devolución.", "error")

                def cancel_sec_return():
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()

                show_confirm(
                    parent=self.parent,
                    title="Devolución de Llave (Seguridad)",
                    message=f"La compuerta está abierta.\\n¿Confirma que ya ingresó la llave asignada?",
                    on_confirm_callback=proceed_after_sec_return,
                    confirm_text="Sí, ya la devolví",
                    on_cancel_callback=cancel_sec_return
                )
                    
            show_confirm(self.parent, "Llave en uso", f"La llave de {env_name} fue extraída. ¿Desea registrar su devolución?", do_return, "Sí, Devolver")
        else:
            # Está libre, extraer
            def do_dispense():
                if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                    show_toast(self.parent, "En proceso", f"Moviendo motor a {angle}° para extracción...", "info")
                    self.parent.arduino_controller.move_to_angle(angle)

                def proceed_after_sec_pickup():
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()

                    if assign_key_to_person(self._km.current_user['id'], key_id, "Entrega a seguridad"):
                        try:
                            from src.core.desktop_alerts import desktop_alert_system
                            desktop_alert_system.show_key_assigned_alert(key_code, f"{self._km.current_user['nombres']} {self._km.current_user['apellidos']}")
                        except Exception:
                            show_toast(self.parent, "Extraída", f"La llave de {env_name} ha sido liberada exitosamente.", "success")
                    else:
                        show_toast(self.parent, "Error", "No se pudo registrar la extracción.", "error")

                    if hasattr(self, '_env_window') and self._env_window:
                        self._env_window.close()

                def cancel_sec_pickup():
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()

                    if hasattr(self, '_env_window') and self._env_window:
                        self._env_window.close()

                show_confirm(
                    parent=self.parent,
                    title="Retiro de Llave (Seguridad)",
                    message=f"La compuerta está abierta.\n¿Confirma que ya retiró la llave?",
                    on_confirm_callback=proceed_after_sec_pickup,
                    confirm_text="Sí, ya la retiré",
                    on_cancel_callback=cancel_sec_pickup
                )

            show_confirm(self.parent, "Control de Acceso (Seguridad)", f"Ha seleccionado: {env_name}.\\n¿Desea extraer su llave vinculada?", do_dispense, "Sí, Extraer")

    def _create_security_header(self, parent, layout):
        header = styles.create_main_frame(parent)
        header_layout = QVBoxLayout(header)
        icon = styles.create_title_label(header, "🛡️")
        title = styles.create_title_label(header, "CONTROL DE ACCESO")
        header_layout.addWidget(icon)
        header_layout.addWidget(title)
        layout.addWidget(header)

    def _open_keys_for_environment(self, environment_id: int, environment_name: str, preset_keys: list | None = None):
        """Muestra la vista de llaves de un ambiente con diseño moderno."""
        PRIMARY   = "#2563EB"
        BG        = "#F9FAFB"
        TEXT_DARK = "#1F2937"
        TEXT_GRAY = "#6B7280"
        BORDER    = "#E5E7EB"
        WHITE     = "#ffffff"
        SUCCESS   = "#16a34a"
        DANGER    = "#ef4444"

        # Cargar datos de llaves
        if preset_keys is not None:
            available = preset_keys
        else:
            try:
                from src.utils.db_utils import db_connect
                with db_connect() as cnx:
                    cur = cnx.cursor(dictionary=True)
                    cur.execute(
                        "SELECT id, codigo_llave, descripcion, ambiente_id, estado, angulo_grados "
                        "FROM llaves WHERE activo = 1 AND ambiente_id = %s ORDER BY codigo_llave",
                        (environment_id,)
                    )
                    available = cur.fetchall()
            except Exception:
                try:
                    available = [k for k in get_available_keys() if k.get('ambiente_id') == environment_id]
                except Exception:
                    available = []

        # ── Ventana ──────────────────────────────────────────────────────
        win = CleanCloseDialog(self.parent)
        win.setWindowTitle(f"Llaves – {environment_name}")
        win.setModal(True)
        win.resize(860, 600)
        win.setStyleSheet(f"background-color: {WHITE}; border-radius: 16px;")

        root = QVBoxLayout(win)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Header del modal ─────────────────────────────────────────────
        header = QWidget()
        header.setFixedHeight(64)
        header.setStyleSheet(
            f"background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
            f"stop:0 #1e40af, stop:1 #2563EB);"
        )
        h_lay = QHBoxLayout(header)
        h_lay.setContentsMargins(28, 0, 20, 0)
        h_lay.setSpacing(12)

        icon_lbl = QLabel("🔑")
        icon_lbl.setStyleSheet("font-size: 24px; background: transparent; border: none;")
        h_lay.addWidget(icon_lbl)

        title_lbl = QLabel(f"Llaves del Ambiente: {environment_name}")
        title_lbl.setStyleSheet(
            f"color: white; font-size: 18px; font-weight: 700; "
            f"font-family: 'Segoe UI', Arial, sans-serif; background: transparent; border: none;"
        )
        h_lay.addWidget(title_lbl)
        h_lay.addStretch()

        close_btn = QPushButton("✕")
        close_btn.setFixedSize(36, 36)
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.setStyleSheet(
            "QPushButton { background: rgba(255,255,255,0.15); color: white; border: none; "
            "border-radius: 8px; font-size: 16px; font-weight: 700; }"
            "QPushButton:hover { background: rgba(255,255,255,0.3); }"
        )
        close_btn.clicked.connect(win.close)
        h_lay.addWidget(close_btn)
        root.addWidget(header)

        # ── Body ─────────────────────────────────────────────────────────
        body = QWidget()
        body.setStyleSheet(f"background-color: {BG}; border: none;")
        body_lay = QVBoxLayout(body)
        body_lay.setContentsMargins(28, 28, 28, 28)
        body_lay.setSpacing(12)

        if not available:
            empty_icon = QLabel("🔒")
            empty_icon.setAlignment(Qt.AlignCenter)
            empty_icon.setStyleSheet("font-size: 48px; background: transparent; border: none;")
            body_lay.addWidget(empty_icon)
            empty_lbl = QLabel("No hay llaves registradas para este ambiente.")
            empty_lbl.setAlignment(Qt.AlignCenter)
            empty_lbl.setStyleSheet(
                f"color: {TEXT_GRAY}; font-size: 16px; font-weight: 500; "
                f"background: transparent; border: none; padding: 12px;"
            )
            body_lay.addWidget(empty_lbl)
        else:
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("background-color: transparent; border: none;")
            scroll.setFrameShape(QFrame.NoFrame)

            keys_widget = QWidget()
            keys_widget.setStyleSheet("background-color: transparent;")
            keys_lay = QVBoxLayout(keys_widget)
            keys_lay.setSpacing(10)
            keys_lay.setContentsMargins(0, 0, 0, 0)

            for key in available:
                estado = str(key.get('estado', '')).upper()
                is_available = estado == 'DISPONIBLE'

                card = QFrame()
                card.setStyleSheet(f"""
                    QFrame {{
                        background-color: {WHITE};
                        border: 1.5px solid {BORDER};
                        border-radius: 12px;
                    }}
                """)
                card_lay = QHBoxLayout(card)
                card_lay.setContentsMargins(20, 14, 20, 14)
                card_lay.setSpacing(16)

                # Ícono de estado
                status_icon = QLabel("✅" if is_available else "🔴")
                status_icon.setStyleSheet("font-size: 20px; background: transparent; border: none;")
                card_lay.addWidget(status_icon)

                # Info de la llave
                info_col = QVBoxLayout()
                info_col.setSpacing(2)

                codigo_lbl = QLabel(f"🆔 {key.get('codigo_llave', 'Sin código')}")
                codigo_lbl.setStyleSheet(
                    f"color: {TEXT_DARK}; font-size: 15px; font-weight: 700; "
                    f"background: transparent; border: none;"
                )
                info_col.addWidget(codigo_lbl)

                desc = key.get('descripcion', '') or ''
                angulo = key.get('angulo_grados', '-')
                detail_lbl = QLabel(f"{desc}   •   Ángulo: {angulo}°")
                detail_lbl.setStyleSheet(
                    f"color: {TEXT_GRAY}; font-size: 12px; background: transparent; border: none;"
                )
                info_col.addWidget(detail_lbl)
                card_lay.addLayout(info_col)
                card_lay.addStretch()

                # Badge de estado + botón acción
                if is_available:
                    badge = QLabel("DISPONIBLE")
                    badge.setStyleSheet(
                        f"background: #dcfce7; color: {SUCCESS}; border: none; border-radius: 6px; "
                        f"font-size: 11px; font-weight: 700; padding: 4px 10px;"
                    )
                    card_lay.addWidget(badge)

                    take_btn = QPushButton("Tomar llave")
                    take_btn.setFixedHeight(36)
                    take_btn.setCursor(Qt.PointingHandCursor)
                    take_btn.setStyleSheet(
                        f"QPushButton {{ background-color: {PRIMARY}; color: white; border: none; "
                        f"border-radius: 8px; padding: 0 16px; font-size: 13px; font-weight: 700; }}"
                        f"QPushButton:hover {{ background-color: #1d4ed8; }}"
                    )
                    take_btn.clicked.connect(
                        lambda checked=False, kid=key['id'], kcode=key.get('codigo_llave', ''): 
                        self._take_security_key(kid, kcode)
                    )
                    card_lay.addWidget(take_btn)
                else:
                    badge = QLabel("NO DISPONIBLE")
                    badge.setStyleSheet(
                        f"background: #fee2e2; color: {DANGER}; border: none; border-radius: 6px; "
                        f"font-size: 11px; font-weight: 700; padding: 4px 10px;"
                    )
                    card_lay.addWidget(badge)

                keys_lay.addWidget(card)

            keys_lay.addStretch()
            scroll.setWidget(keys_widget)
            body_lay.addWidget(scroll)

        # Contador de llaves
        count_lbl = QLabel(f"Total de llaves: {len(available)}")
        count_lbl.setStyleSheet(
            f"color: {TEXT_GRAY}; font-size: 13px; background: transparent; border: none; padding-top: 8px;"
        )
        count_lbl.setAlignment(Qt.AlignRight)
        body_lay.addWidget(count_lbl)

        root.addWidget(body, 1)
        self._keys_window = win
        win.exec()

    def _refresh_my_keys(self):
        PRIMARY_COLOR = "#0D6EFD"
        BORDER_COLOR = "#E5E7EB"
        CARD_BG = "#FFFFFF"
        TEXT_GRAY_DARK = "#111418"
        TEXT_GRAY_LIGHT = "#617289"

        if not hasattr(self, "_my_keys_layout"):
            return

        # Limpiar contenedor
        while self._my_keys_layout.count():
            item = self._my_keys_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        # Obtener asignaciones activas
        try:
            if self._km.current_user:
                assignments = self._km.show_user_keys(self._km.current_user['id'])
            else:
                assignments = []
        except Exception:
            assignments = []

        count = len(assignments)
        if hasattr(self, "_keys_count_label"):
            count_text = f"{count} llave{'s' if count != 1 else ''}"
            self._keys_count_label.setText(count_text)
            # Actualizar el ancho mínimo dinámicamente
            count_font = self._keys_count_label.font()
            count_fm = QFontMetrics(count_font)
            self._keys_count_label.setMinimumWidth(count_fm.horizontalAdvance(count_text) + 28)  # +28 para padding

        if not assignments:
            empty_text = "No tienes llaves asignadas actualmente."
            empty_label = QLabel(empty_text, self._my_keys_container)
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
            empty_label.setWordWrap(False)
            empty_label.setTextFormat(Qt.PlainText)
            empty_label.setOpenExternalLinks(False)
            empty_label.setMinimumWidth(0)
            empty_label.setMaximumWidth(16777215)
            empty_font = empty_label.font()
            empty_font.setPointSize(13)
            empty_label.setFont(empty_font)
            empty_fm = QFontMetrics(empty_font)
            empty_label.setMinimumWidth(empty_fm.horizontalAdvance(empty_text))
            empty_label.setStyleSheet(
                f"color: {TEXT_GRAY_LIGHT}; "
                f"font-size: 13px; "
                f"font-weight: 500; "
                f"background-color: transparent; "
                f"border: none; "
                f"padding: 12px; "
                f"margin: 0px;"
            )
            self._my_keys_layout.addWidget(empty_label, 0, Qt.AlignCenter)
            self._my_keys_layout.addStretch(1)
            return

        for assignment in assignments:
            card = QWidget(self._my_keys_container)
            card.setStyleSheet(
                f"background-color: {CARD_BG}; "
                f"border: 1px solid {BORDER_COLOR}; "
                f"border-radius: 10px; "
                f"padding: 16px;"
            )
            card_layout = QHBoxLayout(card)
            card_layout.setContentsMargins(0, 0, 0, 0)
            card_layout.setSpacing(12)

            info_layout = QVBoxLayout()
            info_layout.setContentsMargins(0, 0, 0, 0)
            info_layout.setSpacing(4)

            title_text = f"{assignment['llave_codigo']} • {assignment.get('llave_descripcion', '')}"
            title = QLabel(title_text, card)
            title.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
            title.setWordWrap(False)
            title.setTextFormat(Qt.PlainText)
            title.setOpenExternalLinks(False)
            title.setMinimumWidth(0)
            title.setMaximumWidth(16777215)
            title_font = title.font()
            title_font.setPointSize(15)
            title_font.setBold(True)
            title.setFont(title_font)
            title_fm = QFontMetrics(title_font)
            title.setMinimumWidth(title_fm.horizontalAdvance(title_text))
            title.setStyleSheet(
                f"color: {TEXT_GRAY_DARK}; "
                f"font-size: 15px; "
                f"font-weight: 700; "
                f"background-color: transparent; "
                f"border: none; "
                f"padding: 0px; "
                f"margin: 0px;"
            )
            info_layout.addWidget(title)

            ambiente = assignment.get('ambiente_nombre', 'Ambiente desconocido')
            try:
                fecha = assignment['fecha_asignacion'].strftime('%Y-%m-%d %H:%M')
            except Exception:
                fecha = str(assignment.get('fecha_asignacion', ''))
            subtitle_text = f"{ambiente} • {fecha}"
            subtitle = QLabel(subtitle_text, card)
            subtitle.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
            subtitle.setWordWrap(False)
            subtitle.setTextFormat(Qt.PlainText)
            subtitle.setOpenExternalLinks(False)
            subtitle.setMinimumWidth(0)
            subtitle.setMaximumWidth(16777215)
            subtitle_font = subtitle.font()
            subtitle_font.setPointSize(13)
            subtitle.setFont(subtitle_font)
            subtitle_fm = QFontMetrics(subtitle_font)
            subtitle.setMinimumWidth(subtitle_fm.horizontalAdvance(subtitle_text))
            subtitle.setStyleSheet(
                f"color: {TEXT_GRAY_LIGHT}; "
                f"font-size: 13px; "
                f"font-weight: 500; "
                f"background-color: transparent; "
                f"border: none; "
                f"padding: 0px; "
                f"margin: 0px;"
            )
            info_layout.addWidget(subtitle)

            estado = assignment.get('estado', '').upper() if isinstance(assignment, dict) else ''
            if estado:
                status_text = f"Estado: {estado}"
                status_label = QLabel(status_text, card)
                status_label.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
                status_label.setWordWrap(False)
                status_label.setTextFormat(Qt.PlainText)
                status_label.setOpenExternalLinks(False)
                status_label.setMinimumWidth(0)
                status_label.setMaximumWidth(16777215)
                status_font = status_label.font()
                status_font.setPointSize(12)
                status_label.setFont(status_font)
                status_fm = QFontMetrics(status_font)
                status_label.setMinimumWidth(status_fm.horizontalAdvance(status_text))
                status_label.setStyleSheet(
                    f"color: {PRIMARY_COLOR}; "
                    f"font-size: 12px; "
                    f"font-weight: 600; "
                    f"background-color: transparent; "
                    f"border: none; "
                    f"padding: 0px; "
                    f"margin: 0px;"
                )
                info_layout.addWidget(status_label)

            info_layout.addStretch(1)
            card_layout.addLayout(info_layout)
            card_layout.addStretch(1)

            return_btn = QPushButton("Devolver", card)
            return_btn.setCursor(Qt.PointingHandCursor)
            return_btn.setStyleSheet(
                "background-color: #ef4444; "
                "color: white; "
                "border: none; "
                "border-radius: 8px; "
                "padding: 10px 20px; "
                "font-size: 13px; "
                "font-weight: 600;"
            )
            return_btn.clicked.connect(lambda _, aid=assignment['id']: self._return_security_key(aid))
            card_layout.addWidget(return_btn)

            self._my_keys_layout.addWidget(card)

        self._my_keys_layout.addStretch(1)

    def _take_security_key(self, key_id: int, key_code: str):
        # Robustez: si el usuario no está seteado, intentar recuperarlo desde main -> role context
        if not self._km.current_user:
            try:
                if hasattr(self.parent, 'best') and self.parent.best:
                    pid, name, score = self.parent.best
                    user = get_personal_by_id(int(pid))
                    if user:
                        self._km.current_user = user
            except Exception:
                pass
        if not self._km.current_user:
            QMessageBox.warning(self.parent, "⚠️", "No hay usuario de seguridad autenticado.")
            return

        # 🤖 ENVIAR COMANDO AL ARDUINO PARA MOVER MOTOR
        self._send_arduino_command(key_id, "TOMAR")

        def proceed_after_take_sec():
            if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                self.parent.arduino_controller.close_and_home()
            
            # Seguridad puede tomar sin restricciones: usar asignación directa en BD
            ok = assign_key_to_person(self._km.current_user['id'], key_id, "Entrega a seguridad")
            if ok:
                try:
                    from src.core.desktop_alerts import desktop_alert_system
                    desktop_alert_system.show_key_assigned_alert(key_code, f"{self._km.current_user['nombres']} {self._km.current_user['apellidos']}")
                except Exception:
                    QMessageBox.information(self.parent, "Llave asignada", f"Se asignó la llave {key_code}")
                self._refresh_my_keys()
                # Close the keys modal automatically
                if hasattr(self, '_keys_window') and self._keys_window:
                    self._keys_window.close()
            else:
                QMessageBox.critical(self.parent, "❌ Error", "No se pudo asignar la llave")

        def cancel_take_sec():
            if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                self.parent.arduino_controller.close_and_home()
            if hasattr(self, '_keys_window') and self._keys_window:
                self._keys_window.close()

        from src.interfaces.dialog_utils import show_confirm
        show_confirm(
            parent=self.parent,
            title="Retiro de Llave (Seguridad)",
            message=f"La compuerta está abierta.\n¿Confirma que ya retiró la llave?",
            on_confirm_callback=proceed_after_take_sec,
            confirm_text="Sí, ya la retiré",
            on_cancel_callback=cancel_take_sec
        )

    def _return_security_key(self, assignment_id: int):
        if not self._km.current_user:
            QMessageBox.warning(self.parent, "⚠️", "No hay usuario de seguridad autenticado.")
            return
        # Obtener información de la asignación
        key_code = None
        key_id_val = None
        try:
            assignments = self._km.show_user_keys(self._km.current_user['id'])
            for a in assignments:
                if a['id'] == assignment_id:
                    key_code = a.get('llave_codigo')
                    key_id_val = a.get('llave_id')
                    break
        except Exception:
            pass

        # Mover Arduino
        if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller and key_id_val is not None:
            angle = 0.0
            try:
                from src.utils.db_utils import db_connect
                with db_connect() as cnx2:
                    cur2 = cnx2.cursor()
                    cur2.execute("SELECT angle_deg FROM wheel_slots WHERE current_key_id = %s LIMIT 1", (key_id_val,))
                    res_angle = cur2.fetchone()
                    if res_angle:
                        angle = float(res_angle[0])
            except Exception as e_angle:
                print(f"⚠️ Error obteniendo ángulo: {e_angle}")

            print(f"🔄 Moviendo motor a {angle}° para devolución de seguridad...")
            self.parent.arduino_controller.move_to_angle(angle)

        def proceed_after_sec_return():
            print("✅ Confirmación aceptada. Cerrando puerta y enviando a origen...")
            if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                self.parent.arduino_controller.close_and_home()
            
            ok = self._km.return_key_from_user(assignment_id, "Devolución por seguridad")
            if ok:
                try:
                    desktop_alert_system.show_key_returned_alert(key_code, f"{self._km.current_user['nombres']} {self._km.current_user['apellidos']}")
                except Exception:
                    QMessageBox.information(self.parent, "Llave devuelta", "Devolución registrada correctamente")
                self._refresh_my_keys()
            else:
                QMessageBox.critical(self.parent, "❌ Error", "No se pudo registrar la devolución")

        def cancel_sec_return():
            print("❌ Devolución cancelada. Cerrando puerta y enviando a origen sin cambiar estado de la llave...")
            if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                self.parent.arduino_controller.close_and_home()

        from src.interfaces.dialog_utils import show_confirm
        show_confirm(
            parent=self.parent,
            title="Devolución de Llave (Seguridad)",
            message=f"La compuerta está abierta.\n¿Confirma que ya ingresó la llave asignada?",
            on_confirm_callback=proceed_after_sec_return,
            confirm_text="Sí, ya la devolví",
            on_cancel_callback=cancel_sec_return
        )

    def _control_environment_access(self, environment_id, environment_name, access_type):
        pass

    def _create_security_footer(self, parent, window, layout):
        footer = styles.create_main_frame(parent)
        footer_layout = QHBoxLayout(footer)
        close_btn = styles.create_danger_button(footer, "❌ CERRAR", window.close)
        footer_layout.addStretch(1)
        footer_layout.addWidget(close_btn)
        layout.addWidget(footer)

    def _show_security_reports(self, parent_window):
        """Muestra los reportes de seguridad"""
        # Crear ventana de reportes de seguridad
        reports_win = styles.create_modal_window(self.parent, "📊 REPORTES DE SEGURIDAD", ENVIRONMENT_WINDOW_SIZE)
        
        # Título
        title_label = styles.create_title_label(reports_win, "📊 REPORTES DE SEGURIDAD")
        title_label.pack(pady=(20, 10))
        
        subtitle_label = styles.create_subtitle_label(reports_win, "Estadísticas y reportes de seguridad del campus")
        subtitle_label.pack(pady=(0, 30))
        
        # Contenedor principal
        main_frame = styles.create_content_frame(reports_win)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Frame para estadísticas de seguridad
        stats_frame = styles.create_main_frame(main_frame)
        stats_frame.pack(fill="x", padx=15, pady=15)
        
        # Estadísticas de seguridad
        security_stats_content = """
📊 ESTADÍSTICAS DE SEGURIDAD

🚪 ACCESOS:
   • Total de accesos hoy: 1,247
   • Accesos autorizados: 1,245
   • Accesos denegados: 2
   • Tasa de éxito: 99.8%

👥 PERSONAS EN CAMPUS:
   • Máximo concurrente: 312
   • Promedio diario: 245
   • Personal autorizado: 43
   • Visitantes: 12

📹 CÁMARAS DE SEGURIDAD:
   • Total de cámaras: 24
   • Cámaras activas: 24
   • Cámaras en mantenimiento: 0
   • Tiempo de grabación: 24/7

🚨 INCIDENTES:
   • Incidentes reportados: 0
   • Alertas de seguridad: 0
   • Llamadas de emergencia: 0
   • Tiempo de respuesta: < 2 min

🛡️ MEDIDAS DE SEGURIDAD:
   • Control biométrico: Activo
   • Verificación de identidad: Activa
   • Monitoreo 24/7: Activo
   • Protocolos de emergencia: Actualizados
        """
        
        # Crear etiquetas para las estadísticas de seguridad
        stats_lines = security_stats_content.strip().split('\n')
        for i, line in enumerate(stats_lines):
            if line.strip():
                label = styles.create_info_label(stats_frame, line)
                label.pack(anchor="w", pady=2)
        
        # Botones de control
        control_frame = styles.create_main_frame(reports_win)
        control_frame.pack(fill="x", padx=20, pady=20)
        
        # Botón para exportar reporte
        export_btn = styles.create_accent_button(
            control_frame, 
            "📊 EXPORTAR REPORTE", 
            lambda: self._export_security_report()
        )
        export_btn.pack(side="left", padx=(0, 10))
        
        # Botón para cerrar
        close_btn = styles.create_danger_button(
            control_frame, 
            "❌ CERRAR", 
            reports_win.destroy
        )
        close_btn.pack(side="right")
        
        # Centrar la ventana
        styles.center_window(reports_win)

    def _refresh_campus_status(self):
        """Actualiza el estado del campus"""
        QMessageBox.information(self.parent, "🔄 ACTUALIZACIÓN", "Estado del campus actualizado.\n\nTodas las áreas están siendo monitoreadas en tiempo real.")
        
        # Aquí se integraría con la lógica del sistema original
        # para actualizar el estado real del campus

    def _control_access_point(self, access_point):
        """Maneja el control de un punto de acceso específico"""
        QMessageBox.information(self.parent, "🚪 CONTROL DE ACCESO", f"Gestionando: {access_point}\n\nEl sistema está configurando el control de acceso para este punto.\nPor favor, espere la confirmación del sistema.")
        
        # Aquí se integraría con la lógica del sistema original
        # para configurar el control de acceso al punto seleccionado

    def _export_security_report(self):
        """Exporta el reporte de seguridad"""
        try:
            from datetime import datetime
            
            # Nombre del archivo con timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"reporte_seguridad_{timestamp}.csv"
            
            # Datos del reporte de seguridad
            report_data = [
                ['REPORTE DE SEGURIDAD - SISTEMA CEFA'],
                ['Fecha de exportación', datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
                [],
                ['ESTADÍSTICAS DE SEGURIDAD'],
                ['Total de accesos hoy', '1,247'],
                ['Accesos autorizados', '1,245'],
                ['Accesos denegados', '2'],
                ['Tasa de éxito', '99.8%'],
                ['Máximo concurrente', '312'],
                ['Total de cámaras', '24'],
                ['Cámaras activas', '24'],
                ['Incidentes reportados', '0']
            ]
            
            if export_to_csv(report_data, filename):
                QMessageBox.information(self.parent, "📊 EXPORTACIÓN EXITOSA", f"El reporte de seguridad se ha exportado correctamente a:\n\n{filename}")
                
                # Abrir el archivo exportado
                open_file(filename)
            else:
                QMessageBox.critical(self.parent, "❌ ERROR", "Error al exportar el reporte de seguridad.")
                
        except Exception as e:
            QMessageBox.critical(self.parent, "🚨 ERROR", f"Error al exportar el reporte de seguridad:\n\n{e}")

    def _send_arduino_command(self, key_id_or_assignment_id: int, action: str):
        """
        Envía comando al Arduino para mover el motor NEMA17 a la posición de la llave
        
        Args:
            key_id_or_assignment_id: ID de la llave o asignación
            action: "TOMAR" o "DEVOLVER"
        """
        try:
            from src.utils.utils import open_key_by_id, send_home, log_file
            from src.config.config import ARDUINO_PORT_DEFAULT, ARDUINO_BAUD_DEFAULT
            
            print(f"🤖 [SEGURIDAD] Enviando comando Arduino: {action} - ID: {key_id_or_assignment_id}")
            log_file(f"🤖 [SEGURIDAD] Comando Arduino: {action} - ID: {key_id_or_assignment_id}")
            
            if action == "TOMAR":
                # Para tomar llave, mover a la posición de la llave
                success = open_key_by_id(key_id_or_assignment_id, dwell_seconds=5)
                if success:
                    print(f"✅ [SEGURIDAD] Motor movido a posición de llave {key_id_or_assignment_id}")
                    log_file(f"✅ [SEGURIDAD] Motor movido a posición de llave {key_id_or_assignment_id}")
                else:
                    print(f"❌ [SEGURIDAD] Error moviendo motor a llave {key_id_or_assignment_id}")
                    log_file(f"❌ [SEGURIDAD] Error moviendo motor a llave {key_id_or_assignment_id}")
                    
            elif action == "DEVOLVER":
                # Para devolver llave, mover a posición HOME (0 grados)
                try:
                    response = send_home(ARDUINO_PORT_DEFAULT, ARDUINO_BAUD_DEFAULT)
                    if "HOME completado" in response or "Posición" in response:
                        print("✅ [SEGURIDAD] Motor movido a posición HOME")
                        log_file("✅ [SEGURIDAD] Motor movido a posición HOME")
                    else:
                        print(f"⚠️ [SEGURIDAD] Respuesta inesperada del Arduino: {response}")
                        log_file(f"⚠️ [SEGURIDAD] Respuesta Arduino: {response}")
                except Exception as e:
                    print(f"❌ [SEGURIDAD] Error enviando HOME al Arduino: {e}")
                    log_file(f"❌ [SEGURIDAD] Error enviando HOME al Arduino: {e}")
            
        except Exception as e:
            print(f"❌ [SEGURIDAD] Error en comando Arduino {action}: {e}")
            log_file(f"❌ [SEGURIDAD] Error en comando Arduino {action}: {e}")
            # No mostrar error al usuario para no interrumpir el flujo principal
