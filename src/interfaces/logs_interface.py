#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
logs_interface.py
- Interfaz de visualización de logs de trazabilidad (PySide6)
- Incluye: barra de búsqueda, filtros por tipo, datos de prueba si la BD está vacía
"""

from datetime import datetime, timedelta
import random

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QMessageBox, QLineEdit, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from src.interfaces.dialog_utils import CleanCloseDialog
from src.utils.db_utils import get_system_logs


# ─── Colores globales ─────────────────────────────────────────────────────────
PRIMARY    = "#2563EB"
BG         = "#F9FAFB"
WHITE      = "#ffffff"
TEXT_DARK  = "#1F2937"
TEXT_GRAY  = "#6B7280"
BORDER     = "#E5E7EB"
GREEN      = "#16A34A"
RED        = "#DC2626"
PURPLE     = "#7C3AED"
ORANGE     = "#D97706"





# ─── Interfaz principal ───────────────────────────────────────────────────────
class LogsInterface:
    def __init__(self, parent):
        self.parent = parent
        self._all_logs = []      # datos completos cargados
        self._table   = None
        self._is_demo = False

    # ── helpers de estilo ────────────────────────────────────────────────────
    @staticmethod
    def _tab_style(active: bool) -> str:
        if active:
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

    # ── show ─────────────────────────────────────────────────────────────────
    def show(self):
        try:
            # ── Cargar datos ─────────────────────────────────────────────────
            logs = get_system_logs(300)
            self._all_logs = logs if logs else []
            self._is_demo  = False

            # ── Ventana ──────────────────────────────────────────────────────
            win = CleanCloseDialog(self.parent)
            self._current_win = win
            win.setWindowTitle("Logs de Trazabilidad")
            win.setModal(False)
            win.showMaximized()
            win.setStyleSheet(f"background-color: {BG};")

            root = QVBoxLayout(win)
            root.setContentsMargins(0, 0, 0, 0)
            root.setSpacing(0)

            # ── Header ───────────────────────────────────────────────────────
            header = QWidget()
            header.setFixedHeight(60)
            header.setStyleSheet(f"background-color: {WHITE}; border-bottom: 1px solid {BORDER};")
            h_lay = QHBoxLayout(header)
            h_lay.setContentsMargins(24, 0, 24, 0)
            h_lay.setSpacing(16)

            title_lbl = QLabel("📋  Logs de Trazabilidad")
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
            back_btn.clicked.connect(win.close)
            h_lay.addWidget(back_btn)
            root.addWidget(header)

            # ── Body ─────────────────────────────────────────────────────────
            body = QWidget()
            body.setStyleSheet(f"background-color: {BG};")
            b_lay = QVBoxLayout(body)
            b_lay.setContentsMargins(40, 32, 40, 32)
            b_lay.setSpacing(20)

            # Título + badge demo
            title_row = QWidget()
            t_row_lay = QHBoxLayout(title_row)
            t_row_lay.setContentsMargins(0, 0, 0, 0)
            t_row_lay.setSpacing(12)
            t_row_lay.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

            main_title = QLabel("Historial de Trazabilidad del Sistema")
            main_title.setStyleSheet(
                f"color: {TEXT_DARK}; font-size: 28px; font-weight: 800; "
                f"font-family: 'Segoe UI', Arial, sans-serif;"
            )
            t_row_lay.addWidget(main_title)

            t_row_lay.addStretch()
            b_lay.addWidget(title_row)

            subtitle = QLabel("Registro unificado de movimientos de llaves e intentos de acceso.")
            subtitle.setStyleSheet(f"color: {TEXT_GRAY}; font-size: 15px;")
            b_lay.addWidget(subtitle)

            # ── Tabs de filtro ────────────────────────────────────────────────
            active_tab = ["todos"]

            TABS = [
                ("todos",       "Todos"),
                ("DISPENSE",    "Préstamos"),
                ("RETURN",      "Devoluciones"),
                ("ACCESS_FAIL", "Accesos Fallidos"),
            ]

            tab_bar = QWidget()
            tb_lay = QHBoxLayout(tab_bar)
            tb_lay.setContentsMargins(0, 0, 0, 0)
            tb_lay.setSpacing(8)
            tb_lay.setAlignment(Qt.AlignLeft)

            tab_buttons = {}
            for key, label in TABS:
                btn = QPushButton(label)
                btn.setCursor(Qt.PointingHandCursor)
                btn.setFixedHeight(40)
                btn.setStyleSheet(self._tab_style(key == active_tab[0]))
                tab_buttons[key] = btn
                tb_lay.addWidget(btn)

            tb_lay.addStretch()
            b_lay.addWidget(tab_bar)

            # ── Barra de búsqueda ─────────────────────────────────────────────
            search = QLineEdit()
            search.setPlaceholderText("🔍  Buscar por usuario, documento o ambiente...")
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
            b_lay.addWidget(search)

            # ── Contador de resultados ────────────────────────────────────────
            count_lbl = QLabel()
            count_lbl.setStyleSheet(f"color: {TEXT_GRAY}; font-size: 13px;")
            b_lay.addWidget(count_lbl)

            # ── Tabla ─────────────────────────────────────────────────────────
            table = QTableWidget()
            table.setColumnCount(6)
            table.setHorizontalHeaderLabels([
                "Fecha/Hora", "Usuario", "Documento/ID",
                "Evento/Origen", "Acción/Tipo", "Detalles/Estado"
            ])
            table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            table.verticalHeader().setVisible(False)
            table.setAlternatingRowColors(True)
            table.setSelectionBehavior(QTableWidget.SelectRows)
            table.setEditTriggers(QTableWidget.NoEditTriggers)
            table.setShowGrid(True)
            table.setStyleSheet(f"""
                QTableWidget {{
                    background-color: {WHITE};
                    border: 1px solid {BORDER};
                    border-radius: 8px;
                    gridline-color: {BORDER};
                    font-size: 14px;
                    font-family: 'Segoe UI', Arial, sans-serif;
                    alternate-background-color: #F8FAFC;
                }}
                QHeaderView::section {{
                    background-color: #F3F4F6;
                    color: {TEXT_DARK};
                    font-weight: 700;
                    font-size: 13px;
                    border: none;
                    border-bottom: 1px solid {BORDER};
                    padding: 10px 8px;
                }}
                QTableWidget::item {{
                    padding: 8px;
                    color: {TEXT_DARK};
                    border: none;
                }}
                QTableWidget::item:selected {{
                    background-color: #EFF6FF;
                    color: {TEXT_DARK};
                }}
            """)
            b_lay.addWidget(table, 1)
            self._table = table

            root.addWidget(body, 1)

            # ── Lógica de filtrado ────────────────────────────────────────────
            def _render(data):
                table.setRowCount(0)
                count_lbl.setText(f"{len(data)} registro{'s' if len(data) != 1 else ''} encontrado{'s' if len(data) != 1 else ''}")
                table.setRowCount(len(data))
                for i, row in enumerate(data):
                    fecha = row.get('fecha', '')
                    if hasattr(fecha, 'strftime'):
                        fecha = fecha.strftime('%Y-%m-%d  %H:%M:%S')
                    tipo    = str(row.get('tipo',     '')).upper()
                    detalles = str(row.get('detalles', '')).upper()

                    cells = [
                        str(fecha),
                        str(row.get('usuario',   '')),
                        str(row.get('documento', '')),
                        str(row.get('evento',    '')),
                        tipo,
                        detalles,
                    ]
                    for j, val in enumerate(cells):
                        item = QTableWidgetItem(val)
                        item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
                        table.setItem(i, j, item)

                    # Color fila según tipo
                    tipo_item = table.item(i, 4)
                    det_item  = table.item(i, 5)
                    if tipo_item:
                        if "FAIL" in tipo or "ERROR" in tipo or "DENIED" in detalles:
                            tipo_item.setForeground(QColor(RED))
                        elif "RETURN" in tipo:
                            tipo_item.setForeground(QColor(PURPLE))
                        elif "DISPENSE" in tipo:
                            tipo_item.setForeground(QColor(GREEN))
                    if det_item:
                        if "FAIL" in detalles or "NOT_FOUND" in detalles or "ERROR" in detalles:
                            det_item.setForeground(QColor(RED))
                        elif "SUCCESS" in detalles:
                            det_item.setForeground(QColor(GREEN))

            def _apply_filters():
                q   = search.text().strip().lower()
                tab = active_tab[0]

                base = self._all_logs
                if tab != "todos":
                    base = [r for r in base if str(r.get('tipo', '')).upper() == tab]
                if q:
                    base = [
                        r for r in base
                        if q in str(r.get('usuario',   '')).lower()
                        or q in str(r.get('documento', '')).lower()
                        or q in str(r.get('evento',    '')).lower()
                        or q in str(r.get('detalles',  '')).lower()
                    ]
                _render(base)

            def _on_tab(key):
                active_tab[0] = key
                for k, b in tab_buttons.items():
                    b.setStyleSheet(self._tab_style(k == key))
                _apply_filters()

            for key, _ in TABS:
                tab_buttons[key].clicked.connect(
                    lambda checked=False, k=key: _on_tab(k)
                )

            search.textChanged.connect(lambda _: _apply_filters())

            # Renderizado inicial
            _apply_filters()
            win.showMaximized()

        except Exception as e:
            print(f"❌ Error mostrando interfaz de logs: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self.parent, "Error", f"Error iniciando logs:\n{e}")
