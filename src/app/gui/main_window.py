#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
main_window.py
- Contiene la clase App (GUI PySide6) y el arranque principal de la interfaz.
"""
import time
import threading
from typing import List, Tuple, Optional

from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QGridLayout, QGraphicsDropShadowEffect, QFrame,
    QSpacerItem, QSizePolicy, QDialog
)
from PySide6.QtCore import Qt, QTimer, QObject, Signal, QCoreApplication
from PySide6.QtGui import QPainter, QPen, QColor, QPixmap

# Importar módulos separados
from src.utils import styles
from src.config.config import *
from src.utils.utils import (
    _import_pyfingerprint,
    load_candidates_from_db,
    create_sample_candidates,
    is_administrator,
    log_file,
    init_log_file,
    log_system_info,
)
from src.infra.db.repositories import fetch_people_and_templates
from src.infra.api.repositories import authenticate_biometric_id, confirm_dispense, return_key_api
from src.utils.db_utils import get_last_dispensed_key
from src.domain.services import (
    SimpleThresholdMatcher,
    FingerprintAuthService,
    FingerprintTemplate as DomainTemplate,
)
from src.infra.hardware.matcher import PyFingerprintHardwareMatcher
from src.app.services.fingerprint_auth import FingerprintAuthAppService
# Importaciones de interfaces se harán perezosas (lazy) para evitar dependencias mientras migramos
# from src.interfaces.admin_interface import AdminInterface
# from src.interfaces.instructor_interface import InstructorInterface
# from src.interfaces.security_interface import SecurityInterface
# from src.interfaces.cleaning_interface import CleaningInterface
# from src.interfaces.administrative_interface import AdministrativeInterface
# from src.interfaces.schedule_interface import ScheduleInterface
from src.core.alert_system import alert_system
from src.core.desktop_alerts import desktop_alert_system
from src.core.role_validator import role_validator
from src.core.biometric_interface import biometric_interface
from src.core.arduino_controller import ArduinoController
# from src.interfaces.fingerprint_registration_interface import show_fingerprint_registration_interface


class Var:
    def __init__(self, value):
        self._value = value
    def get(self):
        return self._value
    def set(self, v):
        self._value = v


class UiDispatcher(QObject):
    call = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        # Conectar a invocador en el hilo principal
        self.call.connect(self._invoke)

    def _invoke(self, func):
        try:
            func()
        except Exception as e:
            print(f"⚠️ Error en UiDispatcher: {e}")





class FingerprintCanvas(QWidget):
    """Widget de dibujo para icono de huella específico (referencia usuario)."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(220, 220)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        w = self.width()
        h = self.height()
        cx = w // 2
        cy = h // 2

        # Colores
        bg_color = QColor(235, 242, 255)
        line_color = QColor(37, 99, 235)

        # Círculo de fondo
        painter.setPen(Qt.NoPen)
        painter.setBrush(bg_color)
        painter.drawEllipse(cx - 95, cy - 95, 190, 190)

        # Configuración del lápiz
        pen = QPen(line_color)
        pen.setCapStyle(Qt.RoundCap)
        pen.setWidth(6)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)

        # Ajuste vertical
        cy = cy - 5

        # --- DIBUJO DE HUELLA SIMPLIFICADO Y ROBUSTO (SOLO ARCOS) ---

        # 1. Gancho Central (Simplificado a un arco '6')
        # Rectángulo de 40x40 centrado en cx-20, cy-15
        # Empieza en 0 (3 en punto) y da casi toda la vuelta
        painter.drawArc(cx - 20, cy - 15, 40, 40, 0 * 16, 260 * 16)

        # 2. Arcos Concéntricos (Herraduras superiores)
        # Arco 1
        painter.drawArc(cx - 38, cy - 35, 76, 70, 190 * 16, 320 * 16)
        # Arco 2
        painter.drawArc(cx - 56, cy - 50, 112, 100, 180 * 16, 260 * 16)
        # Arco 3
        painter.drawArc(cx - 74, cy - 60, 148, 120, 200 * 16, 140 * 16)

        # 3. Cierres Superiores
        painter.drawArc(cx - 50, cy - 50, 100, 80, 45 * 16, 90 * 16)
        painter.drawArc(cx - 65, cy - 65, 130, 110, 40 * 16, 100 * 16)

        # 4. Cierre Inferior
        painter.drawArc(cx - 40, cy + 10, 80, 50, 220 * 16, 100 * 16)


# ---------------------- UI PRINCIPAL ----------------------
class App(QWidget):
    def __init__(self):
        try:
            super().__init__()
            self.setWindowTitle("🔐 SISTEMA DE DISPENSACIÓN BIOMÉTRICA - CEFA")

            # estado
            self.candidates: List[Tuple[int, str, List[int]]] = []
            self.best: Optional[Tuple[int, str, int]] = None  # (id, name, score)
            self.working = False
            self.worker: Optional[threading.Thread] = None
            self.fingerprint_modal = None  # Referencia al modal de escaneo de huella
            self._is_exiting = False  # Flag para prevenir recursion en cierre
            self.people: List = []  # Personas cargadas desde SICEFA (para validación de rol)
            self._is_showing_alert = False # Flag para evitar alertas de huella no registrada acumuladas
            self.auto_dispense_active = False # Flag para indicar si se debe dispensar automáticamente al entrar a la vista

            # Estado del lector biométrico para escucha continua
            self.fingerprint_listener_active = False
            self.fingerprint_listener_thread: Optional[threading.Thread] = None
            self.fingerprint_sensor = None  # Instancia del sensor para escucha continua

            # Inicializar contadores y estadísticas
            self.operations_count = 0
            self.start_time = time.time()

            # Interfaces (lazy): se crearán al abrirse para evitar dependencias de Tk
            # Interfaces (lazy): se crearán al abrirse para evitar dependencias de Tk
            self.admin_interface = None
            self.instructor_interface = None
            self.security_interface = None
            self.cleaning_interface = None
            self.administrative_interface = None
            self.schedule_interface = None

            # Matcher de dominio (fallback para pruebas/simulador)
            # Matcher de dominio (fallback para pruebas/simulador)
            self.matcher = SimpleThresholdMatcher()
            self.auth_service = FingerprintAuthService(self.matcher)
            # Servicio de aplicación (por defecto usa matcher simple; con sensor se reemplaza a hardware)
            # Servicio de aplicación (por defecto usa matcher simple; con sensor se reemplaza a hardware)
            self.app_auth_service = FingerprintAuthAppService(self.matcher)
            self.schedule_button = None
            self.admin_button = None

            # Controlador de Arduino para dispensador
            self.arduino_controller = ArduinoController()
            self.arduino_controller.signals.rfid_detected.connect(self._on_global_rfid_detected)

            # Intentar conectar en segundo plano para no bloquear UI
            threading.Thread(target=self._connect_arduino_bg, daemon=True).start()

            # Construir interfaz
            self._build_ui()

            # Cargar candidatos en arranque
            # Cargar candidatos en arranque
            self._auto_load_candidates()

            # Inicializar archivo de log del sistema
            # Inicializar archivo de log del sistema
            init_log_file()
            log_system_info()

            # Log de inicio de la aplicación
            print("✅ Interfaz principal futurista cargada correctamente")
            print("🔐 Sistema listo para operaciones de dispensación biométrica")

            # Dispatcher para ejecutar acciones en el hilo de UI desde workers
            self._dispatcher = UiDispatcher(self)

            # Inicializar lector biométrico automáticamente después de cargar candidatos
            QTimer.singleShot(1000, self._initialize_fingerprint_listener)

            # Verificación de API Login
            QTimer.singleShot(500, self._check_api_login)
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"❌ Error CRÍTICO en App.__init__: {e}")
            raise

    def _check_api_login(self):
        """Verifica si se requiere login para API"""
        if settings.USE_API:
            from src.app.gui.login_dialog import LoginDialog
            from src.infra.api.repositories import api_client

            if not api_client.token:
                dlg = LoginDialog(self)
                if dlg.exec():
                    print("✅ Login API exitoso")
                    self._auto_load_candidates() # Recargar con datos de API
                else:
                    print("❌ Login cancelado - API no disponible")
                    # Opcional: Cerrar app o deshabilitar funciones

    def _build_ui(self):
        """Construye la interfaz principal con diseño limpio y simple"""
        # Fondo blanco limpio
        self.setStyleSheet("background-color: white;")

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(40, 60, 40, 60)
        root_layout.setSpacing(0)
        root_layout.setSpacing(0)

        # Contenedor central
        center_widget = QWidget(self)
        center_widget.setStyleSheet("background: transparent;")
        center_layout = QVBoxLayout(center_widget)
        center_layout.setSpacing(30)
        center_layout.setAlignment(Qt.AlignCenter)
        center_layout.setAlignment(Qt.AlignCenter)

        # Título
        title = QLabel("¡Bienvenido!", center_widget)
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            color: #1e293b;
            font-size: 48px;
            font-weight: 700;
            font-family: 'Segoe UI', sans-serif;
            background: transparent;
        """)
        center_layout.addWidget(title)
        center_layout.addWidget(title)

        # Canvas de huella con diseño Material Design
        fingerprint_container = QWidget(center_widget)
        fingerprint_container.setStyleSheet("background: transparent;")
        fingerprint_container.setFixedSize(220, 220)
        fp_layout = QVBoxLayout(fingerprint_container)
        fp_layout.setContentsMargins(0, 0, 0, 0)
        fp_layout.setAlignment(Qt.AlignCenter)

        fp_layout.setAlignment(Qt.AlignCenter)
        self.fp_canvas = FingerprintCanvas(fingerprint_container)
        fp_layout.addWidget(self.fp_canvas)
        fp_layout.addWidget(self.fp_canvas)

        center_layout.addWidget(fingerprint_container, 0, Qt.AlignCenter)

        # Instrucciones mejoradas
        instruction = QLabel("Coloque su dedo en el lector\npara acceder al sistema", center_widget)

        instruction.setAlignment(Qt.AlignCenter)
        instruction.setStyleSheet("""
            color: #475569;
            font-size: 16px;
            font-weight: 500;
            font-family: 'Segoe UI', sans-serif;
            line-height: 1.8;
            letter-spacing: 0.3px;
            background: transparent;
        """)
        center_layout.addWidget(instruction)
        center_layout.addWidget(instruction)

        root_layout.addWidget(center_widget)

        # Estado oculto
        self.status_label = QLabel("", self)
        self.status_label.setVisible(False)
        self.status_label.setVisible(False)

        # Botones simples
        # Botones simples
        self._create_schedule_button()
        self._create_admin_button()

        # Variables para el lector
        self.var_fp_port = Var(FINGERPRINT_PORT_DEFAULT)
        self.var_fp_baud = Var(FINGERPRINT_BAUD_DEFAULT)
        self.var_threshold = Var(DEFAULT_THRESHOLD)
        self.var_topn = Var(DEFAULT_TOPN)
        self.var_dwell = Var(DEFAULT_DWELL)

        self.requested_interface = None
        self.schedule_interface = None

    def _create_schedule_button(self):
        """Botón de calendario simple"""
        if self.schedule_button is None:
            self.schedule_button = QPushButton("📅", self)
            self.schedule_button.setCursor(Qt.PointingHandCursor)
            self.schedule_button.setFixedSize(56, 56)
            self.schedule_button.setStyleSheet("""
                QPushButton {
                    background-color: #f1f5f9;
                    border: none;
                    border-radius: 28px;
                    font-size: 24px;
                }
                QPushButton:hover {
                    background-color: #e2e8f0;
                }
            """)
            self.schedule_button.clicked.connect(self._show_schedule_interface)

        self._position_schedule_button()

    def _create_admin_button(self):
        """Botón Admin simple"""
        if self.admin_button is None:
            self.admin_button = QPushButton("🚨 Emergencia", self)
            self.admin_button.setCursor(Qt.PointingHandCursor)
            self.admin_button.setFixedSize(130, 40)
            self.admin_button.setStyleSheet("""
                QPushButton {
                    background-color: #ef4444;
                    color: white;
                    border: none;
                    border-radius: 20px;
                    font-size: 14px;
                    font-weight: 600;
                    font-family: 'Segoe UI', sans-serif;
                }
                QPushButton:hover {
                    background-color: #dc2626;
                }
            """)
            self.admin_button.setToolTip("Acceso de Emergencia (PIN)")
            self.admin_button.clicked.connect(self._show_emergency_pin_modal)

        self._position_schedule_button()

    def _position_schedule_button(self):
        """Posiciona los botones flotantes"""
        if self.schedule_button:
            self.schedule_button.move(self.width() - 76, self.height() - 76)
        if self.admin_button:
            self.admin_button.move(20, self.height() - 60)

    def resizeEvent(self, event):
        """Maneja el evento de redimensionamiento"""
        super().resizeEvent(event)
        self._position_schedule_button()

    def keyPressEvent(self, event):
        """Maneja eventos de teclado"""
        if event.key() == Qt.Key_Escape:
            print("🚪 Tecla ESC presionada - Solicitando PIN de seguridad para salir...")
            from src.interfaces.dialog_utils import show_pin_input_dialog, show_toast
            
            # Código de seguridad hardcodeado para cerrar la app principal
            SYSTEM_EXIT_PIN = "9835"
            
            def verify_exit_pin(dlg, pin):
                if pin == SYSTEM_EXIT_PIN:
                    print("✅ PIN de salida correcto. Cerrando aplicación...")
                    dlg.accept()
                    self.force_exit()
                else:
                    show_toast(self, "Acceso Denegado", "El PIN ingresado es incorrecto. No se puede cerrar el sistema.", "error")
            
            show_pin_input_dialog(
                parent=self,
                title="Cerrar Sistema",
                message="Ingrese el PIN de seguridad asignado para cerrar la aplicación principal.",
                on_verify_callback=verify_exit_pin
            )
        else:
            super().keyPressEvent(event)

    def _set_status(self, text: str):
        """Actualiza el mensaje de estado en la pantalla principal"""
        try:
            self.status_label.setText(text)
        except Exception:
            pass

    def _open_requested_interface(self):
        """Abre la interfaz solicitada y oculta la ventana principal"""
        if not self.requested_interface:
            return
        print(f"🚪 Abriendo interfaz solicitada: {self.requested_interface}")

        try:
            # Asegurarse de que el listener esté detenido antes de redirigir
            self._stop_fingerprint_listener()

            # === Loading Dialog Integration ===
            from src.interfaces.loading_dialog import LoadingDialog
            loading = LoadingDialog(self, f"Cargando interfaz de {self.requested_interface.capitalize()}...", duration_ms=None)
            loading.show()
            QCoreApplication.processEvents()

            # Define the actual transition to happen after delay
            def proceed_to_interface():
                loading.close()
                authed_user = None

                # Try to get best candidate info
                try:
                    if self.best:
                        pid, name, score = self.best
                        authed_user = {'id': pid, 'name': name}
                    elif self.candidates:
                        pid, name, _ = self.candidates[0]
                        authed_user = {'id': pid, 'name': name}
                except:
                    pass

                if self.requested_interface == "admin":
                    if not self.admin_interface:
                        from src.interfaces.admin_interface import AdminInterface
                        self.admin_interface = AdminInterface(self)
                    self._close_fingerprint_scan_window()
                    self.admin_interface.show_admin_interface()

                elif self.requested_interface == "instructor":
                    if not self.instructor_interface:
                        from src.interfaces.instructor_interface import InstructorInterface
                        self.instructor_interface = InstructorInterface(self, authed_user, auto_dispense=self.auto_dispense_active)

                    # SIEMPRE actualizar el usuario, incluso si la interfaz ya existía
                    if self.instructor_interface:
                        self.instructor_interface.set_user(authed_user)
                        # Actualizar flag de auto_dispense si corresponde
                        if hasattr(self.instructor_interface, 'set_auto_dispense'):
                             self.instructor_interface.set_auto_dispense(self.auto_dispense_active)

                    self._close_fingerprint_scan_window()
                    self.instructor_interface.show_instructor_interface()

                    # Resetear flag
                    self.auto_dispense_active = False

                elif self.requested_interface == "security":
                    if not self.security_interface:
                        from src.interfaces.security_interface import SecurityInterface
                        self.security_interface = SecurityInterface(self, authed_user)
                    else:
                        self.security_interface.set_authenticated_user(authed_user)
                    self._close_fingerprint_scan_window()
                    self.security_interface.show_security_interface()

                elif self.requested_interface == "cleaning":
                    if not self.cleaning_interface:
                        from src.interfaces.cleaning_interface import CleaningInterface
                        self.cleaning_interface = CleaningInterface(self)
                    self._close_fingerprint_scan_window()
                    self.cleaning_interface.show_cleaning_interface()

                elif self.requested_interface == "administrative":
                    if not self.administrative_interface:
                        from src.interfaces.administrative_interface import AdministrativeInterface
                        self.administrative_interface = AdministrativeInterface(self)
                    self._close_fingerprint_scan_window()
                    self.administrative_interface.show_administrative_interface()

            # Simulate delay (1500ms) to allow test capture of loading screen
            QTimer.singleShot(1500, proceed_to_interface)

        finally:
            pass

    def _close_fingerprint_scan_window(self):
        try:
            print("🚪 Cerrando modal de escaneo de huella...")
            if hasattr(self, 'fingerprint_modal') and self.fingerprint_modal:
                self.fingerprint_modal.close()
                self.fingerprint_modal = None
            log_file("🚪 Modal de escaneo de huella cerrado después de login exitoso")
        except Exception as e:
            print(f"⚠️ Error cerrando modal de escaneo: {e}")
            log_file(f"⚠️ Error cerrando modal de escaneo: {e}")

    def show_main_window(self):
        """Método público para mostrar la ventana principal nuevamente"""
        try:
            print("🔄 Restaurando ventana principal...")
            app = QApplication.instance()
            if app:
                for widget in list(app.topLevelWidgets()):
                    if widget != self:
                        try:
                            if isinstance(widget, QWidget) and widget.isVisible():
                                widget.setWindowState(Qt.WindowMinimized)
                                widget.hide()
                                widget.close()
                        except Exception as e:
                            print(f"⚠️ Error cerrando widget: {e}")

            self.setWindowState(Qt.WindowNoState)
            self.show()
            self.showFullScreen()
            self.raise_()
            self.activateWindow()
            self.setFocus()
            self.update()
            self.repaint()
            print("✅ Ventana principal visible - esperando huella")
            log_file("🔄 Ventana principal restaurada y visible")

            # Reactivar el lector biométrico cuando se vuelve a la vista principal
            QTimer.singleShot(500, self._start_fingerprint_listener)
        except Exception as e:
            print(f"⚠️ Error restaurando ventana principal: {e}")
            log_file(f"⚠️ Error restaurando ventana principal: {e}")

    def _restore_main_window(self):
        try:
            print("🔄 Restaurando ventana principal...")
            self.show()
            self.raise_()
            log_file("🔄 Ventana principal restaurada")
        except Exception as e:
            print(f"⚠️ Error restaurando ventana principal: {e}")
            log_file(f"⚠️ Error restaurando ventana principal: {e}")

    def _cancel_fingerprint_scan(self):
        try:
            print("❌ Cancelando escaneo de huella...")
            if self.working and self.worker:
                self.working = False
            if self.fingerprint_modal:
                self.fingerprint_modal.close()
                self.fingerprint_modal = None
            self.requested_interface = None
            log_file("❌ Escaneo de huella cancelado por el usuario")
        except Exception as e:
            print(f"⚠️ Error cancelando escaneo: {e}")
            log_file(f"⚠️ Error cancelando escaneo: {e}")

    def _auto_load_candidates(self):
        """
        Carga candidatos desde SICEFA usando repositorios desacoplados.
        Fallback: intenta el método previo y, si falla, usa datos de ejemplo.
        """
        try:
            print("🔄 Conectando a la base de datos SICEFA (repositorios)...")
            if self.app_auth_service:
                people, templates = self.app_auth_service.load_people_and_templates()
            else:
                people, templates = fetch_people_and_templates()
            self.people = people
            candidates = []
            if templates:
                names = {p.id: p.name for p in people}
                for tpl in templates:
                    name = names.get(tpl.person_id, f"User {tpl.person_id}")
                    candidates.append((tpl.person_id, name, tpl.template))

            if not candidates:
                print("⚠️ Repositorios devolvieron 0 candidatos. Probando método previo...")
                try:
                    self.candidates = load_candidates_from_db()
                    self.people = []
                except Exception:
                    self.candidates = []
                    self.people = []
            else:
                self.candidates = candidates

            if self.candidates:
                print(f"✅ {len(self.candidates)} candidatos cargados desde SICEFA")
                self._set_status(
                    f"🟢 {len(self.candidates)} CANDIDATOS CARGADOS DESDE SICEFA - SISTEMA LISTO"
                )
                for i, (pid, name, bio) in enumerate(self.candidates[:3]):
                    print(f"   {i+1}. ID: {pid}, Nombre: {name}, Bio: {len(bio) if bio else 0} bytes")
            else:
                print("⚠️ No se encontraron candidatos en SICEFA")
                self._set_status("🟡 SIN CANDIDATOS EN SICEFA - Cargando candidatos de ejemplo")
                self._create_sample_candidates()
        except Exception as e:
            print(f"❌ Error crítico cargando candidatos: {e}")
            self._set_status("🔴 ERROR CRÍTICO CARGANDO CANDIDATOS")
            self._create_sample_candidates()

    def _create_sample_candidates(self):
        try:
            print("🔄 Creando candidatos de ejemplo...")
            self.candidates = create_sample_candidates()
            self.people = []
            print(f"✅ {len(self.candidates)} candidatos de ejemplo creados")
            self._set_status("🟡 CANDIDATOS DE EJEMPLO CARGADOS - MODO DESARROLLO")
        except Exception as e:
            print(f"❌ Error creando candidatos de ejemplo: {e}")
            self._set_status("🔴 ERROR CRÍTICO - SIN CANDIDATOS")
            self.candidates = []

    def _manual_reload_candidates(self):
        try:
            self._auto_load_candidates()
            QMessageBox.information(self, "✅ ÉXITO", "Candidatos recargados correctamente.")
        except Exception as e:
            QMessageBox.critical(self, "❌ ERROR", f"Error recargando candidatos:\n\n{e}")

    def _show_database_config(self):
        QMessageBox.information(self, "⚙️ CONFIGURACIÓN BD",
                                (
                                    f"Configuración actual de la base de datos:\n\n"
                                    f"Host: {DB_CONFIG['host']}\n"
                                    f"Usuario: {DB_CONFIG['user']}\n"
                                    f"Base de datos: {DB_CONFIG['database']}\n\n"
                                    "Para cambiar la configuración, edite el archivo config.py"
                                ))

    # ============ INTERFACES DE USUARIOS ============
    def _show_schedule_interface(self):
        """Muestra la interfaz de programación"""
        try:
            print("📅 Abriendo interfaz de programación...")
            if self.schedule_interface is None:
                from src.interfaces.schedule_interface import ScheduleInterface
                self.schedule_interface = ScheduleInterface(self)
            self.schedule_interface.show_schedule_interface()
            print("✅ Interfaz de programación mostrada")
        except Exception as e:
            print(f"❌ Error abriendo interfaz de programación: {e}")
            QMessageBox.critical(self, "Error", f"Error abriendo interfaz de programación:\n{e}")

    # ============ FUNCIONALIDADES DEL SISTEMA ORIGINAL ============
    def _show_fingerprint_modal(self):
        self.fingerprint_modal = styles.create_modal_window(self, "Escaneo de Huella", MODAL_SIZE)
        modal = self.fingerprint_modal

        layout = QVBoxLayout(modal)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        try:
            modal.setStyleSheet("QDialog { background-color: #0b1220; border: 1px solid #08c6ff; border-radius: 10px; }")
        except Exception:
            pass

        title_label = styles.create_title_label(modal, "Escanea huella")
        layout.addWidget(title_label)

        fp_widget = FingerprintCanvas(modal)
        layout.addWidget(fp_widget, 1, alignment=Qt.AlignHCenter)
        hint = styles.create_subtitle_label(modal, "Coloque su dedo en el lector y manténgalo hasta completar el escaneo")
        hint.setAlignment(Qt.AlignHCenter)
        layout.addWidget(hint)

        buttons = QWidget(modal)
        buttons_layout = QHBoxLayout(buttons)
        buttons_layout.setSpacing(10)
        scan_btn = styles.create_accent_button(buttons, "🔍 ESCANEAR HUELLA", self._start_fingerprint_scan)
        cancel_btn = styles.create_danger_button(buttons, "❌ CANCELAR", self._cancel_fingerprint_scan)
        buttons_layout.addWidget(scan_btn)
        buttons_layout.addWidget(cancel_btn)
        layout.addWidget(buttons)

        modal.show()

    def _start_fingerprint_scan(self):
        if not hasattr(self, 'candidates') or not self.candidates:
            QMessageBox.critical(self, "❌ ERROR", "No hay candidatos cargados en el sistema.\n\nPor favor, recargue los candidatos desde la base de datos.")
            return
        try:
            fp_mod, err = _import_pyfingerprint()
            if not fp_mod:
                QMessageBox.critical(self, "❌ ERROR", f"Lector biométrico no disponible: {err}\n\nInstale pyfingerprint para usar esta funcionalidad.")
                return
        except Exception as e:
            QMessageBox.critical(self, "❌ ERROR", f"Error verificando lector biométrico: {e}")
            return
        self._start_real_fingerprint_scan()

    def _start_real_fingerprint_scan(self):
        if not self.candidates:
            QMessageBox.critical(self, "❌ ERROR", "No hay candidatos cargados desde la base de datos SICEFA.\n\nVerifique la conexión a la base de datos.")
            return

        self._show_scan_instructions_dialog()

        self.working = True
        self._set_status("🔍 ESCANEANDO HUELLA DIGITAL - Coloque su dedo en el sensor físico...")
        print(f"🔐 Configuración del lector biométrico:")
        print(f"   Puerto: {self.var_fp_port.get()}")
        print(f"   Baud Rate: {self.var_fp_baud.get()}")
        print(f"   Candidatos disponibles: {len(self.candidates)}")

        self.worker = threading.Thread(target=self._real_fingerprint_worker, daemon=True)
        self.worker.start()

    def _show_scan_instructions_dialog(self):
        try:
            dlg = styles.create_modal_window(self, "🔍 ESCANEO REAL INICIADO", "640x420")
            lay = QVBoxLayout(dlg)
            lay.setContentsMargins(20, 16, 20, 16)
            lay.setSpacing(12)

            title = styles.create_title_label(dlg, "Escaneo de huella - Instrucciones")
            lay.addWidget(title)

            panel = styles.create_main_frame(dlg)
            panel_lay = QVBoxLayout(panel)
            panel_lay.setContentsMargins(16, 16, 16, 16)
            panel_lay.setSpacing(10)

            lines = [
                "1️⃣ Coloque su dedo en el lector biométrico físico",
                "2️⃣ Mantenga el dedo en el sensor hasta que se complete la captura",
                "3️⃣ El sistema validará su huella contra la base de datos SICEFA",
                "4️⃣ Si es administrador, tendrá acceso completo",
            ]
            for t in lines:
                lbl = styles.create_info_label(panel, t)
                panel_lay.addWidget(lbl)

            warn = styles.create_subtitle_label(dlg, f"⚠️ IMPORTANTE: Asegúrese de que el lector esté conectado al puerto {self.var_fp_port.get()}")
            warn.setAlignment(Qt.AlignHCenter)
            panel_lay.addWidget(warn)

            lay.addWidget(panel)

            btn_row = QWidget(dlg)
            btn_lay = QHBoxLayout(btn_row)
            btn_lay.setContentsMargins(0, 0, 0, 0)
            btn_lay.addStretch(1)
            ok_btn = styles.create_accent_button(btn_row, "✅ ENTENDIDO", dlg.accept)
            btn_lay.addWidget(ok_btn)
            lay.addWidget(btn_row)

            dlg.exec()
        except Exception:
            QMessageBox.information(self, "🔍 ESCANEO REAL INICIADO",
                                    (
                                        "INSTRUCCIONES PARA ESCANEO DE HUELLA:\n\n"
                                        "1️⃣ Coloque su dedo en el lector biométrico físico\n"
                                        "2️⃣ Mantenga el dedo en el sensor hasta que se complete la captura\n"
                                        "3️⃣ El sistema validará su huella contra la base de datos SICEFA\n"
                                        "4️⃣ Si es administrador, tendrá acceso completo\n\n"
                                        f"⚠️ IMPORTANTE: Asegúrese de que el lector esté conectado al puerto {self.var_fp_port.get()}"
                                    ))

    def _real_fingerprint_worker(self):
        try:
            print("🚀 INICIANDO ESCANEO REAL DE HUELLA...")
            fp_mod, err = _import_pyfingerprint()
            if not fp_mod:
                self._end_error(f"Lector biométrico no disponible: {err}")
                return
            PyFingerprint, F1, F2 = fp_mod

            print(f"🔌 Conectando al lector biométrico en puerto {self.var_fp_port.get()}...")
            self._ui(lambda: self._set_status("🔌 CONECTANDO AL LECTOR BIOMÉTRICO..."))

            try:
                sensor = PyFingerprint(self.var_fp_port.get().strip(), int(self.var_fp_baud.get()), 0xFFFFFFFF, 0x00000000)
                print("✅ Lector biométrico conectado, verificando contraseña...")
                if not sensor.verifyPassword():
                    self._end_error("Contraseña del sensor incorrecta")
                    return
                print("✅ Contraseña del sensor verificada correctamente")
                self._ui(lambda: self._set_status("✅ SENSOR CONECTADO - Coloque su dedo en el lector..."))
                self._ui(lambda: log_file("✅ Sensor biométrico conectado y verificado"))
            except Exception as e:
                error_msg = f"Error conectando al lector biométrico: {e}"
                print(f"❌ {error_msg}")
                self._end_error(f"Error conectando al lector biométrico: {e}")
                return

            print("📱 Iniciando captura de huella digital...")
            self._ui(lambda: self._set_status("📱 CAPTURANDO HUELLA - Mantenga el dedo en el sensor..."))
            self._ui(lambda: log_file("📱 Iniciando captura de huella digital..."))

            t0 = time.time()
            timeout_s = DEFAULT_TIMEOUT_S
            ok = False
            print("⏳ Esperando que coloque el dedo en el sensor...")
            while True:
                try:
                    if sensor.readImage():
                        ok = True
                        print("✅ Imagen de huella capturada exitosamente")
                        break
                except Exception as e:
                    print(f"⚠️ Error leyendo imagen: {e}")
                    self._end_error(f"Lectura fallida del sensor: {e}")
                    return
                if time.time() - t0 > timeout_s:
                    print("⏰ Tiempo agotado esperando huella")
                    break
                time.sleep(0.1)

            if not ok:
                self._end_info("Tiempo agotado esperando huella. Intente nuevamente.")
                return

            print("🔄 Convirtiendo imagen capturada...")
            try:
                sensor.convertImage(F1)
                print("✅ Imagen convertida correctamente")
                self._ui(lambda: log_file("✅ Huella capturada y convertida correctamente"))
            except Exception as e:
                self._end_error(f"No se pudo convertir la imagen capturada: {e}")
                return

            print(f"🔍 Comparando huella con {len(self.candidates)} candidatos de SICEFA...")
            self._ui(lambda: self._set_status("🔍 COMPARANDO HUELLA CON BASE DE DATOS SICEFA..."))
            self._ui(lambda: log_file("🔍 Comparando huella capturada con candidatos de SICEFA..."))

            try:
                threshold = int(self.var_threshold.get())
                topn = max(1, int(self.var_topn.get()))

                # Convertir candidatos actuales a DomainTemplate
                candidate_templates = [
                    DomainTemplate(person_id=pid, template=tpl)
                    for (pid, name, tpl) in self.candidates
                    if tpl
                ]
                people = getattr(self, "people", [])

                # 1) Intentar matcher de hardware (usa buffer1 ya cargado)
                result = None
                try:
                    hw_service = FingerprintAuthAppService(PyFingerprintHardwareMatcher(sensor))
                    result = hw_service.authenticate(
                        captured_template=DomainTemplate(person_id=-1, template=[]),
                        requested_role=self.requested_interface,
                        threshold=threshold,
                        topn=topn,
                        people=people,
                        templates=candidate_templates,
                    )
                except Exception as hw_err:
                    print(f"⚠️ Matcher de hardware falló, usando fallback: {hw_err}")

                # 2) Fallback a matcher simple descargando características
                if result is None or not result.ok:
                    cap_tpl = sensor.downloadCharacteristics()
                    captured = DomainTemplate(person_id=-1, template=cap_tpl)
                    result = self.auth_service.authenticate(
                        captured_template=captured,
                        candidates=candidate_templates,
                        people=people,
                        threshold=threshold,
                        topn=topn,
                        requested_role=self.requested_interface,
                    )

                if result.ok and result.person:
                    pid = result.person.id
                    name = result.person.name
                    score = result.score
                    self.best = (pid, name, score)
                    print(f"🎉 IDENTIFICACIÓN EXITOSA: {name} (ID: {pid}) con puntuación {score}")
                    self._ui(lambda: log_file(f"✅ Identificación exitosa: {name} (ID: {pid}) con puntuación {score}"))
                    if self.requested_interface:
                        has_access, user_name, user_role = role_validator.validate_role_access(pid, self.requested_interface)
                        if has_access:
                            print(f"🔐 Usuario {name} tiene acceso al rol {self.requested_interface}")
                            self._ui(lambda: self._set_status(f"🔐 {user_role.upper()} IDENTIFICADO - Acceso concedido"))
                            self._ui(lambda: log_file(f"🔐 Acceso de {user_role} concedido"))
                            self._ui(lambda: desktop_alert_system.show_access_granted_alert(self.requested_interface, user_name))
                            self._ui(lambda: QTimer.singleShot(2000, self._open_requested_interface))
                        else:
                            print(f"❌ Usuario {name} no tiene acceso al rol {self.requested_interface}")
                            self._ui(lambda: self._set_status(f"❌ ACCESO DENEGADO - Rol incorrecto"))
                            self._ui(lambda: log_file(f"❌ Acceso denegado: {name} no es {self.requested_interface}"))
                            self._ui(lambda: desktop_alert_system.show_access_denied_alert(self.requested_interface, user_name))
                    else:
                        if is_administrator(pid, name):
                            print("🔐 Usuario identificado como ADMINISTRADOR")
                            self._ui(lambda: self._set_status("🔐 ADMINISTRADOR IDENTIFICADO - Acceso concedido"))
                            self._ui(lambda: log_file("🔐 Acceso de administrador concedido"))
                            self._ui(self._close_fingerprint_scan_window)
                            self._ui(lambda: QTimer.singleShot(100, lambda: self._open_requested_interface()))
                        else:
                            print("👤 Usuario identificado con acceso limitado")
                            self._ui(lambda: self._set_status("👤 USUARIO IDENTIFICADO - Acceso limitado"))
                            self._ui(lambda: log_file(f"👤 Usuario {name} identificado - Acceso limitado"))
                            self._ui(self._close_fingerprint_scan_window)
                            self._ui(lambda: QTimer.singleShot(100, lambda: self._show_user_access_interface(name, pid)))
                else:
                    print(f"❌ Sin coincidencias válidas o rol denegado. Motivo: {result.reason if result else 'unknown'}")
                    self._ui(lambda: self._set_status("❌ HUELLA NO RECONOCIDA"))
                    self._ui(lambda: log_file("❌ Huella no reconocida en el sistema"))
                    self._ui(lambda: desktop_alert_system.show_fingerprint_not_found_alert())
                    return
            except Exception as e:
                self._end_error(f"Error al comparar huella: {e}")
                return
        except Exception as e:
            print(f"❌ Error crítico en el escaneo de huella: {e}")
            self._end_error(f"Error crítico en el escaneo de huella: {e}")
        finally:
            self.working = False
            print("🏁 Proceso de escaneo finalizado")

    def _connect_arduino_bg(self):
        """Conecta al Arduino en segundo plano"""
        try:
            if not self.arduino_controller.connect():
                print("⚠️ Arduino no conectado al inicio")
                self._ui(lambda: log_file("⚠️ Arduino no conectado al inicio"))
        except Exception as e:
            print(f"❌ Error conectando Arduino: {e}")

    def _ui(self, func):
        """Ejecuta una función en el hilo de UI de Qt desde cualquier hilo."""
        try:
            if hasattr(self, '_dispatcher'):
                self._dispatcher.call.emit(func)
            else:
                # _dispatcher aún no inicializado (race condition al arrancar), usar QTimer
                QTimer.singleShot(0, func)
        except Exception as e:
            print(f"Error en _ui: {e}")

    def _show_user_access_interface(self, name: str, pid: int):
        QMessageBox.information(self, "👤 ACCESO DE USUARIO",
                                f"Usuario identificado: {name}\nID: {pid}\n\nAcceso limitado concedido.\nContacte al administrador para permisos adicionales.")

    def _show_emergency_pin_modal(self):
        """Muestra el modal para ingresar PIN numérico de emergencia."""
        try:
            self._stop_fingerprint_listener()
            
            from src.interfaces.dialog_utils import show_pin_input_dialog
            from PySide6.QtWidgets import QMessageBox
            from src.utils.db_utils import verify_emergency_pin
            
            def handle_verify(dlg, pin):
                if not pin or len(pin) != 4 or not pin.isdigit():
                    from src.interfaces.dialog_utils import show_toast
                    show_toast(self, "Error", "Por favor ingrese un PIN numérico válido de 4 dígitos.", "error")
                    return
                
                user = verify_emergency_pin(pin)
                if user:
                    dlg.accept()
                    self._handle_emergency_login(user)
                else:
                    from src.interfaces.dialog_utils import show_toast
                    show_toast(self, "Error", "PIN incorrecto o no autorizado.", "error")
            
            show_pin_input_dialog(
                parent=self, 
                title="Acceso de Emergencia", 
                message="Ingrese su PIN numérico de 4 dígitos para continuar.", 
                on_verify_callback=handle_verify
            )
            
        except Exception as e:
            from src.interfaces.dialog_utils import show_toast
            show_toast(self, "Error", f"Error abriendo modal de emergencia:\\n{e}", "error")

    def _handle_emergency_login(self, user):
        """Redirige al usuario según su rol después de verificar el PIN."""
        try:
            print(f"🚨 Login por PIN de Emergencia exitoso: {user['nombres']} {user['apellidos']}")
            self._stop_fingerprint_listener()
            
            role_id = user.get("tipo_personal_id")
            if role_id == 7:  # Administrador
                from src.interfaces.admin_interface import AdminInterface
                if not self.admin_interface:
                    self.admin_interface = AdminInterface(self)
                self.admin_interface._km.current_user = user
                self.admin_interface.show_admin_interface()
            elif role_id == 6:  # Seguridad
                from src.interfaces.security_interface import SecurityInterface
                if not self.security_interface:
                    self.security_interface = SecurityInterface(self, user)
                else:
                    self.security_interface.set_authenticated_user(user)
                self.security_interface.show_security_interface()
            else:
                from src.interfaces.dialog_utils import show_toast
                show_toast(self, "Error", "Rol de emergencia no soportado.", "error")
        except Exception as e:
            from src.interfaces.dialog_utils import show_toast
            show_toast(self, "Error", f"Error redirigiendo:\\n{e}", "error")

    def show_admin_view(self):
        """Método para mostrar directamente la vista de administrador"""
        try:
            print("👑 Accediendo directamente a la vista de administrador...")
            # Detener el listener cuando se abre desde el botón (para registrar huellas)
            self._stop_fingerprint_listener()

            from src.interfaces.admin_interface import AdminInterface
            if not self.admin_interface:
                self.admin_interface = AdminInterface(self)
            self.admin_interface.show_admin_interface()
        except Exception as e:
            print(f"❌ Error al abrir la vista de administrador: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Error al abrir la vista de administrador:\n{e}")

    def show_security_view(self):
        """Muestra directamente la interfaz de seguridad sin necesidad de huella"""
        try:
            print("🛡️ Abriendo interfaz de seguridad directamente...")
            from src.interfaces.security_interface import SecurityInterface
            if not self.security_interface:
                self.security_interface = SecurityInterface(self, None)
            self.security_interface.show_security_interface()
        except Exception as e:
            print(f"❌ Error: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Error abriendo seguridad:\n{e}")

    def cleanup(self):
        """Limpia recursos y detiene hilos antes de cerrar"""
        try:
            print("🧹 Iniciando limpieza de recursos...")

            # Detener el listener continuo si está activo
            if self.fingerprint_listener_active:
                print("⏸️ Deteniendo listener continuo...")
                self._stop_fingerprint_listener()

            # Detener el worker thread si está corriendo
            if self.working and self.worker is not None:
                print("⏸️ Deteniendo worker thread...")
                self.working = False
                if self.worker.is_alive():
                    self.worker.join(timeout=2.0)
                    if self.worker.is_alive():
                        print("⚠️ Worker thread no terminó a tiempo")

            # Cerrar modal de huella si está abierto
            if self.fingerprint_modal is not None:
                try:
                    self.fingerprint_modal.close()
                except Exception:
                    pass

            # Limpiar sistemas de alertas
            try:
                alert_system.cleanup()
                desktop_alert_system.cleanup()
            except Exception as e:
                print(f"⚠️ Error limpiando alertas: {e}")

            # Desconectar Arduino
            if hasattr(self, 'arduino_controller'):
                try:
                    print("🔌 Desconectando Arduino...")
                    self.arduino_controller.disconnect()
                except Exception as e:
                    print(f"⚠️ Error desconectando Arduino: {e}")

            print("✅ Limpieza completada")
        except Exception as e:
            print(f"⚠️ Error en limpieza: {e}")

    def force_exit(self):
        """Forzar salida completa de la aplicación"""
        if self._is_exiting:
            return
        self._is_exiting = True

        print("🛑 Forzando salida de la aplicación...")
        self.cleanup()

        app = QApplication.instance()
        if app:
            app.quit()


    def _on_global_rfid_detected(self, tag_code):
        """
        Manejador GLOBAL de RFID.
        Permite devolver llaves incluso si nadie ha iniciado sesión o si hay una ventana abierta.
        """
        # Delegar al hilo principal usando QTimer para evitar bloqueos
        QTimer.singleShot(0, lambda: self._process_global_rfid(tag_code))

    def _process_global_rfid(self, tag_code):
        print(f"📡 GLOBAL RFID DETECTED: {tag_code}")

        # Evitar procesamiento muy seguido (debounce simple)
        if hasattr(self, '_processing_global_rfid') and self._processing_global_rfid:
            return
        self._processing_global_rfid = True

        try:
            from src.utils.db_utils import db_connect, get_active_key_assignment_by_key_id, return_key_from_person

            # 1. Buscar llave
            with db_connect() as cnx:
                cur = cnx.cursor(dictionary=True)
                cur.execute("SELECT * FROM `keys` WHERE tag_code = %s", (tag_code,))
                key_data = cur.fetchone()
                cur.close()

            if not key_data:
                print(f"⚠️ Tag {tag_code} no registrado en sistema global")
                self._processing_global_rfid = False
                return

            key_id = key_data['id']
            key_status = key_data.get('status')
            key_label = key_data.get('codigo_llave') or key_data.get('label') or "Desconocida"
            print(f"🔍 DEBUG: Key Found - ID: {key_id}, Status: {key_status}, Label: {key_label}")

            # VALIDACIÓN ESTRICTA (REQUERIMIENTO DE USUARIO):
            # Solo permitir retorno si la llave fue reclamada (dispensed / IN_USE)
            if key_status not in ('dispensed', 'IN_USE'):
                print(f"⚠️ La llave ya está en el tambor (estado: {key_status}). Ignorando RFID para omitir acción.")
                self._processing_global_rfid = False
                return

            # 2. Verificar si está prestada (o en limbo)
            print(f"🔍 DEBUG: Calling get_active_key_assignment_by_key_id({key_id})...")
            assignment = get_active_key_assignment_by_key_id(key_id)
            print(f"🔍 DEBUG: Assignment Result: {assignment}")


            if not assignment:
                # Verificar si está en "limbo" (dispensada pero sin asignación)
                print(f"🔍 DEBUG: Checking Limbo. Status '{key_status}' in dispensed/IN_USE/available/OK?")

                # PERMITIR DEVOLUCIÓN SÓLO SI ESTÁ PRESTADA/DISPENSADA ('dispensed' o 'IN_USE')
                if key_status in ('dispensed', 'IN_USE'):
                     print(f"🔧 Llave en estado '{key_status}' detectada globalmente sin asignación activa. Forzando devolución/apertura.")
                     assignment = {'id': -1 * key_id, 'personal_id': 0, 'nombres': 'SICEFA', 'apellidos': 'Usuario'}
                else:
                    print(f"⚠️ La llave ya está en estado '{key_status}' (ya retornada o disponible). Ignorando RFID.")
                    self._processing_global_rfid = False
                    return

            # 3. Procesar Devolución
            assignment_id = assignment['id']
            person_name = f"{assignment.get('nombres','')} {assignment.get('apellidos','')}"
            print(f"✅ Llave GLOBAL prestada a: {person_name}. Iniciando devolución...")

            # Feedback visual global
            desktop_alert_system.show_fingerprint_success_alert(f"Devolviendo: {key_label}")
            QApplication.processEvents()

            # 4. Mover motor
            if self.arduino_controller:
                # Obtener ángulo desde wheel_slots
                angle = 0.0
                try:
                    with db_connect() as cnx2:
                        cur2 = cnx2.cursor()
                        cur2.execute("SELECT angle_deg FROM wheel_slots WHERE current_key_id = %s LIMIT 1", (key_id,))
                        res_angle = cur2.fetchone()
                        if res_angle:
                            angle = float(res_angle[0])
                except Exception as e_angle:
                    print(f"⚠️ Error obteniendo ángulo para llave {key_id}: {e_angle}")

                print(f"🔄 Moviendo motor a {angle}° para devolución...")
                self.arduino_controller.move_to_angle(angle)
            
            # --- NUEVA LÓGICA INTERACTIVA DE DEVOLUCIÓN ---
            def proceed_after_return():
                print("✅ Confirmación aceptada. Cerrando puerta y enviando a origen...")
                if self.arduino_controller:
                    self.arduino_controller.close_and_home()
                
                # 5. Registrar en BD y UI solo después de confirmar físicamente
                ok = return_key_from_person(assignment_id, "Devolución por RFID (Global)")
                if ok:
                     desktop_alert_system.show_key_returned_alert(key_label, person_name)
                else:
                     desktop_alert_system.show_generic_error("Error", "Fallo devolución global")
                self._processing_global_rfid = False

            def cancel_return():
                print("❌ Devolución global cancelada. Cerrando puerta y enviando a origen sin cambiar estado de la llave...")
                if self.arduino_controller:
                    self.arduino_controller.close_and_home()
                self._processing_global_rfid = False

            from src.interfaces.dialog_utils import show_confirm
            show_confirm(
                parent=self,
                title="Devolución de Llave",
                message=f"La compuerta está abierta.\n¿Confirma que ya ingresó la llave asignada a {person_name}?",
                on_confirm_callback=proceed_after_return,
                confirm_text="Sí, ya la devolví",
                on_cancel_callback=cancel_return
            )
            # NOTA: _processing_global_rfid se libera asíncronamente en el callback ahora.
            return

        except Exception as e:
            print(f"❌ Error GLOBAL RFID: {e}")
            import traceback
            traceback.print_exc()
        finally:
             self._processing_global_rfid = False

    def closeEvent(self, event):
        """Maneja el evento de cierre de la ventana (cuando presionas X)"""
        if self._is_exiting:
            event.accept()
            return

        print("🚪 Cerrando aplicación...")
        self.force_exit()
        event.accept()

    def on_closing(self):
        """Método llamado cuando la aplicación está por cerrarse"""
        if not self._is_exiting:
            self.force_exit()

    def _end_error(self, msg: str):
        error_msg = f"❌ ERROR EN ESCANEO DE HUELLA: {msg}"
        QTimer.singleShot(0, lambda: log_file(error_msg))
        QTimer.singleShot(0, lambda: self._set_status("🔴 ERROR EN ESCANEO DE HUELLA"))
        QTimer.singleShot(0, lambda: QMessageBox.critical(self, "🚨 ERROR", f"Error en el escaneo de huella:\n\n{msg}"))
        self.working = False

    def _end_info(self, msg: str):
        info_msg = f"ℹ️ INFORMACIÓN: {msg}"
        QTimer.singleShot(0, lambda: log_file(info_msg))
        QTimer.singleShot(0, lambda: self._set_status("ℹ️ INFORMACIÓN PROCESADA"))
        QTimer.singleShot(0, lambda: QMessageBox.information(self, "ℹ️ INFORMACIÓN", f"Información del sistema:\n\n{msg}"))
        self.working = False

    # ============ LECTOR BIOMÉTRICO AUTOMÁTICO PARA VISTA PRINCIPAL ============

    def _initialize_fingerprint_listener(self):
        """Inicializa el lector biométrico para escucha continua en la vista principal"""
        try:
            print("🔌 Inicializando lector biométrico para escucha continua...")
            log_file("🔌 Inicializando lector biométrico automático...")

            # Solo iniciar si hay candidatos cargados
            if not self.candidates:
                print("⚠️ No hay candidatos cargados, el lector se inicializará después")
                return

            # Iniciar el listener
            self._start_fingerprint_listener()
        except Exception as e:
            print(f"❌ Error inicializando lector biométrico: {e}")
            log_file(f"❌ Error inicializando lector biométrico: {e}")

    def _start_fingerprint_listener(self):
        """Inicia el listener continuo del lector biométrico"""
        try:
            # Si ya está activo, no hacer nada
            if self.fingerprint_listener_active:
                print("⚠️ El listener ya está activo")
                return

            # Si no hay candidatos, no iniciar
            if not self.candidates:
                print("⚠️ No hay candidatos cargados, no se puede iniciar el listener")
                return

            # Solo iniciar si la ventana principal está visible
            if not self.isVisible():
                print("⚠️ Ventana principal no visible, no se iniciará el listener")
                return

            print("🚀 Iniciando listener continuo del lector biométrico...")
            log_file("🚀 Iniciando escucha continua del lector biométrico...")

            self.fingerprint_listener_active = True

            # Iniciar el hilo de escucha
            self.fingerprint_listener_thread = threading.Thread(
                target=self._fingerprint_listener_worker,
                daemon=True
            )
            self.fingerprint_listener_thread.start()

            print("✅ Listener continuo iniciado")
            log_file("✅ Listener continuo del lector biométrico iniciado")

        except Exception as e:
            print(f"❌ Error iniciando listener: {e}")
            log_file(f"❌ Error iniciando listener: {e}")
            self.fingerprint_listener_active = False

    def _stop_fingerprint_listener(self):
        """Detiene el listener continuo del lector biométrico"""
        try:
            print("🛑 Deteniendo listener continuo del lector biométrico...")
            log_file("🛑 Deteniendo escucha continua del lector biométrico...")

            self.fingerprint_listener_active = False

            # Desconectar el sensor si existe
            if self.fingerprint_sensor:
                try:
                    self.fingerprint_sensor = None
                except Exception:
                    pass

            # Esperar a que el thread termine (máximo 2 segundos)
            if self.fingerprint_listener_thread and self.fingerprint_listener_thread.is_alive():
                self.fingerprint_listener_thread.join(timeout=2.0)

            print("✅ Listener continuo detenido")
            log_file("✅ Listener continuo del lector biométrico detenido")

        except Exception as e:
            print(f"⚠️ Error deteniendo listener: {e}")
            log_file(f"⚠️ Error deteniendo listener: {e}")

    def _fingerprint_listener_worker(self):
        """Worker thread que escucha continuamente huellas en la vista principal"""
        try:
            print("👂 Worker de escucha continua iniciado...")

            # Conectar al lector biométrico
            fp_mod, err = _import_pyfingerprint()
            if not fp_mod:
                print(f"❌ No se pudo importar pyfingerprint: {err}")
                self._ui(lambda: log_file(f"❌ Error importando pyfingerprint: {err}"))
                return

            PyFingerprint, F1, F2 = fp_mod

            # Intentar conectar al sensor
            try:
                print(f"🔌 Conectando al lector en {self.var_fp_port.get()}...")
                self.fingerprint_sensor = PyFingerprint(
                    self.var_fp_port.get().strip(),
                    int(self.var_fp_baud.get()),
                    0xFFFFFFFF,
                    0x00000000
                )

                if not self.fingerprint_sensor.verifyPassword():
                    print("❌ Contraseña del sensor incorrecta")
                    self.fingerprint_sensor = None
                    return

                print("✅ Sensor conectado - Escuchando huellas...")
                self._ui(lambda: self._set_status("👂 ESCUCHANDO HUELLAS - Coloque su dedo..."))
                self._ui(lambda: log_file("✅ Sensor conectado para escucha continua"))

            except Exception as e:
                err_msg = str(e)
                print(f"Error conectando al sensor: {err_msg}")
                self._ui(lambda _e=err_msg: log_file(f"Error conectando al sensor: {_e}"))
                self.fingerprint_sensor = None
                return

            # Loop continuo de escucha
            while self.fingerprint_listener_active:
                try:
                    if not self.fingerprint_sensor:
                        break

                    # Intentar leer imagen del sensor
                    if self.fingerprint_sensor.readImage():
                        print("✅ Huella detectada - Procesando...")
                        self._ui(lambda: self._set_status("✅ HUELLA DETECTADA - Procesando..."))
                        self._ui(lambda: log_file("✅ Huella detectada en vista principal"))

                        # Convertir imagen (ya está en buffer F1)
                        self.fingerprint_sensor.convertImage(F1)
                        print("✅ Imagen convertida a características")

                        # Obtener threshold
                        threshold = int(self.var_threshold.get())

                        # Buscar directamente en la base de datos usando el sensor
                        print("🔍 Buscando coincidencia en base de datos...")
                        matched_person = None
                        matched_score = 0

                        try:
                            # Obtener todas las personas con huellas de la tabla people
                            from src.utils.utils import db_connect
                            cnx = db_connect()
                            cur = cnx.cursor(dictionary=True)

                            # Obtener personas con biometric_code y sus tipos de personal
                            cur.execute("""
                                SELECT
                                    p.id,
                                    p.first_name,
                                    p.first_last_name,
                                    p.second_last_name,
                                    p.biometric_code,
                                    p.biometric_id,
                                    (
                                        SELECT r.name
                                        FROM users u
                                        JOIN role_user ru ON u.id = ru.user_id
                                        JOIN roles r ON ru.role_id = r.id
                                        WHERE u.person_id = p.id
                                        LIMIT 1
                                    ) as tipo_personal_nombre
                                FROM people p
                                WHERE p.biometric_code IS NOT NULL
                                  AND p.deleted_at IS NULL
                                ORDER BY p.id
                            """)
                            people_with_fingerprints = cur.fetchall()

                            print(f"🔍 Comparando contra {len(people_with_fingerprints)} personas con huellas...")

                            # Comparar con cada persona usando el sensor directamente
                            for person in people_with_fingerprints:
                                try:
                                    fingerprint_data = person['biometric_code']
                                    if not fingerprint_data:
                                        continue

                                    # Convertir a lista si es bytes
                                    if isinstance(fingerprint_data, bytes):
                                        fingerprint_list = list(fingerprint_data)
                                    elif isinstance(fingerprint_data, list):
                                        fingerprint_list = fingerprint_data
                                    else:
                                        continue

                                    # Cargar la huella de la BD en buffer2 (F2) y comparar
                                    self.fingerprint_sensor.uploadCharacteristics(F2, fingerprint_list)
                                    score = self.fingerprint_sensor.compareCharacteristics()

                                    if score >= threshold and score > matched_score:
                                        matched_score = score
                                        matched_person = person
                                        print(f"   ✅ Coincidencia encontrada: ID={person['id']}, Score={score}")
                                        # Si encontramos una muy buena coincidencia, podemos detener
                                        if score >= 90:  # Score muy alto, es muy probable que sea correcto
                                            break

                                except Exception as compare_err:
                                    # Continuar con la siguiente persona si hay error
                                    continue

                            if matched_person:
                                p_id = matched_person['id']
                                p_name_parts = [matched_person.get('first_name',''), matched_person.get('first_last_name','')]
                                full_name = " ".join([p for p in p_name_parts if p]).strip()

                                # Obtener biometric_id real de la BD
                                biometric_id = matched_person.get('biometric_id')

                                # Fallback si es NULL en DB (aunque debería existir)
                                if not biometric_id:
                                    biometric_id = f"INS-{p_id}"
                                    print(f"⚠️ Biometric ID no encontrado en BD, usando fallback: {biometric_id}")

                                print(f"🎉 Huella reconocida localmente: {full_name} ({biometric_id})")
                                self._ui(lambda: self._set_status(f"🔍 Verificando permisos para {full_name}..."))

                                # 🔍 VERIFICAR SI ES DEVOLUCIÓN O ENTREGA
                                # Consultamos si la persona tiene una llave "pendiente" por devolver
                                last_key = get_last_dispensed_key(p_id)

                                if last_key:
                                    # --- FLUJO DE DEVOLUCIÓN ---
                                    key_code = last_key.get('key_code', 'Unknown')
                                    print(f"🔄 Detectada llave pendiente: {key_code}. Iniciando devolución.")
                                    self._ui(lambda: self._set_status(f"🔄 DEVOLVIENDO LLAVE {key_code}..."))

                                    # Llamar API de Retorno
                                    return_response = return_key_api(biometric_id, last_key['key_id'], last_key['slot_id'])

                                    if return_response.get("returned"):
                                        # Éxito en devolución
                                        cmd = return_response.get("command", {})
                                        rotate_to = cmd.get("rotate_to")

                                        print(f"✅ Devolución autorizada. Abrir Slot a {rotate_to}°")
                                        self._ui(lambda: self._set_status(f"🫡 DEVOLUCIÓN AUTORIZADA: {full_name}"))

                                        # Mover motor para recibir la llave
                                        moved = False
                                        if rotate_to is not None:
                                            self._ui(lambda: self._set_status("🔄 ABRIENDO COMPARTIMENTO..."))
                                            if self.arduino_controller.move_to_angle(float(rotate_to)):
                                                moved = True
                                            else:
                                                desktop_alert_system.show_generic_error("Error Hardware", "No se pudo abrir el compartimento")

                                        if moved:
                                            self._ui(lambda: self._set_status("🔽 DEPOSITE LA LLAVE"))
                                            
                                            def proceed_after_main_return():
                                                print("✅ Confirmación aceptada. Cerrando puerta y enviando a origen...")
                                                if hasattr(self, 'arduino_controller') and self.arduino_controller:
                                                    self.arduino_controller.close_and_home()
                                                self._ui(lambda: self._set_status("✅ LLAVE DEVUELTA EXITOSAMENTE"))
                                                self._ui(lambda: desktop_alert_system.show_fingerprint_success_alert(f"Devolución registrada: {key_code}"))

                                            def cancel_main_return():
                                                print("❌ Devolución cancelada preventivamente. Cerrando puerta y enviando a origen sin cambiar estado de la llave...")
                                                if hasattr(self, 'arduino_controller') and self.arduino_controller:
                                                    self.arduino_controller.close_and_home()
                                                    
                                            from src.interfaces.dialog_utils import show_confirm
                                            self._ui(lambda: show_confirm(
                                                parent=self,
                                                title="Devolución de Llave (Automática)",
                                                message=f"La compuerta está abierta.\n¿Confirma que ya ingresó la llave {key_code} asignada a {full_name}?",
                                                on_confirm_callback=proceed_after_main_return,
                                                confirm_text="Sí, ya la devolví",
                                                on_cancel_callback=cancel_main_return
                                            ))

                                    else:
                                        # Falló devolución
                                        msg = return_response.get("message", "Error desconocido")
                                        print(f"❌ Error en devolución: {msg}")
                                        self._ui(lambda: self._set_status("❌ Error procesando devolución"))
                                        desktop_alert_system.show_generic_error("Error Devolución", msg)

                                else:
                                    # --- FLUJO DE ENTREGA (DISPENSAR) ---
                                    # EN LUGAR DE DISPENSAR AQUÍ, REDIRIGIMOS A LA VISTA DEL ROL
                                    # Y LA VISTA SE ENCARGARÁ DE VERIFICAR Y DISPENSAR

                                    user_role = matched_person.get('tipo_personal_nombre', 'Usuario')
                                    if not user_role:
                                        user_role = 'Usuario'

                                    print(f"🔄 Redirigiendo a vista de {user_role} para validación y entrega...")
                                    self._ui(lambda: self._set_status(f"🔐 {user_role.upper()} RECONOCIDO - Redirigiendo..."))

                                    # Llamar a redirect_by_role con flag auto_dispense
                                    # Usamos _ui para ejecutar en el hilo principal
                                    self._ui(lambda: self._redirect_by_role(p_id, full_name, user_role, auto_dispense=True))

                                    # Detener este loop de escucha para permitir la transición
                                    # El listener se detendrá en _redirect_by_role -> _open_requested_interface
                                    break

                                # Pausa para evitar lecturas múltiples inmediatas
                                time.sleep(4)
                                self._ui(lambda: self._set_status("👂 ESCUCHANDO HUELLAS - Coloque su dedo..."))

                                # Reiniciar loop para nueva lectura
                                continue
                            else:
                                print(f"❌ No se encontró coincidencia (threshold: {threshold})")
                                self._ui(lambda: self._set_status("❌ HUELLA NO RECONOCIDA"))
                                self._ui(lambda: log_file(f"❌ Huella no reconocida - Score máximo: {matched_score}, Threshold: {threshold}"))

                                # Mostrar Alerta Visual (User Request)
                                self._ui(self._show_unregistered_fingerprint_alert)

                                # Cerrar conexión
                                try:
                                    cur.close()
                                    cnx.close()
                                except:
                                    pass
                                time.sleep(2)

                            # Agregar delay después de leer huella para evitar error de paquete
                            time.sleep(0.5)

                        except Exception as db_err:
                            print(f"❌ Error buscando en base de datos: {db_err}")
                            import traceback
                            traceback.print_exc()
                            self._ui(lambda: log_file(f"❌ Error buscando en BD: {db_err}"))
                            time.sleep(2)

                    # Pequeña pausa para no saturar el CPU
                    time.sleep(0.3)

                except Exception as e:
                    error_str = str(e)
                    # Algunos errores son normales (ej: "No finger")
                    # También ignoramos 'header' errors para no spammear el log
                    if "No finger" not in error_str and "no finger" not in error_str.lower() and "header" not in error_str.lower():
                        print(f"⚠️ Error en escucha continua: {e}")
                        log_file(f"⚠️ Error en escucha continua: {e}")

                    # Pausa de seguridad para evitar spam masivo de errores
                    if "header" in error_str.lower():
                        time.sleep(2.0)
                    else:
                        time.sleep(0.5)

        except Exception as e:
            print(f"❌ Error crítico en worker de escucha: {e}")
            self._ui(lambda: log_file(f"❌ Error crítico en worker de escucha: {e}"))
        finally:
            # Limpiar sensor
            if self.fingerprint_sensor:
                try:
                    self.fingerprint_sensor = None
                except Exception:
                    pass
            self.fingerprint_listener_active = False
            print("🏁 Worker de escucha continua finalizado")

    def _redirect_by_role(self, user_id: int, user_name: str, user_role: str, auto_dispense: bool = False):
        """Redirige al usuario a la interfaz correspondiente según su rol"""
        try:
            # Guardar flag de auto_dispense
            self.auto_dispense_active = auto_dispense

            print(f"🚪 Redirigiendo usuario {user_name} (rol: {user_role})...")
            log_file(f"🚪 Redirigiendo usuario {user_name} (rol: {user_role})...")

            # Normalizar el rol a mayúsculas para comparación
            role_upper = user_role.upper()

            # Mapear rol a interfaz
            role_to_interface = {
                'ADMINISTRADOR': 'admin',
                'ADMIN': 'admin',
                'INSTRUCTOR': 'instructor',
                'SEGURIDAD': 'security',
                'LIMPIEZA': 'cleaning',
                'ASEO': 'cleaning',
                'ADMINISTRATIVO': 'administrative',
            }

            # Buscar la interfaz correspondiente
            interface_key = None
            for role_key, interface in role_to_interface.items():
                if role_key in role_upper:
                    interface_key = interface
                    break

            if not interface_key:
                print(f"⚠️ Rol '{user_role}' no tiene interfaz asociada")
                self._set_status(f"⚠️ ROL '{user_role}' NO RECONOCIDO")
                # Usar el sistema de alertas mejorado (Tema Ámbar/Naranja)
                desktop_alert_system.show_access_denied_alert(user_role)

                # Reactivar el listener si no se redirigió
                QTimer.singleShot(2000, self._start_fingerprint_listener)
                return

            # Guardar información del usuario identificado
            self.best = (user_id, user_name, 100)  # Score simbólico

            # Establecer la interfaz solicitada
            self.requested_interface = interface_key

            # Mostrar mensaje de bienvenida
            self._set_status(f"🔐 {user_role.upper()} IDENTIFICADO - Redirigiendo...")
            desktop_alert_system.show_access_granted_alert(interface_key, user_name)

            # Redirigir después de un breve delay
            QTimer.singleShot(1500, self._open_requested_interface)

        except Exception as e:
            print(f"❌ Error redirigiendo por rol: {e}")
            log_file(f"❌ Error redirigiendo por rol: {e}")
            import traceback
            traceback.print_exc()
            # Reactivar el listener en caso de error
            QTimer.singleShot(2000, self._start_fingerprint_listener)

    def _show_unregistered_fingerprint_alert(self):
        """
        Muestra una alerta profesional (Custom Dialog) cuando la huella no está registrada.
        """
        if self._is_showing_alert:
            return

        self._is_showing_alert = True

        # --- CUSTOM DIALOG PARA MAYOR IMPACTO VISUAL ---
        alert = QDialog(self)
        alert.setWindowTitle("ACCESO DENEGADO")
        alert.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Dialog)
        alert.setAttribute(Qt.WA_TranslucentBackground)

        # Layout principal
        layout = QVBoxLayout(alert)
        layout.setContentsMargins(0, 0, 0, 0)

        # Contenedor con borde y sombra
        container = QFrame()
        container.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                border: 2px solid #dc3545; /* Borde Rojo */
            }
        """)
        # Sombra
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 80))
        shadow.setOffset(0, 5)
        container.setGraphicsEffect(shadow)

        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(20, 20, 20, 20)
        container_layout.setSpacing(15)

        # 1. Icono y Título
        header_layout = QHBoxLayout()
        icon_label = QLabel("⛔") # O usar un icono de FontAwesome/SVG si tuviéramos
        icon_label.setStyleSheet("font-size: 40px; border: none;")
        icon_label.setAlignment(Qt.AlignCenter)

        title_label = QLabel("ACCESO DENEGADO")
        title_label.setStyleSheet("font-family: 'Segoe UI'; font-size: 22px; font-weight: bold; color: #dc3545; border: none;")
        title_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

        header_layout.addWidget(icon_label)
        header_layout.addSpacing(10)
        header_layout.addWidget(title_label)
        header_layout.addStretch()

        container_layout.addLayout(header_layout)

        # 2. Línea separadora
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background-color: #e9ecef; border: none; max-height: 1px;")
        container_layout.addWidget(line)

        # 3. Mensaje
        msg_label = QLabel()
        msg_label.setTextFormat(Qt.RichText)
        msg_label.setText(
            "<p style='font-size: 16px; color: #333;'>La huella digital escaneada <b style='color: #dc3545;'>NO está registrada</b> en el sistema.</p>"
            "<p style='font-size: 14px; color: #666;'>Si considera que esto es un error, por favor contacte al <b>Administrador del Sistema</b> para verificar su registro biométrico.</p>"
        )
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet("border: none;")
        container_layout.addWidget(msg_label)

        # 4. Botón Cerrar
        btn_close = QPushButton("ENTENDIDO")
        btn_close.setCursor(Qt.PointingHandCursor)
        btn_close.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                font-weight: bold;
                font-size: 14px;
                padding: 10px 20px;
                border-radius: 6px;
                border: none;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
            QPushButton:pressed {
                background-color: #bd2130;
            }
        """)
        btn_close.clicked.connect(alert.accept)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_close)
        btn_layout.addStretch()

        container_layout.addLayout(btn_layout)

        # Add container to main layout
        layout.addWidget(container)

        # Ejecutar alerta
        alert.exec()

        # Resetear flag
        self._is_showing_alert = False

        # Reiniciar listener
        QTimer.singleShot(1000, self._start_fingerprint_listener)

# ============ FUNCIÓN PRINCIPAL ============
def main():
    try:
        qt_app = QApplication.instance() or QApplication([])
        qt_app.setQuitOnLastWindowClosed(False)
        styles.setup_futuristic_styles(qt_app)
        win = App()
        win.show()
        win.showFullScreen()
        qt_app.aboutToQuit.connect(win.on_closing)
        qt_app.exec()
    except Exception as e:
        print(f"❌ ERROR CRÍTICO en la aplicación principal: {e}")
        log_file(f"❌ ERROR CRÍTICO en la aplicación principal: {e}")
        try:
            tmp_app = QApplication.instance() or QApplication([])
            QMessageBox.critical(None, "🚨 ERROR CRÍTICO", f"Error crítico en la aplicación:\n\n{e}\n\nLa aplicación se cerrará.")
        except Exception:
            pass


if __name__ == "__main__":
    main()
