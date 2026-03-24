#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
admin_interface.py
- Interfaz de administrador (PySide6)
"""

from PySide6.QtWidgets import QWidget, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QMessageBox, QScrollArea, QSizePolicy, QGridLayout, QSpacerItem, QPushButton, QFrame, QLineEdit, QApplication, QGraphicsDropShadowEffect
from PySide6.QtGui import QFont, QFontMetrics, QIcon, QPixmap, QColor
from PySide6.QtCore import Qt, QObject, QEvent, QTimer, QPropertyAnimation
from src.utils import styles
from src.config.config import *
from src.utils.utils import *
from src.interfaces.dialog_utils import CleanCloseDialog
from src.interfaces.keys_interface import KeysInterface
from src.core.key_manager import KeyManager

class AdminInterface:
    def __init__(self, parent):
        self.parent = parent
        self._km = KeyManager()

    def _close_and_restore(self, window):
        """Cierra la ventana actual y restaura la ventana principal"""
        try:
            window.close()
            # Restaurar la ventana principal
            if hasattr(self.parent, 'show_main_window'):
                self.parent.show_main_window()
        except Exception as e:
            print(f"⚠️ Error cerrando y restaurando: {e}")

    def show_admin_interface(self):
        try:
            # Colores profesionales Tailwind CSS
            PRIMARY_COLOR = "#2563EB"
            BG_LIGHT_HTML = "#F9FAFB"
            TEXT_GRAY_DARK = "#1F2937"
            TEXT_GRAY_LIGHT = "#6B7280"
            BORDER_COLOR = "#E5E7EB"
            CARD_BG = "#ffffff"

            # Crear ventana en pantalla completa real (sin barra de tareas)
            admin_win = CleanCloseDialog(self.parent)
            admin_win.setWindowTitle("Interfaz De Administrador - Sistema de Dispensación Biométrica")
            admin_win.setModal(False)  # No modal para poder interactuar con la ventana principal

            # PANTALLA COMPLETA REAL (sin barra de tareas de Windows)
            admin_win.showFullScreen()

            admin_win.setStyleSheet(f"background-color: {BG_LIGHT_HTML};")
            print("✅ Creando interfaz de administrador en pantalla completa real...")

            layout = QVBoxLayout(admin_win)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(0)

            # Header (exacto del HTML)
            header = QWidget(admin_win)
            header.setFixedHeight(60)
            header.setStyleSheet(
                f"background-color: transparent; "
                f"border-bottom: 1px solid {BORDER_COLOR};"
            )
            header_layout = QHBoxLayout(header)
            header_layout.setContentsMargins(16, 12, 16, 12)
            header_layout.setSpacing(16)

            # Logo y título izquierda
            left_header = QWidget(header)
            left_header_layout = QHBoxLayout(left_header)
            left_header_layout.setContentsMargins(0, 0, 0, 0)
            left_header_layout.setSpacing(16)

            header_layout.addWidget(left_header)
            header_layout.addStretch()

            # Botón cerrar (X) para volver a la pantalla principal
            close_btn = QPushButton("✕", header)
            close_btn.setFixedSize(40, 40)
            close_btn.setCursor(Qt.PointingHandCursor)
            close_btn.setStyleSheet(
                f"QPushButton {{"
                f"background-color: #F3F4F6; "
                f"color: {TEXT_GRAY_DARK}; "
                f"border: none; "
                f"border-radius: 10px; "
                f"font-size: 20px; "
                f"font-weight: 600;"
                f"}}"
                f"QPushButton:hover {{"
                f"background-color: #E5E7EB; "
                f"}}"
            )
            close_btn.clicked.connect(admin_win.close)
            header_layout.addWidget(close_btn)

            layout.addWidget(header)

            # Main content (exacto del HTML)
            main_content = QWidget(admin_win)
            main_content.setStyleSheet(f"background-color: {BG_LIGHT_HTML};")
            main_layout = QVBoxLayout(main_content)
            main_layout.setContentsMargins(0, 0, 0, 0)
            main_layout.setAlignment(Qt.AlignCenter)

            # Título principal centrado (exacto del HTML)
            title_container = QWidget(main_content)
            title_layout = QVBoxLayout(title_container)
            title_layout.setContentsMargins(16, 40, 16, 32)
            title_layout.setSpacing(12)
            title_layout.setAlignment(Qt.AlignCenter)

            main_title = QLabel("Bienvenido Administrador", title_container)
            main_title.setAlignment(Qt.AlignCenter)
            main_title.setStyleSheet(
                f"color: {TEXT_GRAY_DARK}; "
                f"font-size: 42px; "
                f"font-weight: 800; "
                f"font-family: 'Segoe UI', Arial, sans-serif; "
                f"line-height: 1.2; "
                f"letter-spacing: -0.5px;"
            )
            main_title.setWordWrap(False)
            title_layout.addWidget(main_title)

            subtitle_main = QLabel("Seleccione una opción para continuar.", title_container)
            subtitle_main.setAlignment(Qt.AlignCenter)
            subtitle_main.setStyleSheet(
                f"color: {TEXT_GRAY_LIGHT}; "
                f"font-size: 18px; "
                f"font-weight: 400; "
                f"font-family: 'Segoe UI', Arial, sans-serif;"
            )
            subtitle_main.setWordWrap(False)
            title_layout.addWidget(subtitle_main)

            main_layout.addWidget(title_container)

            # Contenedor de tarjetas (cards) con diseño responsive
            cards_scroll = QScrollArea(main_content)
            cards_scroll.setWidgetResizable(True)
            cards_scroll.setStyleSheet("background-color: transparent; border: none;")
            cards_scroll.setFrameShape(QFrame.NoFrame)
            
            cards_container = QWidget()
            cards_container.setStyleSheet("background-color: transparent;")
            
            # Layout principal en V
            cards_main_layout = QVBoxLayout(cards_container)
            cards_main_layout.setContentsMargins(10, 10, 10, 10)
            cards_main_layout.setSpacing(24)
            cards_main_layout.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
            
            # Layout fila 1 (3 tarjetas)
            row1_layout = QHBoxLayout()
            row1_layout.setSpacing(24)
            row1_layout.setAlignment(Qt.AlignCenter)
            
            # Layout fila 2 (2 tarjetas)
            row2_layout = QHBoxLayout()
            row2_layout.setSpacing(24)
            row2_layout.setAlignment(Qt.AlignCenter)
            
            cards_main_layout.addLayout(row1_layout)
            cards_main_layout.addLayout(row2_layout)
            cards_main_layout.addStretch()
            
            cards_scroll.setWidget(cards_container)

            # Tarjeta 1: Seleccionar Ambiente
            env_card = self._create_action_card(
                parent=cards_container,
                icon_path="images/selecambiente.png",
                icon_emoji="🏢",
                title="Seleccionar Ambiente",
                description="Gestione los ambientes del sistema de forma centralizada",
                callback=lambda: self._show_environment_selection(admin_win),
                primary_color=PRIMARY_COLOR
            )
            row1_layout.addWidget(env_card)

            # Tarjeta 2: Registrar Huella
            fp_card = self._create_action_card(
                parent=cards_container,
                icon_path="images/huella.png",
                icon_emoji="👆",
                title="Registrar Huella",
                description="Registre nuevas huellas biométricas en el sistema",
                callback=lambda: self._show_fingerprint_registration(admin_win),
                primary_color=PRIMARY_COLOR
            )
            row1_layout.addWidget(fp_card)

            # Tarjeta 3: Logs de Trazabilidad
            logs_card = self._create_action_card(
                parent=cards_container,
                icon_path="images/logs.png",  # Icono placeholder o emoji
                icon_emoji="📋",
                title="Logs de Trazabilidad",
                description="Auditoría de préstamos y devoluciones de llaves",
                callback=lambda: self._show_logs_interface(admin_win),
                primary_color=PRIMARY_COLOR
            )
            row1_layout.addWidget(logs_card)

            # Tarjeta 4: Gestión de Llaves (NUEVA)
            keys_card = self._create_action_card(
                parent=cards_container,
                icon_path="images/llaves.png", 
                icon_emoji="🔑",
                title="Llaves",
                description="Gestión, registro y trazabilidad de llaves físicas",
                callback=lambda: self._show_keys_interface(admin_win),
                primary_color=PRIMARY_COLOR
            )
            row2_layout.addWidget(keys_card)

            # Tarjeta 5: Cambiar PIN de Emergencia
            pin_card = self._create_action_card(
                parent=cards_container,
                icon_path="images/pin.png", 
                icon_emoji="🔢",
                title="Cambiar PIN",
                description="Actualizar código PIN de emergencia personal",
                callback=lambda: self._show_change_pin_modal(admin_win),
                primary_color="#ef4444"
            )
            row2_layout.addWidget(pin_card)

            # Envolver todo el bloque central
            main_layout.addWidget(cards_scroll, 1)
            layout.addWidget(main_content, 1)

            # Ya no es necesario centrar ni llamar a show() porque showMaximized() ya lo hace
            # La ventana ya está maximizada desde el inicio
            print("✅ Interfaz de administrador mostrada correctamente en pantalla completa")
        except Exception as e:
            print(f"❌ Error mostrando interfaz de administrador: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self.parent, "Error", f"Error mostrando interfaz de administrador:\n{e}")

    def _create_action_card(self, parent, icon_path, icon_emoji, title, description, callback, primary_color):
        """Crea una tarjeta de acción profesional con icono, título y descripción"""
        card = QFrame(parent)
        card.setMinimumSize(320, 240)
        card.setMaximumSize(380, 280)
        card.setCursor(Qt.PointingHandCursor)
        card.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

        # Estilo de la tarjeta
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #ffffff;
                border: 1px solid #E5E7EB;
                border-radius: 12px;
                padding: 0px;
            }}
            QFrame:hover {{
                border: 1px solid {primary_color};
                background-color: #F9FAFB;
            }}
        """)

        # Layout vertical de la tarjeta
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 32, 32, 32)
        card_layout.setSpacing(16)
        card_layout.setAlignment(Qt.AlignCenter)

        # Icono (intentar cargar imagen, sino usar emoji)
        icon_label = QLabel(card)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_loaded = False

        # Intentar cargar imagen
        import os
        if icon_path and os.path.exists(icon_path):
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(64, 64, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                icon_label.setPixmap(scaled_pixmap)
                icon_label.setFixedSize(64, 64)
                icon_loaded = True

        # Si no se cargó imagen, usar emoji
        if not icon_loaded:
            icon_label.setText(icon_emoji)
            icon_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 64px;
                    background-color: transparent;
                    border: none;
                }}
            """)

        card_layout.addWidget(icon_label)

        # Título
        title_label = QLabel(title, card)
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setWordWrap(True)
        title_label.setStyleSheet(f"""
            QLabel {{
                color: #1F2937;
                font-size: 20px;
                font-weight: 700;
                font-family: 'Segoe UI', Arial, sans-serif;
                background-color: transparent;
                border: none;
            }}
        """)
        card_layout.addWidget(title_label)

        # Descripción
        desc_label = QLabel(description, card)
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet(f"""
            QLabel {{
                color: #6B7280;
                font-size: 14px;
                font-weight: 400;
                font-family: 'Segoe UI', Arial, sans-serif;
                background-color: transparent;
                border: none;
            }}
        """)
        card_layout.addWidget(desc_label)

        # Conectar click
        card.mousePressEvent = lambda event: callback() if event.button() == Qt.LeftButton else None

        return card

    def _show_environment_selection(self, parent_window):
        """Muestra la interfaz de selección de ambientes con filtros y barra de búsqueda"""
        from src.utils.db_utils import get_available_environments_with_class

        try:
            PRIMARY   = "#2563EB"
            BG        = "#F9FAFB"
            TEXT_DARK = "#1F2937"
            TEXT_GRAY = "#6B7280"
            BORDER    = "#E5E7EB"
            WHITE     = "#ffffff"

            aulas_data, labs_data = get_available_environments_with_class()
            all_data = aulas_data + labs_data

            # ── Ventana ──────────────────────────────────────────────────────
            env_win = CleanCloseDialog(parent_window)
            self._current_env_win = env_win
            env_win.setWindowTitle("Selección de Ambientes")
            env_win.setModal(False)
            env_win.showMaximized()
            env_win.setStyleSheet(f"background-color: {BG};")

            root_layout = QVBoxLayout(env_win)
            root_layout.setContentsMargins(0, 0, 0, 0)
            root_layout.setSpacing(0)

            # ── Header ───────────────────────────────────────────────────────
            header = QWidget()
            header.setFixedHeight(60)
            header.setStyleSheet(f"background-color: {WHITE}; border-bottom: 1px solid {BORDER};")
            h_lay = QHBoxLayout(header)
            h_lay.setContentsMargins(24, 0, 24, 0)
            h_lay.setSpacing(16)

            lbl_title = QLabel("🏫  Selección de Ambientes")
            lbl_title.setStyleSheet(
                f"color: {TEXT_DARK}; font-size: 20px; font-weight: 700; "
                f"font-family: 'Segoe UI', Arial, sans-serif;"
            )
            h_lay.addWidget(lbl_title)
            h_lay.addStretch()

            back_btn = QPushButton("← Volver")
            back_btn.setCursor(Qt.PointingHandCursor)
            back_btn.setStyleSheet(
                f"background-color: #F3F4F6; color: {TEXT_DARK}; border: none; "
                f"border-radius: 8px; padding: 8px 16px; font-size: 14px; font-weight: 600;"
            )
            back_btn.clicked.connect(env_win.close)
            h_lay.addWidget(back_btn)
            root_layout.addWidget(header)

            # ── Body ─────────────────────────────────────────────────────────
            body = QWidget()
            body.setStyleSheet(f"background-color: {BG};")
            body_lay = QVBoxLayout(body)
            body_lay.setContentsMargins(40, 32, 40, 32)
            body_lay.setSpacing(20)

            # ── Tabs de filtro ────────────────────────────────────────────────
            active_tab = ["todos"]  # mutable state via list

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
            # Stretch all 4 columns equally so cards fill the full screen width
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

                    # Badge de clase
                    badge = QLabel(f" {icon} {clase} ")
                    badge.setAlignment(Qt.AlignCenter)
                    badge.setStyleSheet(
                        f"background-color: {'#EFF6FF' if clase == 'Aula Convencional' else '#F5F3FF'}; "
                        f"color: {color}; border-radius: 6px; "
                        f"font-size: 11px; font-weight: 700; padding: 3px 8px; border: none;"
                    )
                    c_lay.addWidget(badge)

                    # Nombre
                    name_lbl = QLabel(amb['name'])
                    name_lbl.setAlignment(Qt.AlignCenter)
                    name_lbl.setWordWrap(True)
                    name_lbl.setStyleSheet(
                        f"color: {TEXT_DARK}; font-size: 17px; font-weight: 700; "
                        f"background: transparent; border: none;"
                    )
                    c_lay.addWidget(name_lbl)

                    # Descripción
                    if amb.get('description') and str(amb['description']).strip():
                        desc = str(amb['description'])[:60]
                        d_lbl = QLabel(desc + ('…' if len(str(amb['description'])) > 60 else ''))
                        d_lbl.setAlignment(Qt.AlignCenter)
                        d_lbl.setWordWrap(True)
                        d_lbl.setStyleSheet(
                            f"color: {TEXT_GRAY}; font-size: 12px; background: transparent; border: none;"
                        )
                        c_lay.addWidget(d_lbl)

                    card.mousePressEvent = (
                        lambda ev, eid=amb['id'], n=amb['name']:
                        self._select_environment(n, eid) if ev.button() == Qt.LeftButton else None
                    )
                    grid_lay.addWidget(card, row, col)

            # Primera renderización (todas)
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
            env_win.showFullScreen()

        except Exception as e:
            print(f"❌ Error mostrando interfaz de selección de ambientes: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(parent_window, "Error", f"Error mostrando selección de ambientes:\n{e}")
            parent_window.show()



    def _show_fingerprint_registration(self, parent_window):
        """Muestra la interfaz de registro de huellas responsive"""
        try:
            from src.interfaces.fingerprint_registration_interface import show_fingerprint_registration_interface
            self.fingerprint_interface = show_fingerprint_registration_interface(parent_window)
        except Exception as e:
            print(f"❌ Error mostrando interfaz de registro de huellas: {e}")
            QMessageBox.critical(parent_window, "Error", f"Error mostrando interfaz de registro de huellas:\n{e}")
            parent_window.show()

    def _show_toast(self, title, message, toast_type="success"):
        """Muestra una alerta flotante temporal profesional estilo SweetAlert2."""
        toast = QDialog(self.parent)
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
        container.setStyleSheet(f"""
            QFrame {{
                background-color: white; border-radius: 16px; border: 1px solid #E5E7EB;
            }}
        """)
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
        
        # Icon
        icon_circle = QLabel(icon_char)
        icon_circle.setFixedSize(70, 70)
        icon_circle.setAlignment(Qt.AlignCenter)
        icon_circle.setStyleSheet(f"""
            QLabel {{ background-color: {bg_color}; color: {icon_color}; border: 4px solid {icon_color}; 
            border-radius: 35px; font-size: 35px; font-weight: bold; font-family: Arial, sans-serif; }}
        """)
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
        geo = self.parent.geometry()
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

    def _show_confirm(self, title, message, on_confirm_callback, confirm_text="Sí, Extraer"):
        """Muestra un modal de confirmación profesional bloqueante estilo SweetAlert2."""
        toast = QDialog(self.parent)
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
        
        # Icon (Question mark / Warning style)
        icon_color, bg_color = "#F8BB86", "#fffcf5"
        icon_circle = QLabel("?")
        icon_circle.setFixedSize(70, 70)
        icon_circle.setAlignment(Qt.AlignCenter)
        icon_circle.setStyleSheet(f"""
            QLabel {{ background-color: {bg_color}; color: {icon_color}; border: 4px solid {icon_color}; 
            border-radius: 35px; font-size: 35px; font-weight: bold; font-family: Arial, sans-serif; }}
        """)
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
        
        btn_cancel = QPushButton("Cancelar")
        btn_cancel.setCursor(Qt.PointingHandCursor)
        btn_cancel.setStyleSheet("QPushButton { background-color: #E5E7EB; color: #4B5563; border: none; border-radius: 6px; padding: 10px 20px; font-weight: 600; font-size: 14px;} QPushButton:hover { background-color: #D1D5DB; }")
        btn_cancel.clicked.connect(toast.reject)
        
        btn_confirm = QPushButton(confirm_text)
        btn_confirm.setCursor(Qt.PointingHandCursor)
        btn_confirm.setStyleSheet("QPushButton { background-color: #10B981; color: white; border: none; border-radius: 6px; padding: 10px 20px; font-weight: 600; font-size: 14px;} QPushButton:hover { background-color: #059669; }")
        
        def do_confirm():
            toast.accept()
            on_confirm_callback()
            
        btn_confirm.clicked.connect(do_confirm)
        
        btn_box.addStretch()
        btn_box.addWidget(btn_cancel)
        btn_box.addWidget(btn_confirm)
        btn_box.addStretch()
        
        inner.addLayout(btn_box)
        
        toast.adjustSize()
        geo = self.parent.geometry()
        toast.move(geo.x() + (geo.width() - toast.width()) // 2, geo.y() + (geo.height() - toast.height()) // 2)
        toast.exec()

    def _select_environment(self, env_name, ambiente_id=None):
        """Maneja la selección de un ambiente por el Administrador"""
        if not ambiente_id:
            self._show_toast("Atención", "Este ambiente no tiene un ID válido.", "warning")
            return
            
        from src.utils.db_utils import assign_key_to_person, return_key_from_person, get_active_key_assignment_by_key_id, get_key_data_for_environment
        
        key_data = get_key_data_for_environment(ambiente_id)
        angle = key_data.get('angle_deg', 0.0) if key_data else 0.0
            
        if not key_data:
            self._show_toast("Atención", f"El ambiente {env_name} no tiene ninguna llave asignada en el sistema.", "warning")
            return
            
        key_id = key_data['id']
        key_label = key_data.get('label', 'Desconocida')
        slot_id = key_data.get('slot_id')
        
        if not slot_id:
            self._show_toast("Aviso", "Esta llave existe pero no está en el dispensador (sin slot).", "info")
            return
            
        if not slot_id:
            self._show_toast("Aviso", "Esta llave existe pero no está en el dispensador (sin slot).", "info")
            return
            
        admin_id = 0
        if self._km.current_user:
            admin_id = self._km.current_user.get('id', 0)
            
        # Comprobar si está prestada actualmente
        is_borrowed = key_data.get('status') in ('dispensed', 'IN_USE')
        
        if is_borrowed:
            assignment = get_active_key_assignment_by_key_id(key_id)
            # Está prestada, ofrecer devolverla
            def do_return():
                if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                    self._show_toast("En proceso", f"Moviendo motor a {angle}° para devolución...", "info")
                    self.parent.arduino_controller.move_to_angle(angle)
                
                def proceed_after_admin_return():
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()
                    
                    if return_key_from_person(assignment['id'], "Devolución forzada por Admin"):
                        self._show_toast("Devuelta", f"La llave de {env_name} ha ingresado al dispensador.", "success")
                    else:
                        self._show_toast("Error", "No se pudo registrar la devolución.", "error")
                    if hasattr(self, '_current_env_win') and self._current_env_win:
                        self._current_env_win.close()
                        
                def cancel_admin_return():
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()
                    if hasattr(self, '_current_env_win') and self._current_env_win:
                        self._current_env_win.close()
                
                from src.interfaces.dialog_utils import show_confirm
                show_confirm(
                    parent=self.parent,
                    title="Devolución de Llave (Admin)",
                    message=f"La compuerta está abierta.\n¿Confirma que ya ingresó la llave?",
                    on_confirm_callback=proceed_after_admin_return,
                    confirm_text="Sí, ya la devolví",
                    on_cancel_callback=cancel_admin_return
                )

            self._show_confirm("Llave en uso", f"La llave de {env_name} fue extraída. ¿Desea registrar su devolución forzada?", do_return, "Sí, Devolver")
        else:
            # Está libre, extraer
            def do_dispense():
                if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                    self._show_toast("En proceso", f"Moviendo motor a {angle}° para extracción...", "info")
                    self.parent.arduino_controller.move_to_angle(angle)
                    
                def proceed_after_admin_pickup():
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()
                        
                    if assign_key_to_person(admin_id, key_id, "Extracción por Administrador"):
                        self._show_toast("Extraída", f"La llave de {env_name} ha sido liberada exitosamente.", "success")
                    else:
                        self._show_toast("Error", "No se pudo registrar la extracción.", "error")
                    if hasattr(self, '_current_env_win') and self._current_env_win:
                        self._current_env_win.close()
                        
                def cancel_admin_pickup():
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()
                    if hasattr(self, '_current_env_win') and self._current_env_win:
                        self._current_env_win.close()

                from src.interfaces.dialog_utils import show_confirm
                show_confirm(
                    parent=self.parent,
                    title="Retiro de Llave (Admin)",
                    message=f"La compuerta está abierta.\n¿Confirma que ya retiró la llave?",
                    on_confirm_callback=proceed_after_admin_pickup,
                    confirm_text="Sí, ya la retiré",
                    on_cancel_callback=cancel_admin_pickup
                )

            self._show_confirm("Configuración de Ambiente", f"Ha seleccionado: {env_name}.\n¿Desea extraer su llave vinculada?", do_dispense, "Sí, Extraer")

        # Aquí se podría integrar con la lógica del sistema original
        # para configurar el ambiente seleccionado

    def _load_users_list(self, container):
        """Carga la lista de usuarios desde la base de datos"""
        try:
            # Obtener usuarios de la base de datos
            users = get_users_from_database(self.parent.candidates if hasattr(self.parent, 'candidates') else [])

            # Crear elementos de la lista
            for i, user in enumerate(users):
                self._create_user_list_item(container, user, i)

        except Exception as e:
            # Si hay error, mostrar usuarios de ejemplo
            self._create_sample_users(container)

    def _create_sample_users(self, container):
        """Crea usuarios de ejemplo si no hay base de datos"""
        sample_users = create_sample_users()

        for i, user in enumerate(sample_users):
            self._create_user_list_item(container, user, i)

    def _create_user_list_item(self, container, user, index):
        """Crea un elemento de la lista de usuarios"""
        # Frame para cada usuario
        # Este método no se usa en PySide6 migrado aún; mantenido por compatibilidad lógica.
        user_frame = styles.create_content_frame(container)

        # Avatar (círculo con inicial)
        avatar_frame = styles.create_main_frame(user_frame)
        avatar_frame.configure(width=50, height=50)
        avatar_frame.pack(side="left", padx=15, pady=10)
        avatar_frame.pack_propagate(False)

        # Crear avatar circular
        avatar_canvas = tk.Canvas(avatar_frame, bg=ACCENT_BLUE, highlightthickness=0,
                                 width=50, height=50)
        avatar_canvas.pack(expand=True)

        # Dibujar círculo y inicial
        avatar_canvas.create_oval(5, 5, 45, 45, fill=ACCENT_BLUE, outline=ACCENT_CYAN, width=2)
        initial = user['name'][0].upper() if user['name'] else "U"
        avatar_canvas.create_text(25, 25, text=initial, font=FONT_BUTTON,
                                 fill=TEXT_WHITE)

        # Información del usuario
        info_frame = styles.create_main_frame(user_frame)
        info_frame.pack(side="left", fill="x", expand=True, padx=15, pady=10)

        # Nombre del usuario
        name_label = styles.create_info_label(info_frame, user['name'])
        name_label.configure(font=FONT_BUTTON)
        name_label.pack(anchor="w")

        # ID del usuario
        id_label = styles.create_info_label(info_frame, user['document'])
        id_label.pack(anchor="w")

        # Botón de registrar huella
        register_btn = styles.create_accent_button(
            user_frame,
            "Registrar Huella",
            lambda u=user: self._register_user_fingerprint(u)
        )
        register_btn.pack(side="right", padx=15, pady=10)

        # Efecto de selección al hacer hover
        user_frame.bind("<Enter>", lambda e, f=user_frame: f.configure(bg=BG_LIGHT))
        user_frame.bind("<Leave>", lambda e, f=user_frame: f.configure(bg=BG_MEDIUM))

    def _search_users(self, query, user_list):
        """Realiza búsqueda de usuarios"""
        if not query or query == "Buscar por número de documento, nombre...":
            messagebox.showinfo("🔍 BÚSQUEDA", "Por favor, ingrese un término de búsqueda válido.")
            return

        # Aquí se implementaría la búsqueda real en la base de datos
        messagebox.showinfo("🔍 BÚSQUEDA", f"Buscando usuarios que coincidan con: '{query}'\n\n"
                           "Esta funcionalidad se integrará con la base de datos del sistema.")

    def _register_user_fingerprint(self, user):
        """Inicia el registro de huella para un usuario específico"""
        # Mostrar modal de registro de huella
        messagebox.showinfo("👆 REGISTRO DE HUELLA",
                           f"Registrando huella para: {user['name']}\n\n"
                           "Coloque su dedo en el lector biométrico para capturar la huella digital.")

        # Aquí se integraría con el lector biométrico real
        # self._start_fingerprint_capture_for_user(user)

    def _back_to_admin_interface(self, current_window, parent_window):
        """Vuelve a la interfaz de administrador"""
        current_window.destroy()
        parent_window.deiconify()  # Mostrar la ventana padre nuevamente

    def _show_logs_interface(self, parent_window):
        """Muestra la interfaz de logs"""
        try:
            from src.interfaces.logs_interface import LogsInterface
            self.logs_interface = LogsInterface(parent_window)
            self.logs_interface.show()
        except Exception as e:
            print(f"❌ Error mostrando logs: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(parent_window, "Error", f"Error mostrando logs:\n{e}")
            parent_window.show()

    def _show_keys_interface(self, parent_window):
        """Muestra la interfaz de gestión de llaves"""
        try:
            self.keys_interface = KeysInterface(parent_window)
            self.keys_interface.show()
        except Exception as e:
            print(f"❌ Error mostrando llaves: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(parent_window, "Error", f"Error mostrando llaves:\n{e}")
            parent_window.show()

    def _show_change_pin_modal(self, parent_window):
        """Muestra el modal para cambiar el PIN de emergencia"""
        from src.interfaces.dialog_utils import show_pin_input_dialog, show_toast
        from src.utils.db_utils import update_emergency_pin
        
        def handle_save(dlg, new_pin):
            if not new_pin or len(new_pin) != 4 or not new_pin.isdigit():
                show_toast(parent_window, "Error", "Por favor ingrese un PIN numérico válido de 4 dígitos.", "error")
                return
            
            if not self._km.current_user:
                show_toast(parent_window, "Error", "No hay un usuario autenticado.", "error")
                return
                
            success = update_emergency_pin(self._km.current_user['id'], new_pin)
            if success:
                show_toast(parent_window, "Éxito", "PIN actualizado correctamente.", "success")
                dlg.accept()
            else:
                show_toast(parent_window, "Error", "No se pudo actualizar el PIN.", "error")
        
        show_pin_input_dialog(
            parent=self.parent, 
            title="Cambiar PIN de Emergencia", 
            message="Ingrese su nuevo PIN numérico de 4 dígitos.", 
            on_verify_callback=handle_save
        )
