#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fingerprint_registration_interface.py
- Interfaz de registro de huellas digitales (PySide6)
- Filtrado por tipo de personal y diseño optimizado para pantallas pequeñas
"""

from typing import List, Dict, Any, Optional, Deque
from collections import deque
import threading
import time
import asyncio
from datetime import datetime
from queue import Queue, Empty

from PySide6.QtWidgets import (
    QDialog, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QScrollArea, QFrame, QMessageBox
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFontMetrics
from PySide6.QtGui import QFontMetrics

from src.utils.db_utils import async_get_people, async_stream_people, get_all_personal, get_personal_types
from src.core.desktop_alerts import desktop_alert_system
from src.core.biometric_interface import biometric_interface
from src.utils.utils import log_file
from src.interfaces.dialog_utils import CleanCloseDialog


class FingerprintRegistrationInterface:
    """Interfaz de registro de huellas digitales responsive (Qt)."""

    def __init__(self, parent=None):
        self.parent = parent
        self.window: Optional[QDialog] = None
        self.personal_data: List[Dict[str, Any]] = []
        self.filtered_data: List[Dict[str, Any]] = []
        self.current_personal_type: str = "TODOS"
        self.search_text: str = ""
        self.scanning: bool = False
        self.loading_thread: Optional[threading.Thread] = None
        self.loading_placeholder: Optional[QLabel] = None
        self.render_queue: Deque[Dict[str, Any]] = deque()
        self.render_scheduled: bool = False
        self.render_batch_size: int = 40
        self.pending_batches: "Queue[tuple[list[Dict[str, Any]], int] | tuple[str, int]]" = Queue()
        self.poll_timer: Optional[QTimer] = None

        # Configuración para pantalla TFT 7 pulgadas
        self.screen_width = 800
        self.screen_height = 480
        self.font_size_small = 10
        self.font_size_medium = 12
        self.font_size_large = 16
        self.font_size_xlarge = 20

        # Paginación
        self.current_page: int = 1
        self.records_per_page: int = 10
        self.total_pages: int = 1

        # Widgets que se llenan en _create_interface
        self.type_combo: Optional[QComboBox] = None
        self.search_entry: Optional[QLineEdit] = None
        self.status_label: Optional[QLabel] = None
        self.count_label: Optional[QLabel] = None
        self.scroll_area_widget: Optional[QWidget] = None
        self.scroll_area_layout: Optional[QVBoxLayout] = None
        self.pagination_widget: Optional[QWidget] = None
        self.prev_button: Optional[QPushButton] = None
        self.next_button: Optional[QPushButton] = None
        self.page_label: Optional[QLabel] = None

    def show_fingerprint_registration(self):
        """Muestra la interfaz de registro de huellas"""
        if self.window is not None:
            try:
                self.window.raise_()
                self.window.activateWindow()
                return
            except Exception:
                pass

        # Colores profesionales Tailwind CSS
        PRIMARY_COLOR = "#2563EB"
        BG_LIGHT_HTML = "#F9FAFB"
        TEXT_GRAY_DARK = "#1F2937"
        TEXT_GRAY_LIGHT = "#6B7280"
        BORDER_COLOR = "#E5E7EB"
        CARD_BG = "#ffffff"
        
        # Crear ventana como QDialog no modal en pantalla completa real
        self.window = CleanCloseDialog(self.parent)
        self.window.setWindowTitle("Registro de Huellas - Sistema de Dispensación Biométrica")
        self.window.setModal(False)
        
        # PANTALLA COMPLETA REAL (sin barra de tareas de Windows)
        self.window.showFullScreen()
        
        self.window.setModal(False)
        self.window.setStyleSheet(f"background-color: {BG_LIGHT_HTML};")

        # Construir UI
        self._create_interface(self.window)

        # Inicializar lector biométrico y cargar datos
        self._initialize_biometric_scanner()
        self._ensure_poll_timer()
        self._load_personal_data()

        # Mostrar (ya está maximizada)
        self.window.finished.connect(self._on_closed)
        print("✅ Interfaz de registro de huellas mostrada en pantalla completa")

    def _create_interface(self, win: QDialog):
        # Colores profesionales Tailwind CSS
        PRIMARY_COLOR = "#2563EB"
        BG_LIGHT_HTML = "#F9FAFB"
        TEXT_GRAY_DARK = "#1F2937"
        TEXT_GRAY_LIGHT = "#6B7280"
        BORDER_COLOR = "#E5E7EB"
        CARD_BG = "#ffffff"
        
        root = QVBoxLayout(win)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Main content
        main_content = QWidget(win)
        main_content.setStyleSheet(f"background-color: {BG_LIGHT_HTML};")
        main_layout = QVBoxLayout(main_content)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(24)
        
        # Título principal centrado
        title_container = QWidget(main_content)
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(8)
        title_layout.setAlignment(Qt.AlignCenter)
        
        main_title = QLabel("Registro de Huellas", title_container)
        main_title.setAlignment(Qt.AlignCenter)
        main_title.setStyleSheet(
            f"color: {TEXT_GRAY_DARK}; "
            f"font-size: 36px; "
            f"font-weight: 900; "
            f"font-family: 'Public Sans', 'Segoe UI', Arial, sans-serif; "
            f"line-height: 1.2;"
        )
        main_title.setWordWrap(False)
        title_layout.addWidget(main_title)
        
        subtitle_main = QLabel("Gestionar huellas digitales del personal", title_container)
        subtitle_main.setAlignment(Qt.AlignCenter)
        subtitle_main.setStyleSheet(
            f"color: {TEXT_GRAY_LIGHT}; "
            f"font-size: 16px; "
            f"font-weight: 400; "
            f"font-family: 'Public Sans', 'Segoe UI', Arial, sans-serif;"
        )
        subtitle_main.setWordWrap(False)
        title_layout.addWidget(subtitle_main)
        
        main_layout.addWidget(title_container)

        # Controls (tipo + búsqueda + check)
        controls_container = QWidget(main_content)
        controls_container.setStyleSheet(f"background-color: {CARD_BG}; border: 1px solid {BORDER_COLOR}; border-radius: 12px; padding: 20px;")
        controls = QHBoxLayout(controls_container)
        controls.setContentsMargins(0, 0, 0, 0)
        controls.setSpacing(16)
        
        type_label = QLabel("Tipo de Personal:", controls_container)
        type_label.setStyleSheet(
            f"color: {TEXT_GRAY_DARK}; "
            f"font-size: 14px; "
            f"font-weight: 700;"
        )
        type_label.setWordWrap(False)
        self.type_combo = QComboBox(controls_container)
        self.type_combo.setStyleSheet(
            f"background-color: {BG_LIGHT_HTML}; "
            f"border: 1px solid {BORDER_COLOR}; "
            f"border-radius: 8px; "
            f"padding: 8px 12px; "
            f"font-size: 14px; "
            f"color: {TEXT_GRAY_DARK}; "
            f"QComboBox::drop-down {{ border: none; }} "
            f"QComboBox QAbstractItemView {{ background-color: {CARD_BG}; color: {TEXT_GRAY_DARK}; border: 1px solid {BORDER_COLOR}; border-radius: 8px; }}"
        )
        self.type_combo.currentIndexChanged.connect(self._on_type_changed)
        controls.addWidget(type_label)
        controls.addWidget(self.type_combo)

        search_label = QLabel("Buscar:", controls_container)
        search_label.setStyleSheet(
            f"color: {TEXT_GRAY_DARK}; "
            f"font-size: 14px; "
            f"font-weight: 700;"
        )
        search_label.setWordWrap(False)
        self.search_entry = QLineEdit(controls_container)
        self.search_entry.setPlaceholderText("Nombre o documento…")
        self.search_entry.setStyleSheet(
            f"background-color: {BG_LIGHT_HTML}; "
            f"border: 1px solid {BORDER_COLOR}; "
            f"border-radius: 8px; "
            f"padding: 8px 12px; "
            f"font-size: 14px; "
            f"color: {TEXT_GRAY_DARK}; "
            f"selection-background-color: {PRIMARY_COLOR}; "
            f"selection-color: white;"
        )
        self.search_entry.textChanged.connect(self._on_search_changed)
        controls.addWidget(search_label)
        controls.addWidget(self.search_entry, 1)
        
        main_layout.addWidget(controls_container)

        # Content area (scroll)
        scroll = QScrollArea(main_content)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet(f"background-color: transparent; border: none;")
        scroll.setFrameShape(QFrame.NoFrame)
        self.scroll_area_widget = QWidget()
        self.scroll_area_widget.setStyleSheet(f"background-color: transparent;")
        self.scroll_area_layout = QVBoxLayout(self.scroll_area_widget)
        self.scroll_area_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_area_layout.setSpacing(12)
        scroll.setWidget(self.scroll_area_widget)
        main_layout.addWidget(scroll, 1)

        # Controles de paginación
        pagination_container = QWidget(main_content)
        pagination_container.setStyleSheet(f"background-color: {CARD_BG}; border: 1px solid {BORDER_COLOR}; border-radius: 12px; padding: 16px;")
        pagination_layout = QHBoxLayout(pagination_container)
        pagination_layout.setContentsMargins(0, 0, 0, 0)
        pagination_layout.setSpacing(16)
        
        self.prev_button = QPushButton("◀ Anterior", pagination_container)
        self.prev_button.setCursor(Qt.PointingHandCursor)
        self.prev_button.setStyleSheet(
            f"background-color: {PRIMARY_COLOR}; "
            f"color: white; "
            f"border: none; "
            f"border-radius: 8px; "
            f"padding: 10px 20px; "
            f"font-size: 14px; "
            f"font-weight: 700;"
        )
        self.prev_button.clicked.connect(self._go_to_previous_page)
        self.prev_button.setEnabled(False)
        
        self.page_label = QLabel("Página 1 de 1", pagination_container)
        self.page_label.setAlignment(Qt.AlignCenter)
        self.page_label.setStyleSheet(
            f"color: {TEXT_GRAY_DARK}; "
            f"font-size: 14px; "
            f"font-weight: 600;"
        )
        self.page_label.setWordWrap(False)
        
        self.next_button = QPushButton("Siguiente ▶", pagination_container)
        self.next_button.setCursor(Qt.PointingHandCursor)
        self.next_button.setStyleSheet(
            f"background-color: {PRIMARY_COLOR}; "
            f"color: white; "
            f"border: none; "
            f"border-radius: 8px; "
            f"padding: 10px 20px; "
            f"font-size: 14px; "
            f"font-weight: 700;"
        )
        self.next_button.clicked.connect(self._go_to_next_page)
        self.next_button.setEnabled(False)
        
        pagination_layout.addWidget(self.prev_button)
        pagination_layout.addStretch()
        pagination_layout.addWidget(self.page_label)
        pagination_layout.addStretch()
        pagination_layout.addWidget(self.next_button)
        
        self.pagination_widget = pagination_container
        main_layout.addWidget(pagination_container)

        # Footer (status + count)
        footer = QWidget(main_content)
        footer.setStyleSheet(f"background-color: {CARD_BG}; border: 1px solid {BORDER_COLOR}; border-radius: 12px; padding: 16px;")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(0, 0, 0, 0)
        footer_layout.setSpacing(16)
        
        self.status_label = QLabel("Listo para registrar huellas", footer)
        self.status_label.setStyleSheet(
            f"color: {TEXT_GRAY_LIGHT}; "
            f"font-size: 14px; "
            f"font-weight: 400;"
        )
        self.status_label.setWordWrap(False)
        
        self.count_label = QLabel("0 registros", footer)
        self.count_label.setStyleSheet(
            f"color: {PRIMARY_COLOR}; "
            f"font-size: 14px; "
            f"font-weight: 700;"
        )
        self.count_label.setWordWrap(False)
        
        footer_layout.addWidget(self.status_label)
        footer_layout.addStretch()
        footer_layout.addWidget(self.count_label)
        
        main_layout.addWidget(footer)
        root.addWidget(main_content, 1)

    def _initialize_biometric_scanner(self):
        try:
            self._update_status("Conectando al lector biométrico...")

            def connect_scanner():
                try:
                    if biometric_interface.test_com3_connection():
                        QTimer.singleShot(0, lambda: self._update_status("✅ Lector biométrico conectado en COM3"))
                        print("✅ Lector biométrico inicializado correctamente en COM3")
                    elif biometric_interface.connect():
                        QTimer.singleShot(0, lambda: self._update_status("✅ Lector biométrico conectado"))
                        print("✅ Lector biométrico inicializado correctamente")
                    else:
                        def show_warn():
                            self._update_status("⚠️ Lector biométrico no disponible")
                            QMessageBox.warning(self.window, "Advertencia",
                                                "Lector biométrico no disponible. Algunas funciones pueden estar limitadas.\n\n"
                                                "Posibles soluciones:\n"
                                                "• Verifique que el lector esté conectado por USB en COM3\n"
                                                "• Compruebe que el puerto COM3 esté disponible\n"
                                                "• Instale los drivers del lector\n"
                                                "• Asegúrese de que el lector esté encendido\n"
                                                "• Use el botón 🔌 para intentar reconectar")
                        QTimer.singleShot(0, show_warn)
                        print("⚠️ Lector biométrico no pudo conectarse")
                except Exception as e:
                    err = f"Error conectando lector: {e}"
                    print(f"❌ {err}")
                    QTimer.singleShot(0, lambda: self._update_status("❌ Error conectando lector"))
                    QTimer.singleShot(0, lambda: QMessageBox.critical(self.window, "Error de Conexión", err))

            threading.Thread(target=connect_scanner, daemon=True).start()
        except Exception as e:
            print(f"❌ Error inicializando lector biométrico: {e}")
            self._update_status("⚠️ Error inicializando lector biométrico")

    def _load_personal_data(self):
        try:
            # Cargar tipos de personal desde la base de datos
            try:
                personal_types = get_personal_types()
                type_names = ["TODOS"]
                # Agregar tipos únicos desde la base de datos
                for pt in personal_types:
                    type_name = pt.get("nombre", "")
                    if type_name and type_name not in type_names:
                        type_names.append(type_name)
                # Si no hay tipos, agregar "PEOPLE" como fallback
                if len(type_names) == 1:
                    type_names.append("PEOPLE")
            except Exception as e:
                print(f"⚠️ Error cargando tipos de personal: {e}")
                type_names = ["TODOS", "PEOPLE"]
            
            self.type_combo.clear()
            self.type_combo.addItems(type_names)

            # Reiniciar y lanzar carga asíncrona en lotes
            self.personal_data = []
            self.filtered_data = []
            self.render_queue.clear()
            self.current_page = 1  # Resetear a página 1
            self._show_loading_placeholder()
            self._update_count()
            self._update_status("Cargando personal (tabla people) en segundo plano…")
            self._start_people_loader()
        except Exception as e:
            error_msg = f"Error cargando datos: {e}"
            print(f"❌ {error_msg}")
            log_file(f"❌ {error_msg}")
            QMessageBox.critical(self.window, "Error de Conexión", f"Error de conexión a la base de datos:\n\n{e}")

    def _show_loading_placeholder(self):
        """Muestra un placeholder mientras llegan los lotes asíncronos."""
        if not self.scroll_area_layout:
            return
        self._clear_person_cards()
        placeholder = QLabel("Cargando registros…")
        placeholder.setAlignment(Qt.AlignCenter)
        placeholder.setStyleSheet(
            "color: #617289; font-size: 14px; font-weight: 600; padding: 24px;"
        )
        placeholder.setWordWrap(False)
        self.scroll_area_layout.addWidget(placeholder)
        self.loading_placeholder = placeholder

    def _clear_person_cards(self):
        """Limpia las tarjetas del layout de scroll."""
        self.render_scheduled = False
        self.render_queue.clear()
        if not self.scroll_area_layout:
            return
        while self.scroll_area_layout.count():
            child = self.scroll_area_layout.takeAt(0)
            widget = child.widget()
            if widget is not None:
                widget.deleteLater()

    def _start_people_loader(self):
        """Arranca el hilo que consume la BD en modo streaming."""
        if self.loading_thread and self.loading_thread.is_alive():
            return
        self.loading_thread = threading.Thread(target=self._load_people_stream_thread, daemon=True)
        self.loading_thread.start()

    def _load_people_stream_thread(self):
        """Hilo de fondo que ejecuta el loop async para traer todos los registros."""
        loop = None
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self._load_people_streaming())
        except Exception as e:
            err = f"Error cargando people en streaming: {e}"
            print(f"❌ {err}")
            log_file(f"❌ {err}")
            self.pending_batches.put(("error", 0))
        finally:
            try:
                if loop is not None:
                    loop.close()
            except Exception:
                pass

    async def _load_people_streaming(self, batch_size: int = 800):
        """
        Consume la tabla `people` en lotes asíncronos para evitar congelar la UI.
        """
        total_loaded = 0
        try:
            async for batch in async_stream_people(batch_size=batch_size):
                mapped = self._map_people_rows(batch)
                if not mapped:
                    continue
                total_loaded += len(mapped)
                # Pasar lote al hilo de UI mediante cola segura
                self.pending_batches.put((mapped, total_loaded))
                await asyncio.sleep(0)  # cede control para no bloquear
            # Señal de finalización
            self.pending_batches.put(("done", total_loaded))
            log_file(f"✅ Datos cargados correctamente: {total_loaded} registros")
        except Exception as e:
            err = f"Error en carga streaming: {e}"
            print(f"❌ {err}")
            log_file(f"❌ {err}")
            self.pending_batches.put(("error", 0))

    def _append_people_batch(self, batch: List[Dict[str, Any]], total_loaded: Optional[int] = None):
        """Agrega un lote ya mapeado a la UI sin bloquearla."""
        if not batch:
            return
        if self.loading_placeholder is not None and self.scroll_area_layout is not None:
            self.scroll_area_layout.removeWidget(self.loading_placeholder)
            self.loading_placeholder.deleteLater()
            self.loading_placeholder = None

        self.personal_data.extend(batch)
        # Aplicar filtros y actualizar la lista paginada
        self.filtered_data = [p for p in self.personal_data if self._person_matches_filters(p)]
        
        # Si es la primera carga o estamos en página 1, actualizar la vista
        if self.current_page == 1 or total_loaded is not None:
            self._update_personal_list()

        if total_loaded is not None:
            self._update_status(f"Cargando registros... {total_loaded}")
        
        self._update_count()

    def _schedule_render(self):
        """Programa un render incremental usando singleShot para no bloquear."""
        if self.render_scheduled:
            return
        self.render_scheduled = True
        QTimer.singleShot(0, self._render_next_chunk)

    def _render_next_chunk(self):
        """Renderiza un pequeño lote de tarjetas en cada tick."""
        if self.loading_placeholder is not None and self.scroll_area_layout is not None:
            self.scroll_area_layout.removeWidget(self.loading_placeholder)
            self.loading_placeholder.deleteLater()
            self.loading_placeholder = None

        processed = 0
        while self.render_queue and processed < self.render_batch_size:
            person = self.render_queue.popleft()
            self._create_person_card(person)
            processed += 1

        # Volver a programar si quedan elementos
        if self.render_queue:
            QTimer.singleShot(0, self._render_next_chunk)
        else:
            self.render_scheduled = False

        if processed:
            self._update_count()

    def _ensure_poll_timer(self):
        """Timer en el hilo de UI para drenar la cola proveniente del hilo de carga."""
        if self.poll_timer is None:
            self.poll_timer = QTimer()
            self.poll_timer.setInterval(30)  # ms
            self.poll_timer.timeout.connect(self._drain_pending_batches)
        if not self.poll_timer.isActive():
            self.poll_timer.start()

    def _drain_pending_batches(self):
        """Consume lotes ya descargados y los pasa al render incremental."""
        drained = False
        try:
            while True:
                item = self.pending_batches.get_nowait()
                drained = True
                if isinstance(item, tuple) and len(item) == 2 and isinstance(item[0], str):
                    # señales de control
                    signal, total = item
                    if signal == "done":
                        if total == 0:
                            self._show_no_data()
                        else:
                            # Aplicar filtros finales y actualizar vista
                            self.filtered_data = [p for p in self.personal_data if self._person_matches_filters(p)]
                            self.current_page = 1  # Resetear a página 1 cuando termina la carga
                            self._update_personal_list()
                            self._update_status(f"✅ Datos cargados ({total} registros)")
                    elif signal == "error":
                        self._update_status("❌ Error cargando datos")
                        QMessageBox.critical(
                            self.window,
                            "Error de Conexión",
                            "Error al cargar datos en streaming.\n\nVerifique la conexión a la base de datos.",
                        )
                    continue
                # item esperado: (batch, total_loaded)
                if isinstance(item, tuple) and len(item) == 2:
                    batch, total_loaded = item
                    self._append_people_batch(list(batch), total_loaded)
        except Empty:
            pass
        finally:
            if drained:
                self._update_count()

    def _person_matches_filters(self, person: Dict[str, Any]) -> bool:
        """Evalúa si una persona cumple los filtros actuales."""
        if self.current_personal_type != "TODOS":
            if person.get("tipo_personal_nombre") != self.current_personal_type:
                return False
        if self.search_text:
            searchable = (
                f"{person.get('nombres', '')} {person.get('apellidos', '')} "
                f"{person.get('documento_numero', '')}"
            ).lower()
            if self.search_text not in searchable:
                return False
        return True

    def _show_no_data(self):
        """Presenta el estado sin datos cuando no llegan registros."""
        self.filtered_data = []
        self.personal_data = []
        self.render_queue.clear()
        self.current_page = 1
        self._clear_person_cards()
        if self.scroll_area_layout:
            no_data = QLabel("No se encontraron registros")
            no_data.setAlignment(Qt.AlignCenter)
            no_data.setStyleSheet(
                "color: #617289; font-size: 16px; font-weight: 400; padding: 40px;"
            )
            no_data.setWordWrap(False)
            self.scroll_area_layout.addWidget(no_data)
        self._update_pagination_controls()
        self._update_status("❌ No se encontraron registros")

    def _map_people_rows(self, people: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normaliza filas de `people` al formato de la UI."""
        mapped: List[Dict[str, Any]] = []
        for row in people or []:
            mapped.append(
                {
                    "id": row.get("id"),
                    "tipo_personal_nombre": "PEOPLE",
                    "documento_tipo": row.get("document_type") or "",
                    "documento_numero": row.get("document_number") or "",
                    "nombres": row.get("first_name") or "",
                    "apellidos": " ".join(
                        [p for p in [row.get("first_last_name"), row.get("second_last_name")] if p]
                    ),
                    "email": row.get("personal_email")
                    or row.get("sena_email")
                    or row.get("misena_email")
                    or "",
                    "huella_digital": row.get("biometric_code"),
                    "fecha_registro_huella": row.get("updated_at") or row.get("created_at"),
                }
            )
        return mapped

    def _get_all_personal(self) -> List[Dict[str, Any]]:
        """
        Obtiene personas desde la tabla `personal` (sistema_llaves_v2).
        Si no hay datos, intenta obtener desde `people` (SICEFA) como fallback.
        """
        # Intentar primero con la tabla personal (sistema_llaves_v2)
        try:
            personal = get_all_personal(limit=500)
            if personal:
                # Debug: ver estructura del primer registro
                if personal:
                    print(f"🔍 DEBUG - Estructura del primer registro de 'personal':")
                    print(f"  Keys: {list(personal[0].keys())}")
                    print(f"  Primer registro: {personal[0]}")
                
                # Mapear datos de personal directamente (ya tienen el formato correcto)
                mapped: List[Dict[str, Any]] = []
                for row in personal:
                    # Asegurar que todos los campos existan, incluso si están vacíos
                    mapped.append(
                        {
                            "id": row.get("id") or row.get("ID") or 0,
                            "tipo_personal_nombre": row.get("tipo_personal_nombre") or row.get("tipo_personal_nombre") or "SIN TIPO",
                            "documento_tipo": str(row.get("documento_tipo") or row.get("documento_tipo") or ""),
                            "documento_numero": str(row.get("documento_numero") or row.get("documento_numero") or ""),
                            "nombres": str(row.get("nombres") or row.get("nombres") or ""),
                            "apellidos": str(row.get("apellidos") or row.get("apellidos") or ""),
                            "email": str(row.get("email") or row.get("email") or ""),
                            "huella_digital": row.get("huella_digital"),
                            "fecha_registro_huella": row.get("fecha_registro_huella"),
                        }
                    )
                print(f"✅ Cargados {len(mapped)} registros desde tabla 'personal'")
                if mapped:
                    print(f"🔍 DEBUG - Primer registro mapeado: {mapped[0]}")
                return mapped
        except Exception as e:
            print(f"⚠️ Error obteniendo personal: {e}")
        
        # Fallback: intentar con la tabla people (SICEFA)
        try:
            people = asyncio.run(async_get_people(limit=500))
        except RuntimeError:
            # Si ya hay un loop en marcha, ejecutamos en un loop nuevo en un hilo auxiliar.
            people = []
            def _runner():
                nonlocal people
                people = asyncio.new_event_loop().run_until_complete(async_get_people(limit=500))
            t = threading.Thread(target=_runner)
            t.start()
            t.join()
        except Exception as e:
            print(f"❌ Error obteniendo people: {e}")
            return []

        mapped: List[Dict[str, Any]] = self._map_people_rows(people)
        if mapped:
            print(f"✅ Cargados {len(mapped)} registros desde tabla 'people' (fallback)")
        return mapped

    def _on_type_changed(self, index: int):
        self.current_personal_type = self.type_combo.currentText()
        self._apply_filters()

    def _on_search_changed(self, text: str):
        self.search_text = text.lower()
        self._apply_filters()

    def _apply_filters(self):
        self.filtered_data = [p for p in self.personal_data if self._person_matches_filters(p)]
        # Resetear a página 1 cuando cambian los filtros
        self.current_page = 1
        self._update_personal_list()
        self._update_count()
    
    def _go_to_previous_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self._update_personal_list()
            self._update_count()
    
    def _go_to_next_page(self):
        total_records = len(self.filtered_data)
        self.total_pages = max(1, (total_records + self.records_per_page - 1) // self.records_per_page)
        if self.current_page < self.total_pages:
            self.current_page += 1
            self._update_personal_list()
            self._update_count()
    
    def _update_pagination_controls(self):
        """Actualiza los controles de paginación según el estado actual"""
        total_records = len(self.filtered_data)
        self.total_pages = max(1, (total_records + self.records_per_page - 1) // self.records_per_page)
        
        # Actualizar etiqueta de página
        if self.page_label:
            self.page_label.setText(f"Página {self.current_page} de {self.total_pages}")
        
        # Habilitar/deshabilitar botones
        if self.prev_button:
            self.prev_button.setEnabled(self.current_page > 1)
        if self.next_button:
            self.next_button.setEnabled(self.current_page < self.total_pages)

    def _update_personal_list(self):
        # Colores profesionales Tailwind CSS
        PRIMARY_COLOR = "#2563EB"
        BG_LIGHT_HTML = "#F9FAFB"
        TEXT_GRAY_DARK = "#1F2937"
        TEXT_GRAY_LIGHT = "#6B7280"
        BORDER_COLOR = "#E5E7EB"
        CARD_BG = "#ffffff"
        
        # Limpiar
        self._clear_person_cards()
        if not self.filtered_data:
            no_data = QLabel("No se encontraron registros")
            no_data.setAlignment(Qt.AlignCenter)
            no_data.setStyleSheet(
                f"color: {TEXT_GRAY_LIGHT}; "
                f"font-size: 16px; "
                f"font-weight: 400; "
                f"padding: 40px;"
            )
            no_data.setWordWrap(False)
            if self.scroll_area_layout:
                self.scroll_area_layout.addWidget(no_data)
            self._update_pagination_controls()
            return
        
        # Calcular paginación
        total_records = len(self.filtered_data)
        self.total_pages = max(1, (total_records + self.records_per_page - 1) // self.records_per_page)
        
        # Asegurar que la página actual sea válida
        if self.current_page > self.total_pages:
            self.current_page = self.total_pages
        if self.current_page < 1:
            self.current_page = 1
        
        # Obtener solo los registros de la página actual
        start_index = (self.current_page - 1) * self.records_per_page
        end_index = start_index + self.records_per_page
        page_data = self.filtered_data[start_index:end_index]
        
        # Renderizar solo los registros de la página actual
        for person in page_data:
            self._create_person_card(person)
        
        # Actualizar controles de paginación
        self._update_pagination_controls()

    def _create_person_card(self, person: Dict[str, Any]):
        # Debug: ver qué datos tiene la persona
        print(f"🔍 DEBUG - Creando tarjeta para persona ID: {person.get('id')}")
        print(f"  - nombres: '{person.get('nombres')}'")
        print(f"  - apellidos: '{person.get('apellidos')}'")
        print(f"  - documento_numero: '{person.get('documento_numero')}'")
        print(f"  - tipo_personal_nombre: '{person.get('tipo_personal_nombre')}'")
        
        # Colores profesionales Tailwind CSS
        PRIMARY_COLOR = "#2563EB"
        BG_LIGHT_HTML = "#F9FAFB"
        TEXT_GRAY_DARK = "#1F2937"
        TEXT_GRAY_LIGHT = "#6B7280"
        BORDER_COLOR = "#E5E7EB"
        CARD_BG = "#ffffff"
        
        card = QWidget(self.scroll_area_widget)
        card.setMinimumHeight(100)
        card.setStyleSheet(
            f"background-color: {CARD_BG}; "
            f"border: 1px solid {BORDER_COLOR}; "
            f"border-radius: 12px; "
            f"padding: 20px;"
        )
        card.setCursor(Qt.PointingHandCursor)
        layout = QHBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        # Avatar/Inicial circular - usar .get() con valores por defecto
        nombres = str(person.get("nombres", "") or "")
        apellidos = str(person.get("apellidos", "") or "")
        person_id = person.get("id") or person.get("ID") or 0
        
        if nombres and len(nombres) > 0:
            initial = nombres[0].upper()
        elif apellidos and len(apellidos) > 0:
            initial = apellidos[0].upper()
        else:
            initial = str(person_id)[0] if person_id else "?"
        
        avatar = QLabel(initial, card)
        avatar.setFixedSize(56, 56)
        avatar.setAlignment(Qt.AlignCenter)
        avatar.setStyleSheet(
            f"background-color: rgba(37, 99, 235, 0.1); "
            f"color: {PRIMARY_COLOR}; "
            f"font-weight: 700; "
            f"font-size: 24px; "
            f"border-radius: 28px;"
        )
        layout.addWidget(avatar)

        # Información del personal - crear un widget contenedor
        info_widget = QWidget(card)
        info_widget.setMinimumWidth(200)  # Ancho mínimo para que sea visible
        info_col = QVBoxLayout(info_widget)
        info_col.setSpacing(6)
        info_col.setContentsMargins(0, 0, 0, 0)
        info_col.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        
        # Nombre completo - asegurar que siempre haya texto visible
        nombres = str(person.get("nombres", "") or "").strip()
        apellidos = str(person.get("apellidos", "") or "").strip()
        person_id = person.get("id") or person.get("ID") or 0
        
        # Construir nombre completo
        if nombres and apellidos:
            nombre_completo = f"{nombres} {apellidos}"
        elif nombres:
            nombre_completo = nombres
        elif apellidos:
            nombre_completo = apellidos
        else:
            # Si no hay nombre, mostrar ID y documento
            doc_num = str(person.get("documento_numero", "") or "").strip()
            if doc_num:
                nombre_completo = f"ID: {person_id} - Doc: {doc_num}"
            else:
                nombre_completo = f"ID: {person_id}"
        
        # Asegurar que siempre haya texto
        if not nombre_completo or nombre_completo.strip() == "":
            nombre_completo = f"Registro #{person_id}"
        
        print(f"🔍 DEBUG - Nombre completo a mostrar: '{nombre_completo}'")
        
        name_lbl = QLabel(info_widget)
        name_lbl.setText(nombre_completo)  # Asegurar que el texto esté establecido
        name_lbl.setMinimumHeight(24)  # Altura mínima para que sea visible
        name_lbl.setStyleSheet(
            f"color: {TEXT_GRAY_DARK}; "
            f"font-size: 18px; "
            f"font-weight: 700; "
            f"background-color: transparent;"
        )
        name_lbl.setWordWrap(True)
        name_lbl.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        info_col.addWidget(name_lbl)
        
        # ID, documento y tipo en una fila
        id_type_row = QHBoxLayout()
        id_type_row.setSpacing(8)
        id_type_row.setContentsMargins(0, 0, 0, 0)
        
        person_id = person.get("id") or person.get("ID") or 0
        id_text = f"ID: {person_id}"
        print(f"🔍 DEBUG - ID text: '{id_text}'")
        id_lbl = QLabel(info_widget)
        id_lbl.setText(id_text)  # Asegurar que el texto esté establecido
        id_lbl.setMinimumHeight(20)  # Altura mínima
        id_lbl.setStyleSheet(
            f"color: {TEXT_GRAY_LIGHT}; "
            f"font-size: 14px; "
            f"font-weight: 400; "
            f"background-color: transparent;"
        )
        id_lbl.setWordWrap(False)
        id_lbl.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        id_type_row.addWidget(id_lbl)
        
        # Mostrar documento si está disponible
        doc_tipo = str(person.get("documento_tipo", "") or "").strip()
        doc_num = str(person.get("documento_numero", "") or "").strip()
        if doc_num:
            doc_text = f"{doc_tipo} {doc_num}".strip() if doc_tipo else doc_num
            doc_text = f"• {doc_text}"
            doc_lbl = QLabel(info_widget)
            doc_lbl.setText(doc_text)  # Asegurar que el texto esté establecido
            doc_lbl.setMinimumHeight(20)  # Altura mínima
            doc_lbl.setStyleSheet(
                f"color: {TEXT_GRAY_LIGHT}; "
                f"font-size: 14px; "
                f"font-weight: 400; "
                f"background-color: transparent;"
            )
            doc_lbl.setWordWrap(False)
            doc_lbl.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            id_type_row.addWidget(doc_lbl)
        
        tipo_text = f"• {person.get('tipo_personal_nombre', 'SIN TIPO')}"
        type_lbl = QLabel(info_widget)
        type_lbl.setText(tipo_text)  # Asegurar que el texto esté establecido
        type_lbl.setMinimumHeight(20)  # Altura mínima
        type_lbl.setStyleSheet(
            f"color: {TEXT_GRAY_LIGHT}; "
            f"font-size: 14px; "
            f"font-weight: 400; "
            f"background-color: transparent;"
        )
        type_lbl.setWordWrap(False)
        type_lbl.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        id_type_row.addWidget(type_lbl)
        id_type_row.addStretch(1)
        info_col.addLayout(id_type_row)


        # Estado de huella
        has_fingerprint = person.get("huella_digital") is not None and person.get("huella_digital") != ""
        fingerprint_status = "✅ Registrada" if has_fingerprint else "❌ Sin registrar"
        status_color = "#059669" if has_fingerprint else "#DC2626"
        status_lbl = QLabel(info_widget)
        status_lbl.setText(fingerprint_status)
        status_lbl.setMinimumHeight(20)
        status_lbl.setStyleSheet(
            f"color: {status_color}; "
            f"font-size: 14px; "
            f"font-weight: 700; "
            f"background-color: transparent;"
        )
        status_lbl.setWordWrap(False)
        status_lbl.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        info_col.addWidget(status_lbl)
        
        # Agregar el widget de información al layout principal
        layout.addWidget(info_widget, 1)

        # Botón de acción
        has_fingerprint = person.get("huella_digital") is not None and person.get("huella_digital") != ""
        btn = QPushButton("🔄 Actualizar" if has_fingerprint else "👆 Registrar", card)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setStyleSheet(
            f"background-color: {PRIMARY_COLOR}; "
            f"color: white; "
            f"border: none; "
            f"border-radius: 10px; "
            f"padding: 11px 22px; "
            f"font-size: 14px; "
            f"font-weight: 700;"
        )
        btn.clicked.connect(lambda _, p=person: self._register_fingerprint(p))
        
        # Calcular ancho necesario
        btn_font = btn.font()
        btn_font.setPointSize(14)
        btn_font.setBold(True)
        btn.setFont(btn_font)
        btn_fm = QFontMetrics(btn_font)
        has_fingerprint = person.get("huella_digital") is not None and person.get("huella_digital") != ""
        btn_text = "🔄 Actualizar" if has_fingerprint else "👆 Registrar"
        btn_text_width = btn_fm.horizontalAdvance(btn_text)
        btn.setMinimumWidth(max(150, btn_text_width + 20))
        btn.setMaximumWidth(16777215)
        
        layout.addWidget(btn)

        self.scroll_area_layout.addWidget(card)

    def _register_fingerprint(self, person: Dict[str, Any]):
        if self.scanning:
            QMessageBox.warning(self.window, "Advertencia", "Ya hay un escaneo en progreso. Espere a que termine.")
            return
        has_fingerprint = person.get('huella_digital') is not None
        action = "actualizar" if has_fingerprint else "registrar"
        
        # Crear mensaje box con botones más visibles
        msg_box = QMessageBox(self.window)
        msg_box.setWindowTitle(f"Confirmar {action.title()}")
        msg_box.setText(f"¿Desea {action} la huella digital de:")
        msg_box.setInformativeText(
            f"{person['nombres']} {person['apellidos']}\n"
            f"ID: {person['id']}\n"
            f"Tipo: {person['tipo_personal_nombre']}\n\n"
            f"Coloque su dedo en el lector biométrico cuando esté listo."
        )
        msg_box.setIcon(QMessageBox.Question)
        
        # Botones más visibles
        yes_btn = msg_box.addButton("Sí, Registrar", QMessageBox.YesRole)
        no_btn = msg_box.addButton("Cancelar", QMessageBox.NoRole)
        
        # Estilos para los botones
        yes_btn.setStyleSheet(
            "QPushButton {"
            "background-color: #136dec; "
            "color: white; "
            "border: none; "
            "border-radius: 8px; "
            "padding: 10px 20px; "
            "font-size: 14px; "
            "font-weight: 700; "
            "min-width: 120px;"
            "}"
            "QPushButton:hover { background-color: #0f5cc0; }"
        )
        no_btn.setStyleSheet(
            "QPushButton {"
            "background-color: #617289; "
            "color: white; "
            "border: none; "
            "border-radius: 8px; "
            "padding: 10px 20px; "
            "font-size: 14px; "
            "font-weight: 700; "
            "min-width: 120px;"
            "}"
            "QPushButton:hover { background-color: #4a5568; }"
        )
        
        result = msg_box.exec()
        
        # Verificar si se presionó "Sí"
        if msg_box.clickedButton() != yes_btn:
            print("❌ Usuario canceló el registro")
            log_file("❌ Usuario canceló el registro de huella")
            return
        
        print("=" * 70)
        print("✅ USUARIO CONFIRMÓ - INICIANDO ACTIVACIÓN DEL SENSOR")
        print("=" * 70)
        log_file("✅ Usuario confirmó registro - Iniciando activación del sensor")
        
        # FORZAR CONEXIÓN A COM3 antes de iniciar el escaneo
        self._update_status("🔌 Conectando al lector AS608 en COM3...")
        if not biometric_interface.connected:
            # Intentar conectar específicamente a COM3
            if not biometric_interface.test_com3_connection():
                if not biometric_interface.connect():
                    QMessageBox.critical(
                        self.window, 
                        "Error de Conexión", 
                        "❌ No se pudo conectar al lector biométrico AS608 en COM3.\n\n"
                        "Verifique que:\n"
                        "• El lector esté conectado físicamente en COM3\n"
                        "• El driver TTL esté instalado correctamente\n"
                        "• No haya otros programas usando COM3\n"
                        "• El lector esté encendido\n\n"
                        "Consulte dispenser.log para más detalles."
                    )
                    self._update_status("❌ Error de conexión al lector")
                    return
        
        if not biometric_interface.connected:
            QMessageBox.critical(self.window, "Error", "Lector no conectado después del intento de conexión.")
            return
        
        # ACTIVAR EL SENSOR INMEDIATAMENTE después de confirmar
        self.scanning = True
        self._update_status("⚡⚡⚡ ACTIVANDO SENSOR AS608 - EL LED DEBE ENCENDERSE AHORA ⚡⚡⚡")
        
        print("\n" + "=" * 70)
        print("🔧 DIAGNÓSTICO: Verificando información del scanner...")
        print("=" * 70)
        
        # Verificar información del scanner ANTES de activar
        scanner = None
        if hasattr(biometric_interface, 'scanner'):
            scanner = biometric_interface.scanner
            print(f"✅ Scanner encontrado: {type(scanner).__name__}")
            print(f"   Conectado: {getattr(scanner, 'connected', False)}")
            print(f"   Puerto serial: {getattr(scanner, 'serial_port', 'NO DEFINIDO')}")
            print(f"   Baudrate: {getattr(scanner, 'serial_baud', 'NO DEFINIDO')}")
        else:
            print("❌ NO se puede acceder al scanner")
            log_file("❌ ERROR: No se puede acceder al scanner")
        
        # Activar el sensor usando el objeto serial de pyfingerprint (evita conflicto de puerto)
        try:
            if scanner and hasattr(scanner, 'connected') and scanner.connected:
                # INTENTO 1: Usar el objeto serial interno de pyfingerprint si está disponible
                sensor_activated = False
                
                try:
                    # Intentar acceder al objeto serial interno de pyfingerprint
                    if hasattr(scanner, 'sensor') and scanner.sensor:
                        pyfp_sensor = scanner.sensor
                        
                        # Intentar acceder al objeto serial interno
                        if hasattr(pyfp_sensor, '_serial') and pyfp_sensor._serial:
                            print(f"\n⚡ ACTIVANDO SENSOR usando objeto serial de pyfingerprint...")
                            log_file("⚡ Activando sensor usando objeto serial interno")
                            
                            ser = pyfp_sensor._serial
                            
                            # Limpiar buffers
                            try:
                                ser.reset_input_buffer()
                                ser.reset_output_buffer()
                            except:
                                pass
                            
                            print("   [1] Enviando comando GenImg...")
                            # Comando GenImg - ACTIVA EL SENSOR
                            genimg_cmd = bytes([0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x01, 0x00, 0x05])
                            ser.write(genimg_cmd)
                            ser.flush()
                            
                            print("   ✅ Comando GenImg enviado")
                            print("   ⚡⚡⚡ EL LED DEL SENSOR DEBE ESTAR ENCENDIDO AHORA ⚡⚡⚡")
                            log_file("⚡ Comando GenImg enviado - Sensor debería estar activo")
                            
                            time.sleep(0.3)  # Esperar respuesta
                            
                            if ser.in_waiting > 0:
                                response = ser.read(ser.in_waiting)
                                print(f"   ✅ Respuesta: {response.hex(' ').upper()}")
                                if len(response) >= 9 and response[6] == 0x00:
                                    print("   ✅ Sensor confirmó (0x00 = OK)")
                            
                            sensor_activated = True
                            print("=" * 70)
                            
                except Exception as e1:
                    print(f"   ⚠️ No se pudo usar objeto serial interno: {e1}")
                    log_file(f"⚠️ Error usando objeto serial interno: {e1}")
                
                # INTENTO 2: Si no funcionó, usar readImage() que debería activar el sensor
                if not sensor_activated:
                    print("\n⚡ INTENTO 2: Activando sensor con readImage()...")
                    log_file("⚡ Intentando activar sensor con readImage()")
                    
                    try:
                        # readImage() debería activar el sensor
                        if hasattr(scanner.sensor, 'readImage'):
                            # Solo verificar que el método existe, no ejecutarlo aún
                            print("   ✅ Método readImage() disponible")
                            print("   ⚠️ El sensor se activará cuando se ejecute readImage() en el escaneo")
                            sensor_activated = True
                    except Exception as e2:
                        print(f"   ⚠️ Error verificando readImage(): {e2}")
                
                if sensor_activated:
                    self._update_status("✅ Sensor listo - Coloque su dedo en el lector AS608")
                    print("✅ Sensor preparado para activación")
                else:
                    error_msg = "⚠️ No se pudo activar el sensor directamente, pero continuará con el escaneo"
                    print(error_msg)
                    log_file(error_msg)
                    self._update_status("⚠️ Activando sensor durante escaneo...")
                    
            else:
                error_msg = "❌ Scanner no conectado"
                print(error_msg)
                log_file(error_msg)
                QMessageBox.warning(
                    self.window,
                    "Sensor no conectado",
                    "El sensor no está conectado. Se intentará conectar durante el escaneo."
                )
        except Exception as e:
            error_msg = f"⚠️ Error en activación previa: {e}"
            print(error_msg)
            log_file(error_msg)
            # No mostrar error crítico, continuar con el escaneo que activará el sensor
            self._update_status("⚠️ Continuando con escaneo - El sensor se activará ahora...")
        
        self._update_status(f"✅ Sensor activado. Coloque el dedo en el lector AS608 para {action}...")
        thread = threading.Thread(target=self._scan_fingerprint_thread, args=(person, action), daemon=True)
        thread.start()

    def _scan_fingerprint_thread(self, person: Dict[str, Any], action: str):
        try:
            person_id = person["id"]
            person_name = f"{person['nombres']} {person['apellidos']}"
            if action == "registrar":
                success, message = biometric_interface.register_fingerprint_for_person(person_id, person_name)
            else:
                success, message = biometric_interface.update_fingerprint_for_person(person_id, person_name)
            if success:
                # Usar la nueva alerta profesional
                # IMPORTANTE: Usar self.window como contexto para que se ejecute en el hilo principal
                QTimer.singleShot(0, self.window, lambda: desktop_alert_system.show_fingerprint_success_alert(message))
                QTimer.singleShot(200, self.window, lambda: self._load_personal_data()) # Pequeño delay para asegurar DB actualizada
                QTimer.singleShot(0, self.window, lambda: self._update_status(f"✅ {message}"))
                log_file(f"✅ {message}")
            else:
                QTimer.singleShot(0, self.window, lambda: QMessageBox.critical(self.window, "Huella Incorrecta", message))
                QTimer.singleShot(0, self.window, lambda: self._update_status(f"❌ {message}"))
                log_file(f"❌ {message}")
        except Exception as e:
            error_msg = f"Error en escaneo: {e}"
            print(f"❌ {error_msg}")
            log_file(f"❌ {error_msg}")
            QTimer.singleShot(0, lambda: QMessageBox.critical(self.window, "Error del Sistema", "Error en el sistema de escaneo"))
            QTimer.singleShot(0, lambda: self._update_status("❌ Error en el sistema"))
        finally:
            self.scanning = False

    def _update_status(self, message: str):
        if self.status_label is not None:
            self.status_label.setText(message)

    def _update_count(self):
        if self.count_label is not None:
            total_records = len(self.filtered_data)
            start_index = (self.current_page - 1) * self.records_per_page + 1
            end_index = min(self.current_page * self.records_per_page, total_records)
            
            if total_records == 0:
                self.count_label.setText("0 registros")
            elif total_records <= self.records_per_page:
                self.count_label.setText(f"{total_records} registro{'s' if total_records != 1 else ''}")
            else:
                self.count_label.setText(f"Mostrando {start_index}-{end_index} de {total_records} registros")

    def _check_scanner_connection(self):
        try:
            self._update_status("🔌 Verificando conexión del lector...")
            if biometric_interface.connected:
                self._update_status("✅ Lector biométrico conectado")
                QMessageBox.information(self.window, "Conexión Exitosa", "El lector biométrico está conectado y listo para usar.")
            else:
                self._update_status("⚠️ Lector biométrico no disponible")
                if biometric_interface.test_com3_connection():
                    self._update_status("✅ Lector biométrico conectado en COM3")
                    QMessageBox.information(self.window, "Conexión Exitosa", "El lector biométrico se ha conectado correctamente en COM3.")
                elif biometric_interface.connect():
                    self._update_status("✅ Lector biométrico reconectado")
                    QMessageBox.information(self.window, "Reconexión Exitosa", "El lector biométrico se ha reconectado correctamente.")
                else:
                    self._update_status("❌ No se pudo conectar al lector")
                    QMessageBox.critical(
                        self.window,
                        "Error de Conexión",
                        (
                            "No se pudo conectar al lector biométrico.\n\n"
                            "Verifique que:\n"
                            "• El lector esté conectado por USB en COM3\n"
                            "• El puerto COM3 esté disponible\n"
                            "• Los drivers estén instalados\n"
                            "• El lector esté encendido\n"
                            "• No haya otros programas usando COM3"
                        ),
                    )
        except Exception as e:
            print(f"❌ Error verificando conexión: {e}")
            self._update_status("❌ Error verificando conexión")
            QMessageBox.critical(self.window, "Error del Sistema", f"Error verificando conexión: {e}")

    def _on_closed(self, *args):
        if self.scanning:
            QMessageBox.warning(self.window, "Escaneo en Progreso", "Hay un escaneo en progreso. Espere a que termine.")
            return
        try:
            biometric_interface.disconnect()
        except Exception:
            pass
        if self.parent is not None:
            try:
                self.parent.show()
                self.parent.raise_()
                self.parent.activateWindow()
            except Exception:
                pass
        self.window = None


# Función para mostrar la interfaz desde el sistema principal
def show_fingerprint_registration_interface(parent=None):
    interface = FingerprintRegistrationInterface(parent)
    interface.show_fingerprint_registration()
    return interface
