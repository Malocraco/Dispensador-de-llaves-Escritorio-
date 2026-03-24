#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
schedule_interface.py
- Interfaz para visualizar la programación de instructores
- Diseño moderno "Web-like" con tarjetas y filtros
"""

from datetime import datetime, date
from typing import List, Dict, Any, Optional
import threading
import time

from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QScrollArea, QFrame, QMessageBox, QDateEdit, QSizePolicy
)
from PySide6.QtCore import Qt, QDate, QTimer, QObject, Signal, QSize
from PySide6.QtGui import QIcon, QFont, QPixmap, QColor

from src.infra.api.client import ApiClient
from src.utils.db_utils import get_daily_programming_from_db
from src.interfaces.dialog_utils import CleanCloseDialog
from src.config.settings import settings

class ScheduleInterface(QObject):
    """Interfaz de programación de instructores (Qt)."""
    
    # Señal para comunicar hilo de fondo con UI
    data_ready = Signal(list, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.window: Optional[QDialog] = None
        self.schedule_data: List[Dict[str, Any]] = []
        self.filtered_data: List[Dict[str, Any]] = []
        self.search_text: str = ""
        self.current_date: date = date.today()
        
        # Conectar señal
        self.data_ready.connect(self._on_data_loaded)
        
        # API Client
        self.api_client = ApiClient()

        # UI Components
        self.date_edit: Optional[QDateEdit] = None
        self.search_entry: Optional[QLineEdit] = None
        self.scroll_area_layout: Optional[QVBoxLayout] = None
        self.count_label: Optional[QLabel] = None
        self.loading_label: Optional[QLabel] = None
        self.scroll_content: Optional[QWidget] = None

    def show_schedule_interface(self):
        """Muestra la interfaz de programación"""
        if self.window is not None:
            try:
                self.window.raise_()
                self.window.activateWindow()
                return
            except Exception:
                pass

        # Crear ventana
        self.window = CleanCloseDialog(self.parent)
        self.window.setWindowTitle("Programación de Instructores - SICEFA")
        self.window.setModal(False)
        self.window.showFullScreen()
        
        # Estilos base
        self.window.setStyleSheet("""
            QDialog {
                background-color: #F3F4F6;
            }
            QLabel {
                font-family: 'Segoe UI', sans-serif;
            }
        """)

        self._create_interface(self.window)
        
        # Cargar datos iniciales
        QTimer.singleShot(100, self._load_data)

    def _create_interface(self, win: QDialog):
        layout = QVBoxLayout(win)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        # === Header ===
        header_widget = QWidget()
        header_widget.setStyleSheet("background-color: white; border-radius: 12px; border: 1px solid #E5E7EB;")
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(24, 20, 24, 20)
        
        # Icono y Título
        title_container = QHBoxLayout()
        icon_label = QLabel("📅")
        icon_label.setStyleSheet("font-size: 32px; margin-right: 10px;")
        
        title_text = QLabel("Sistema de Programación")
        title_text.setStyleSheet("font-size: 24px; font-weight: bold; color: #111827;")
        
        title_container.addWidget(icon_label)
        title_container.addWidget(title_text)
        title_container.addStretch()
        
        header_layout.addLayout(title_container)
        
        # Fecha Actual
        date_label = QLabel(self.current_date.strftime("%d/%m/%Y"))
        date_label.setStyleSheet("font-size: 16px; color: #6B7280; font-weight: 500;")
        header_layout.addWidget(date_label)
        
        layout.addWidget(header_widget)

        # === Controls ===
        controls_widget = QWidget()
        controls_widget.setStyleSheet("background-color: white; border-radius: 12px; border: 1px solid #E5E7EB;")
        controls_layout = QHBoxLayout(controls_widget)
        controls_layout.setContentsMargins(24, 20, 24, 20)
        controls_layout.setSpacing(16)

        # Label Buscar
        lbl_search = QLabel("Buscar:")
        lbl_search.setStyleSheet("font-weight: 600; color: #374151;")
        controls_layout.addWidget(lbl_search)

        # Input Buscar
        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText("Buscar por instructor, ambiente, programa o día...")
        self.search_entry.setStyleSheet("""
            QLineEdit {
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 8px 12px;
                color: #1F2937;
                background-color: white;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #2563EB;
            }
        """)
        self.search_entry.textChanged.connect(self._on_search_changed)
        controls_layout.addWidget(self.search_entry, 1) # Expandible

        # Botón Actualizar
        btn_refresh = QPushButton("Actualizar")
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: white;
                border-radius: 6px;
                padding: 8px 20px;
                font-weight: 600;
                border: none;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)
        btn_refresh.clicked.connect(self._load_data)
        controls_layout.addWidget(btn_refresh)

        # Botón Limpiar
        btn_clear = QPushButton("Limpiar")
        btn_clear.setCursor(Qt.PointingHandCursor)
        btn_clear.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #374151;
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #F3F4F6;
            }
        """)
        btn_clear.clicked.connect(lambda: self.search_entry.clear())
        controls_layout.addWidget(btn_clear)

        layout.addWidget(controls_widget)

        # === Content Area ===
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: transparent; border: none;")
        
        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background-color: transparent;")
        self.scroll_area_layout = QVBoxLayout(self.scroll_content)
        self.scroll_area_layout.setSpacing(12)
        self.scroll_area_layout.setAlignment(Qt.AlignTop)
        
        scroll.setWidget(self.scroll_content)
        layout.addWidget(scroll, 1) # Expandible

        # Loading Indicator (inicialmente oculto)
        self.loading_label = QLabel("Cargando programación...")
        self.loading_label.setAlignment(Qt.AlignCenter)
        self.loading_label.setStyleSheet("color: #6B7280; font-size: 18px; margin-top: 40px;")
        self.loading_label.hide()
        
        # Footer con conteo
        footer_layout = QHBoxLayout()
        self.count_label = QLabel("0 instructores programados")
        self.count_label.setStyleSheet("color: #6B7280; font-size: 14px;")
        footer_layout.addWidget(self.count_label)
        footer_layout.addStretch()
        
        layout.addLayout(footer_layout)

    def _on_search_changed(self, text):
        self.search_text = text.lower()
        self._apply_filters()

    def _load_data(self):
        """Carga datos desde API o BD"""
        self._clear_list()
        self._show_loading(True)
        
        # Iniciar hilo
        threading.Thread(target=self._fetch_data_thread, daemon=True).start()

    def _fetch_data_thread(self):
        day_str = self.current_date.strftime("%Y-%m-%d")
        data = []
        source = "DB"

        # 1. Intentar API
        try:
            if settings.USE_API:
                response = self.api_client.get_daily_programming(day_str)
                if response and response.get("status") == "ok":
                    raw_data = response.get("data", [])
                    source = "API"
                    # Normalizar datos de API
                    for raw_item in raw_data:
                        # API puede devolver start_date, start_time o hora_inicio
                        start = raw_item.get("start_time") or raw_item.get("start_date") or raw_item.get("hora_inicio")
                        end = raw_item.get("end_time") or raw_item.get("end_date") or raw_item.get("hora_fin")
                        
                        item = {
                            "name": raw_item.get("name", "Sin Nombre").upper(),
                            "environment": raw_item.get("environment") or raw_item.get("ambiente") or "Sin ambiente",
                            "start_time": str(start) if start else None,
                            "end_time": str(end) if end else None,
                            "program_name": raw_item.get("program_name", "Formación"),
                            "email": raw_item.get("email", ""),
                            "phone": raw_item.get("phone", "")
                        }
                        data.append(item)
        except Exception as e:
            print(f"⚠️ Error API: {e}")

        # 2. Fallback BD
        if not data:
            try:
                # Mapear resultados de BD formato API
                db_rows = get_daily_programming_from_db(day_str)
                for row in db_rows:
                    # Construir item compatible
                    full_name = f"{row.get('first_name', '')} {row.get('first_last_name', '')} {row.get('second_last_name', '') or ''}".strip()
                    startTime = row.get("start_time")
                    endTime = row.get("end_time")
                    
                    item = {
                        "name": full_name,
                        "environment": row.get("environment_name") or "Sin ambiente",
                        "start_time": str(startTime) if startTime else None,
                        "end_time": str(endTime) if endTime else None,
                        "program_name": row.get("program_name") or "Formación Titulada",
                        "email": row.get("email", ""),
                        "phone": row.get("phone", "")
                    }
                    data.append(item)
                source = "DB"
            except Exception as e:
                print(f"❌ Error BD: {e}")
        
        # Emitir señal con los datos
        self.data_ready.emit(data, source)

    def _format_time(self, time_val: Any) -> str:
        """Convierte 'HH:MM:SS' o timedelta a 'h:mm AM/PM'"""
        if not time_val:
            return "--:--"
        
        try:
            s = str(time_val)
            # Manejar '0 days 08:00:00' de timedelta str
            if "day" in s:
                s = s.split()[-1]
            
            # Parsear HH:MM:SS (o HH:MM)
            parts = s.split(':')
            if len(parts) >= 2:
                h = int(parts[0])
                m = int(parts[1])
                
                suffix = "AM"
                if h >= 12:
                    suffix = "PM"
                    if h > 12:
                        h -= 12
                if h == 0:
                    h = 12
                
                return f"{h}:{m:02d} {suffix}"
            return s
        except Exception:
            return str(time_val)

    def _on_data_loaded(self, data, source):
        """Slot que se ejecuta en el hilo principal cuando los datos están listos"""
        self.schedule_data = data
        self._show_loading(False)
        self._apply_filters()
        
        if not data:
             QMessageBox.information(self.window, "Información", f"No se encontró programación para el día {self.current_date.strftime('%d/%m/%Y')}.")

    def _apply_filters(self):
        """Filtra y renderiza los datos"""
        self._clear_list()
        
        self.filtered_data = []
        for item in self.schedule_data:
            search_str = f"{item.get('name', '')} {item.get('environment', '')} {item.get('program_name', '')}".lower()
            if not self.search_text or self.search_text in search_str:
                self.filtered_data.append(item)
        
        for item in self.filtered_data:
            card = self._create_card(item)
            self.scroll_area_layout.addWidget(card)
            
        # Espaciador al final para empujar contenido arriba
        if self.filtered_data:
             spacer = QWidget()
             spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
             self.scroll_area_layout.addWidget(spacer)
             
        self.count_label.setText(f"{len(self.filtered_data)} instructores programados")

    def _clear_list(self):
        """Limpia el área de scroll"""
        if self.scroll_area_layout:
            while self.scroll_area_layout.count():
                child = self.scroll_area_layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()

    def _show_loading(self, show: bool):
        """Muestra u oculta indicador de carga"""
        if show:
            # Si el label no está en layout, agregarlo temporalmente?
            # Mejor usar un label superpuesto o simplemente limpiar y poner el label
            pass 
            # Implementación simple: mostrar un toast o cambiar cursor.
            # O usar el label creado en init
            if self.loading_label:
                # Hack simple: Ponerlo en el layout
                self.scroll_area_layout.addWidget(self.loading_label)
                self.loading_label.show()
        else:
            if self.loading_label:
                self.loading_label.hide()
                # Remover del layout para que no estorbe
                self.scroll_area_layout.removeWidget(self.loading_label)

    def _create_card(self, item: Dict[str, Any]) -> QWidget:
        """Crea una tarjeta para un instructor"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E5E7EB;
                border-radius: 8px;
            }
            QFrame:hover {
                border: 1px solid #2563EB;
            }
        """)
        # card.setFixedHeight(100) # Altura fija o dinámica
        
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(16)
        
        # Avatar (Placeholder)
        avatar = QLabel()
        avatar.setFixedSize(48, 48)
        avatar.setStyleSheet("background-color: #DBEAFE; color: #1E40AF; border-radius: 24px; font-weight: bold; font-size: 18px;")
        avatar.setAlignment(Qt.AlignCenter)
        initials = "".join([n[0] for n in item.get('name', 'NN').split()[:2]]).upper()
        avatar.setText(initials)
        card_layout.addWidget(avatar)
        
        # Info Principal
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        name_lbl = QLabel(item.get('name', 'Sin Nombre'))
        name_lbl.setStyleSheet("font-weight: bold; font-size: 16px; color: #111827; border: none;")
        info_layout.addWidget(name_lbl)
        
        prog_lbl = QLabel(item.get('program_name', ''))
        prog_lbl.setStyleSheet("color: #6B7280; font-size: 13px; border: none;")
        info_layout.addWidget(prog_lbl)
        
        card_layout.addLayout(info_layout, 1) # Expand
        
        # Detalles Píldoras
        details_layout = QVBoxLayout()
        details_layout.setSpacing(6)
        details_layout.setAlignment(Qt.AlignRight)
        
        # Ambiente Pill
        env_lbl = QLabel(f"📍 {item.get('environment', 'Sin ambiente')}")
        env_lbl.setStyleSheet("""
            background-color: #FEF3C7; color: #92400E; 
            padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: 600; border: none;
        """)
        details_layout.addWidget(env_lbl, 0, Qt.AlignRight)
        
        # Hora Pill
        start = self._format_time(item.get('start_time'))
        end = self._format_time(item.get('end_time'))
        time_lbl = QLabel(f"⏰ {start} - {end}")
        time_lbl.setStyleSheet("""
            background-color: #E0E7FF; color: #3730A3;
            padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: 600; border: none;
        """)
        details_layout.addWidget(time_lbl, 0, Qt.AlignRight)
        
        card_layout.addLayout(details_layout)
        
        return card
