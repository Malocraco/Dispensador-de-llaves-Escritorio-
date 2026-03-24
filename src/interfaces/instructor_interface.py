#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
instructor_interface.py
- Interfaz de instructor (PySide6)
"""

from src.utils import styles
from src.config.config import *
from src.utils.utils import *
from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QWidget, QMessageBox, QPushButton, 
    QApplication, QDialog, QScrollArea, QFrame, QSizePolicy, QGridLayout, 
    QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFontMetrics, QFont, QPixmap
import os
from src.core.key_manager import KeyManager
from src.core.fingerprint_validator import FingerprintValidator
from src.utils.db_utils import get_instructor_week_schedule, get_personal_by_id, db_connect
from typing import List, Dict, Any
from src.interfaces.dialog_utils import CleanCloseDialog
from src.infra.api.repositories import authenticate_biometric_id, confirm_dispense
from PySide6.QtCore import Qt, QTimer
from src.core.desktop_alerts import desktop_alert_system

class InstructorInterface:
    def __init__(self, parent, user: dict | None = None, auto_dispense: bool = False):
        self.parent = parent
        self._km = KeyManager()
        self.auto_dispense = auto_dispense
        self.processing_auto_dispense = False
        # Si viene el usuario autenticado, establecerlo para no pedir huella otra vez
        try:
            if user and 'id' in user:
                full = get_personal_by_id(int(user['id']))
                if full:
                    self._km.current_user = full
        except Exception:
            pass
        self._schedule_data = None
        self._status_by_day = {}

    def set_user(self, user: dict | None):
        """Actualiza el usuario actual de la interfaz"""
        try:
            if user and 'id' in user:
                full = get_personal_by_id(int(user['id']))
                if full:
                    self._km.current_user = full
                    print(f"✅ Usuario actualizado en InstructorInterface: {full.get('nombres')} {full.get('apellidos')}")
            else:
                self._km.current_user = None
        except Exception as e:
            print(f"⚠️ Error actualizando usuario en InstructorInterface: {e}")

    def set_auto_dispense(self, active: bool):
        """Establece si se debe ejecutar el dispensado automático al mostrar"""
        self.auto_dispense = active
        
    def show_instructor_interface(self):
        try:
            from PySide6.QtWidgets import (
                QDialog, QVBoxLayout, QHBoxLayout, QLabel, QWidget, QPushButton, 
                QScrollArea, QFrame, QSizePolicy, QGridLayout, QGraphicsDropShadowEffect
            )
            from PySide6.QtGui import QColor, QPalette, QBrush, QLinearGradient
            from datetime import date
            
            # --- COLOR PALETTE (Professional & Modern) ---
            colors = {
                "bg": "#f8f9fa",            # Light Gray Background
                "primary": "#1e3a8a",       # Deep Blue
                "accent": "#f59e0b",        # Amber/Orange
                "success": "#10b981",       # Green
                "danger": "#ef4444",        # Red
                "text_dark": "#1f2937",     # Dark Gray
                "text_light": "#6b7280",    # Light Gray
                "white": "#ffffff",
                "card_shadow": "#e5e7eb"
            }
            
            self.window = CleanCloseDialog(self.parent)
            self.window.setWindowTitle("Portal del Instructor - SICEFA")
            self.window.setModal(False)
            self.window.showFullScreen()
            self.window.setStyleSheet(f"background-color: {colors['bg']}; font-family: 'Segoe UI', sans-serif;")
            
            # Root Layout
            root_layout = QVBoxLayout(self.window)
            root_layout.setContentsMargins(0, 0, 0, 0)
            root_layout.setSpacing(0)
            
            # --- HEADER ---
            header = QWidget()
            header.setFixedHeight(80)
            header.setStyleSheet(f"background-color: {colors['white']}; border-bottom: 1px solid #e5e7eb;")
            header_layout = QHBoxLayout(header)
            header_layout.setContentsMargins(40, 0, 40, 0)
            
            # Logo Area
            logo_container = QWidget()
            logo_layout = QHBoxLayout(logo_container)
            logo_layout.setContentsMargins(0,0,0,0)
            logo_label = QLabel("⚡") # Placeholder for Logo
            logo_label.setStyleSheet(f"font-size: 28px; color: {colors['primary']};")
            title_label = QLabel("SICEFA | Instructor")
            title_label.setStyleSheet(f"font-size: 22px; font-weight: 700; color: {colors['primary']}; margin-left: 10px;")
            logo_layout.addWidget(logo_label)
            logo_layout.addWidget(title_label)
            
            # User Info Area
            user_name = "INSTRUCTOR"
            if self._km.current_user:
                n = self._km.current_user.get('nombres', '').split()[0]
                a = self._km.current_user.get('apellidos', '').split()[0]
                user_name = f"{n} {a}".upper()
                
            user_info = QLabel(f"Hola, {user_name}")
            user_info.setStyleSheet(f"font-size: 16px; color: {colors['text_dark']}; font-weight: 600;")
            
            # Close Button
            close_btn = QPushButton("Salir")
            close_btn.setCursor(Qt.PointingHandCursor)
            close_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {colors['primary']}; color: white; border-radius: 6px;
                    padding: 8px 16px; font-weight: 600; font-size: 14px; border: none;
                }}
                QPushButton:hover {{ background-color: #1e40af; }}
            """)
            close_btn.clicked.connect(self.window.close)
            
            header_layout.addWidget(logo_container)
            header_layout.addStretch()
            header_layout.addWidget(user_info)
            header_layout.addSpacing(20)
            header_layout.addWidget(close_btn)
            
            root_layout.addWidget(header)
            
            # --- MAIN CONTENT ---
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.setStyleSheet("background: transparent;")
            
            content_widget = QWidget()
            content_layout = QVBoxLayout(content_widget)
            content_layout.setContentsMargins(40, 40, 40, 40)
            content_layout.setSpacing(30)
            
            # 1. Welcome Banner
            welcome_card = QWidget()
            welcome_card.setStyleSheet(f"""
                background-color: {colors['primary']}; 
                border-radius: 12px;
            """)
            welcome_card.setFixedHeight(120)
            welcome_layout = QHBoxLayout(welcome_card)
            welcome_layout.setContentsMargins(40, 0, 40, 0)
            
            welcome_text = QLabel(f"Bienvenido de nuevo, {user_name}")
            welcome_text.setStyleSheet("font-size: 28px; font-weight: 700; color: white;")
            
            date_label = QLabel(date.today().strftime("%A, %d de %B de %Y").capitalize())
            date_label.setStyleSheet("font-size: 18px; color: rgba(255,255,255,0.8);")
            
            wl_v = QVBoxLayout()
            wl_v.setAlignment(Qt.AlignVCenter)
            wl_v.addWidget(welcome_text)
            wl_v.addWidget(date_label)
            
            welcome_layout.addLayout(wl_v)
            welcome_layout.addStretch()
            # Add subtle icon or illustration here if available
            
            content_layout.addWidget(welcome_card)
            
            # 2. Current Status Section (Grid)
            status_label = QLabel("TU PROGRAMACIÓN DE HOY")
            status_label.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {colors['text_dark']}; letter-spacing: 0.5px;")
            content_layout.addWidget(status_label)
            
            self._render_schedule_grid_redesigned(content_layout, colors)
            
            content_layout.addStretch()
            scroll.setWidget(content_widget)
            root_layout.addWidget(scroll)

            # Si hay auto_dispense pendiente, programarlo
            if self.auto_dispense:
                print("⏳ Programando dispensado automático en 1.5s...")
                QTimer.singleShot(1500, self._process_auto_dispense)
            
            # --- CONEXIÓN RFID ---
            # Conectar señal de RFID si el controlador existe
            if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                try:
                    self.parent.arduino_controller.signals.rfid_detected.connect(self._on_rfid_detected)
                    print("📡 Escuchando señales RFID en Interfaz de Instructor")
                except Exception as e:
                    print(f"⚠️ No se pudo conectar señal RFID: {e}")

        except Exception as e:
            print(f"❌ Error mostrando interfaz de instructor: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self.parent, "Error", f"Error crítico:\n{e}")

    def _on_rfid_detected(self, tag_code):
        """Maneja la detección de un TAG RFID (Thread-Safe)"""
        # Delegar al hilo principal usando QTimer para evitar bloqueos
        QTimer.singleShot(0, lambda: self._process_rfid_tag(tag_code))
        
    def _process_rfid_tag(self, tag_code):
        """Lógica real de procesamiento del TAG"""
        # IMPORTANTE: Deshabilitamos el procesamiento local aquí para evitar duplicidad
        # con el manejador global de MainWindow (_on_global_rfid_detected).
        # El manejador global ya detecta si esta ventana está abierta, pero para devoluciones
        # queremos que solo UNO maneje el evento.
        
        print(f"📡 TAG Recibido en UI: {tag_code} (Delegando a manejador global)")
        return
        
        # --- CÓDIGO ANTERIOR DESHABILITADO ---
        # print(f"📡 TAG Recibido en UI: {tag_code}")
        # 
        # # Evitar procesamiento múltiple
        # if self.processing_auto_dispense:
        #     return
        #     
        # # Podríamos añadir un flag _processing_rfid si fuera necesario
        # if hasattr(self, '_processing_rfid') and self._processing_rfid:
        #     print("⏳ Ignorando TAG: Procesamiento anterior en curso")
        #     return
        # self._processing_rfid = True

        try:
            # 1. Buscar llave asociada al TAG
            with db_connect() as cnx:
                cur = cnx.cursor(dictionary=True)
                cur.execute("SELECT * FROM `keys` WHERE tag_code = %s", (tag_code,))
                key_data = cur.fetchone()
                cur.close()
            
            if not key_data:
                print(f"⚠️ Tag {tag_code} no registrado")
                desktop_alert_system.show_generic_error("TAG NO REGISTRADO", f"El dispositivo {tag_code} no está asociado a ninguna llave.")
                self._processing_rfid = False
                return
            
            key_id = key_data['id']
            key_label = key_data.get('codigo_llave') or key_data.get('label') or "Desconocida"
            
            print(f"🔑 Tag corresponde a llave: {key_label} (ID: {key_id})")
            
            # 2. Verificar si la llave está PRESTADA (tiene asignación activa)
            from src.utils.db_utils import get_active_key_assignment_by_key_id, return_key_from_person
            assignment = get_active_key_assignment_by_key_id(key_id)
            
            if not assignment:
                # Si no hay asignación activa, tal vez la llave ESTÁ disponible y el usuario la está devolviendo por error?
                # O tal vez queremos dispensarla? (Por ahora asumimos devolución)
                print(f"⚠️ Llave {key_label} no figura como prestada.")
                # desktop_alert_system.show_generic_error("LLAVE NO PRESTADA", f"La llave {key_label} ya figura como disponible.")
                
                # Check if it is "Limbo" (dispensed but no assignment) - handled by get_active_key_assignment_by_key_id fallback
                # If we are here, it means check failed or key is really IDLE
                
                if key_data.get('status') in ('dispensed', 'IN_USE'):
                     # Force return anyway for limbo keys
                     print("🔧 Llave en estado inconsistente/limbo. Forzando devolución.")
                     assignment = {'id': -1 * key_id, 'personal_id': 0, 'nombres': 'Limbo', 'apellidos': 'User'}
                else:
                     desktop_alert_system.show_generic_error("Información", f"La llave {key_label} ya está en el sistema.")
                     self._processing_rfid = False
                     return
            
            # 3. Procesar Devolución
            assignment_id = assignment['id']
            person_name = f"{assignment.get('nombres','')} {assignment.get('apellidos','')}"
            
            print(f"✅ Llave prestada a: {person_name}. Iniciando devolución...")
            
            # Mostrar alerta visual INMEDIATA (no esperar a DB/Arduino)
            desktop_alert_system.show_fingerprint_success_alert(f"Devolviendo: {key_label}")
            QApplication.processEvents() # Actualizar UI
            
            # 4. Mover motor (Síncrono, puede tomar 1-2s)
            if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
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

                # Usar move_to_angle para que abra puerta y quede esperando
                print(f"🔄 Moviendo motor a {angle}° para devolución...")
                self.parent.arduino_controller.move_to_angle(angle)
            
            # --- NUEVA LÓGICA INTERACTIVA DE DEVOLUCIÓN ---
            def proceed_after_return():
                print("✅ Confirmación aceptada. Cerrando puerta y enviando a origen...")
                if self.parent and hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                    self.parent.arduino_controller.close_and_home()
                
                # 5. Registrar devolución en BD local (db_utils)
                print(f"💾 Registrando devolución en base de datos local...")
                ok = return_key_from_person(assignment_id, "Devolución por RFID")
                
                if ok:
                     print("✅ Devolución registrada localmente")
                     desktop_alert_system.show_key_returned_alert(key_label, person_name)
                     
                     # Actualizar UI si es necesario
                     from datetime import date
                     day_str = date.today().strftime('%Y-%m-%d')
                     if day_str in self._status_by_day:
                         self._status_by_day[day_str] = False
                         self._populate_day(day_str)
                else:
                     print("❌ Fallo al registrar devolución local")
                     desktop_alert_system.show_generic_error("Error", "No se pudo registrar la devolución en base de datos")

                if hasattr(self, 'window') and self.window:
                    self.window.close()

            def cancel_return():
                print("❌ Devolución cancelada. Cerrando puerta y enviando a origen sin cambiar estado de la llave...")
                if self.parent and hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                    self.parent.arduino_controller.close_and_home()

                if hasattr(self, 'window') and self.window:
                    self.window.close()

            from src.interfaces.dialog_utils import show_confirm
            show_confirm(
                parent=self.parent,
                title="Devolución de Llave",
                message=f"La compuerta está abierta.\n¿Confirma que ya ingresó la llave asignada a {person_name}?",
                on_confirm_callback=proceed_after_return,
                confirm_text="Sí, ya la devolví",
                on_cancel_callback=cancel_return
            )

        except Exception as e:
            print(f"❌ Error procesando RFID: {e}")
            import traceback
            traceback.print_exc()
            desktop_alert_system.show_generic_error("Error RFID", str(e))
        finally:
            self._processing_rfid = False

    def _process_auto_dispense(self):
        """Procesa el dispensado automático después de cargar la interfaz"""
        from src.utils.db_utils import log_desktop_access
        
        if not self._km.current_user or self.processing_auto_dispense:
            return

        self.processing_auto_dispense = True
        self.auto_dispense = False # Consumir flag
        
        try:
            user_db_id = self._km.current_user['id']
            biometric_id = self._km.current_user.get('biometric_id')
            
            # Fallback si no hay biometric_id (aunque debería haber si está registrado)
            if not biometric_id:
                print(f"⚠️ Usuario {user_db_id} no tiene biometric_id. Usando ID numérico.")
                biometric_id = str(user_db_id)
                
            full_name = f"{self._km.current_user.get('nombres', '')} {self._km.current_user.get('apellidos', '')}"
            
            print(f"🔄 Iniciando proceso de auto-dispensado para {full_name} (Biometric ID: {biometric_id})")
            
            # 1. Autenticación vía API
            try:
                auth_response = authenticate_biometric_id(biometric_id)
            except Exception as e:
                print(f"❌ Error API: {e}")
                log_desktop_access(biometric_id, user_db_id, "API_ERROR", str(e))
                self.processing_auto_dispense = False
                return

            if auth_response and auth_response.get("authorized"):
                # Autorizado
                key_info = auth_response.get("key", {})
                slot_info = auth_response.get("slot", {})
                command = auth_response.get("command", {})
                
                key_id = key_info.get("id")
                slot_id = slot_info.get("id")
                rotate_to = command.get("rotate_to")
                
                print(f"✅ Autorizado. Dispensar Key {key_id} (Slot {slot_id}) a {rotate_to}°")
                desktop_alert_system.show_fingerprint_success_alert(f"Acceso Concedido: {full_name}")
                
                # Mover Arduino
                if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller and rotate_to is not None:
                    def move_motor_action():
                        try:
                            rotate_float = float(rotate_to)
                            print(f"🔄 Moviendo motor a {rotate_float}°...")
                            if self.parent.arduino_controller.move_to_angle(rotate_float):
                                print(f"✅ Motor movido exitosamente")
                                
                                # --- LÓGICA INTERACTIVA CON SERVO ---
                                def proceed_after_pickup():
                                    print("✅ Confirmación aceptada. Registrando entrega, cerrando puerta y enviando a origen...")
                                    
                                    # 1. Registro local de entrega solo SI confirma el retiro
                                    try:
                                        from src.utils.db_utils import assign_key_to_person, get_active_key_assignment_by_key_id
                                        current_assignment = get_active_key_assignment_by_key_id(key_id)
                                        is_historical = current_assignment and current_assignment.get('estado') == 'HISTORICAL'
                                        
                                        if not current_assignment or is_historical or current_assignment.get('personal_id') != user_db_id:
                                            print(f"💾 Registrando entrega localmente para {full_name} (Key {key_id})")
                                            assign_key_to_person(user_db_id, key_id, slot_id)
                                        else:
                                            print(f"⚠️ La llave {key_id} ya figura asignada activamente a {full_name}. Se omite nuevo registro.")
                                    except Exception as e_log:
                                        print(f"⚠️ Error registrando entrega local: {e_log}")

                                    # 2. Mover hardware a 0 (Home) y cerrar servo
                                    if self.parent and hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                                        self.parent.arduino_controller.close_and_home()
                                    
                                    # 3. Confirmar al servidor API
                                    self._confirm_dispense_action(key_id, slot_id, full_name)

                                    if hasattr(self, 'window') and self.window:
                                        self.window.close()

                                def cancel_pickup():
                                    print("❌ Retiro cancelado. Cerrando puerta y enviando a origen sin cambiar estado de la llave...")
                                    if self.parent and hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                                        self.parent.arduino_controller.close_and_home()

                                    if hasattr(self, 'window') and self.window:
                                        self.window.close()

                                from src.interfaces.dialog_utils import show_confirm
                                show_confirm(
                                    parent=self.parent,
                                    title="Llave Lista para Retiro",
                                    message=f"La compuerta está abierta.\n¿Confirma que ha retirado la llave asignada para {full_name}?",
                                    on_confirm_callback=proceed_after_pickup,
                                    confirm_text="Sí, ya la retiré",
                                    on_cancel_callback=cancel_pickup
                                )
                            else:
                                print(f"❌ Falló movimiento del motor")
                                desktop_alert_system.show_generic_error("Error Hardware", "Dispensador desconectado físicamente")
                                log_desktop_access(biometric_id, user_db_id, "HARDWARE_ERROR", "Motor move failed")
                        except Exception as ex:
                            print(f"❌ Error moviendo motor: {ex}")
                            err_str = str(ex)
                            log_desktop_access(biometric_id, user_db_id, "HARDWARE_ERROR", err_str[:150] + "...") # Evitar Data too long SQL
                    
                    # Ejecutar movimiento tras breve pausa
                    QTimer.singleShot(1000, move_motor_action)
                else:
                    print(f"⚠️ No hay controlador Arduino o ángulo inválido")
                    log_desktop_access(biometric_id, user_db_id, "CONFIG_ERROR", "No Arduino controller")
            else:
                # Denegado
                message = auth_response.get("message", "No autorizado")
                reason = auth_response.get("reason", "UNKNOWN")
                
                # LOG DE FALLO
                log_desktop_access(biometric_id, user_db_id, "AUTH_DENIED", f"{reason} - {message}")
                
                if reason == "NO_ACTIVE_SCHEDULE":
                    print(f"⛔ Fuera de Horario: {full_name}")
                    desktop_alert_system.show_access_denied_alert("SIN PROGRAMACIÓN", full_name)
                else:
                    print(f"⛔ Acceso denegado: {message}")
                    desktop_alert_system.show_access_denied_alert(message, full_name)

        except Exception as e:
            print(f"❌ Error en auto-dispense: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.processing_auto_dispense = False

    def _confirm_dispense_action(self, key_id, slot_id, user_name):
        """Confirma la entrega de la llave tras el tiempo de retiro"""
        try:
            if confirm_dispense(key_id, slot_id):
                print("✅ Entrega confirmada en servidor")
                desktop_alert_system.show_fingerprint_success_alert(f"Llave entregada a {user_name}")
            else:
                print("⚠️ Error confirmando entrega")
        except Exception as e:
            print(f"❌ Error en confirmación: {e}")

    def _render_schedule_grid_redesigned(self, parent_layout, colors):
        from src.utils.db_utils import get_daily_programming_from_db
        from datetime import date, datetime, timedelta, time
        
        grid = QGridLayout()
        grid.setSpacing(20)
        
        # --- DATA FETCHING & LOGIC FIX ---
        current_class = None
        next_class = None
        status_msg = "No tienes asignaciones por ahora."
        
        try:
            person_id = self._km.current_user.get('id') if self._km.current_user else None
            # person_id = 144122 # DEBUG HARDCODED if needed for testing
            
            if person_id:
                today_str = date.today().strftime("%Y-%m-%d")
                schedule = get_daily_programming_from_db(today_str, person_id)
                
                # --- TIME NORMALIZATION HELPER ---
                def normalize_time(t):
                    if isinstance(t, timedelta):
                        total_seconds = int(t.total_seconds())
                        hours = total_seconds // 3600
                        minutes = (total_seconds % 3600) // 60
                        return time(hours, minutes)
                    elif isinstance(t, str):
                        try: return datetime.strptime(t, "%H:%M:%S").time()
                        except: pass
                    return t # Already time or None

                # Normalize schedule items
                valid_schedule = []
                for item in schedule:
                    item['start_time_obj'] = normalize_time(item.get('start_time'))
                    item['end_time_obj'] = normalize_time(item.get('end_time'))
                    if item['start_time_obj'] and item['end_time_obj']:
                        valid_schedule.append(item)
                
                # Sort
                valid_schedule.sort(key=lambda x: x['start_time_obj'])
                
                now = datetime.now().time()
                
                # Find Current and Next
                for item in valid_schedule:
                    s = item['start_time_obj']
                    e = item['end_time_obj']
                    if s <= now <= e:
                        current_class = item
                        break
                    if s > now and next_class is None:
                        next_class = item
                
                # Fallbck: if no current/next but list exists, maybe user arrived late?
                # Or just show the last one? Let's just stick to Current/Next logic.
                
            else:
                status_msg = "Error: Usuario no identificado."
                
        except Exception as e:
            print(f"Error logic: {e}")
            status_msg = "Error al cargar datos."

        # --- RENDER CARDS ---
        
        # If we have a current class, show big details
        if current_class:
            self._create_main_class_card(grid, current_class, "CLASE ACTUAL", colors, active=True)
            if next_class:
                self._create_secondary_class_card(grid, next_class, "SIGUIENTE CLASE", colors, row=0, col=1)
        
        elif next_class:
             # No active class, but upcoming
            self._create_main_class_card(grid, next_class, "PRÓXIMA CLASE", colors, active=False)
        
        else:
            # Empty State
            empty_widget = QWidget()
            empty_widget.setStyleSheet(f"background-color: white; border-radius: 12px; border: 1px dashed {colors['text_light']};")
            empty_layout = QVBoxLayout(empty_widget)
            empty_layout.setContentsMargins(40, 60, 40, 60)
            
            msg = QLabel(status_msg if not valid_schedule else "¡Has terminado por hoy! No hay más clases programadas.")
            msg.setAlignment(Qt.AlignCenter)
            msg.setStyleSheet(f"font-size: 18px; color: {colors['text_light']};")
            empty_layout.addWidget(msg)
            
            grid.addWidget(empty_widget, 0, 0, 1, 2)

        parent_layout.addLayout(grid)

    def _create_main_class_card(self, grid, data, title, colors, active=True):
        card = QWidget()
        card.setStyleSheet(f"""
            QWidget {{
                background-color: white; 
                border-radius: 12px;
                border-left: 6px solid {colors['success'] if active else colors['accent']};
            }}
        """)
        # Shadow effect (optional, might be heavy)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(15)
        
        # Header
        header_lbl = QLabel(title)
        header_lbl.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {colors['text_light']}; letter-spacing: 1px;")
        layout.addWidget(header_lbl)
        
        # Environment Name
        env_name = data.get('environment_name') or "Sin Nombre"
        env_lbl = QLabel(env_name)
        env_lbl.setStyleSheet(f"font-size: 32px; font-weight: 800; color: {colors['text_dark']};")
        layout.addWidget(env_lbl)
        
        # Time
        s = data['start_time_obj'].strftime("%I:%M %p")
        e = data['end_time_obj'].strftime("%I:%M %p")
        time_lbl = QLabel(f"⏰ {s} - {e}")
        time_lbl.setStyleSheet(f"font-size: 20px; font-weight: 600; color: {colors['primary']};")
        layout.addWidget(time_lbl)
        
        # Details Grid
        details_widget = QWidget()
        dl = QGridLayout(details_widget)
        dl.setContentsMargins(0, 10, 0, 0)
        dl.setVerticalSpacing(10)
        
        # Helper for details
        def add_detail(row, icon, label, value):
            i = QLabel(icon)
            i.setStyleSheet("font-size: 18px;")
            l = QLabel(label)
            l.setStyleSheet(f"font-size: 14px; color: {colors['text_light']};")
            v = QLabel(str(value))
            v.setStyleSheet(f"font-size: 14px; font-weight: 600; color: {colors['text_dark']};")
            dl.addWidget(i, row, 0)
            dl.addWidget(l, row, 1)
            dl.addWidget(v, row, 2)
            
        add_detail(0, "📚", "Programa:", data.get('program_name') or "Formación Titulada")
        add_detail(1, "👥", "Competencia:", data.get('competence_name') or "No registrada")
        
        layout.addWidget(details_widget)
        layout.addStretch()
        
        grid.addWidget(card, 0, 0)

    def _create_secondary_class_card(self, grid, data, title, colors, row, col):
        card = QWidget()
        card.setStyleSheet(f"""
            QWidget {{
                background-color: white; 
                border-radius: 12px;
                border: 1px solid #e5e7eb;
            }}
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        
        header_lbl = QLabel(title)
        header_lbl.setStyleSheet(f"font-size: 12px; font-weight: 700; color: {colors['text_light']}; uppercase;")
        layout.addWidget(header_lbl)
        
        env_lbl = QLabel(data.get('environment_name') or "Sin Nombre")
        env_lbl.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {colors['text_dark']}; margin-top: 5px;")
        layout.addWidget(env_lbl)
        
        s = data['start_time_obj'].strftime("%I:%M %p")
        time_lbl = QLabel(f"{s}")
        time_lbl.setStyleSheet(f"font-size: 16px; color: {colors['primary']}; font-weight: 600;")
        layout.addWidget(time_lbl)
        
        layout.addStretch()
        grid.addWidget(card, row, col)


    def _show_assigned_environment_stitch(self, parent, layout):
        """Muestra la sección AMBIENTE ASIGNADO con diseño Stitch AI"""
        PRIMARY_COLOR = "#136dec"
        BG_LIGHT_HTML = "#f6f7f8"
        TEXT_GRAY_DARK = "#111418"
        TEXT_GRAY_LIGHT = "#617289"
        BORDER_COLOR = "#f0f2f4"
        ICON_PINK = "#ec4899"  # pink-500
        ICON_PURPLE = "#a78bfa"  # purple-400
        ICON_DARK_PURPLE = "#8b5cf6"  # purple-500
        ICON_BLUE = "#60a5fa"  # blue-400
        ICON_GREEN = "#10b981"  # green-500
        
        # Título de la sección
        title_label = QLabel("AMBIENTE ASIGNADO", parent)
        title_label.setStyleSheet(
            f"color: {ICON_BLUE}; "
            f"font-size: 18px; "
            f"font-weight: 700; "
            f"font-family: 'Public Sans', 'Segoe UI', Arial, sans-serif;"
        )
        title_label.setWordWrap(False)
        layout.addWidget(title_label)
        
        # Detalles del ambiente con iconos de colores
        details = [
            ("📍", "AULA PRINCIPAL:", "Aula 101 - Laboratorio de Programación", ICON_PINK),
            ("🔧", "EQUIPOS:", "25 computadoras, Proyector 4K, Pizarra digital", ICON_PURPLE),
            ("👥", "CAPACIDAD:", "30 estudiantes", ICON_DARK_PURPLE),
            ("🌐", "CONECTIVIDAD:", "WiFi de alta velocidad, Red cableada", ICON_BLUE),
            ("📚", "RECURSOS:", "Software de desarrollo, Bibliotecas digitales", ICON_GREEN),
        ]
        
        for icon_emoji, label, value, icon_color in details:
            row = QWidget(parent)
            row_layout = QHBoxLayout(row)
            row_layout.setContentsMargins(0, 8, 0, 8)
            row_layout.setSpacing(12)
            
            # Icono con color
            icon_label = QLabel(icon_emoji, row)
            icon_label.setStyleSheet(
                f"color: {icon_color}; "
                f"font-size: 20px;"
            )
            row_layout.addWidget(icon_label)
            
            # Label en azul claro
            label_widget = QLabel(label, row)
            label_widget.setStyleSheet(
                f"color: {ICON_BLUE}; "
                f"font-size: 14px; "
                f"font-weight: 700;"
            )
            label_widget.setWordWrap(False)
            row_layout.addWidget(label_widget)
            
            # Valor en azul claro
            value_widget = QLabel(value, row)
            value_widget.setStyleSheet(
                f"color: {ICON_BLUE}; "
                f"font-size: 14px; "
                f"font-weight: 400;"
            )
            value_widget.setWordWrap(False)
            row_layout.addWidget(value_widget)
            row_layout.addStretch(1)
            
            layout.addWidget(row)

    def _show_instructor_calendar_stitch_new(self, parent, layout):
        """Muestra la sección HORARIO DE CLASES con diseño exacto del HTML de Stitch AI"""
        HEADER_DARK = "#2D3748"
        TEXT_WHITE = "#ffffff"
        TEXT_LIGHT_GRAY = "#d1d5db"
        BORDER_GRAY = "#4b5563"  # gray-600
        
        # Contenedor con fondo oscuro (exacto del HTML)
        schedule_container = QWidget(parent)
        schedule_container.setStyleSheet(
            f"background-color: {HEADER_DARK}; "
            f"border-radius: 12px; "
            f"padding: 32px;"  # Aumentado de 24px a 32px para más espacio
        )
        schedule_layout = QVBoxLayout(schedule_container)
        schedule_layout.setContentsMargins(0, 0, 0, 0)
        schedule_layout.setSpacing(24)
        
        # Header con título y borde inferior - SIN ENCAPSULACIÓN
        title_label = QLabel("HORARIO DE CLASES", schedule_container)
        title_label.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.Minimum)
        title_label.setWordWrap(False)
        title_label.setTextFormat(Qt.PlainText)
        title_label.setOpenExternalLinks(False)
        title_label.setMinimumWidth(0)
        title_label.setMaximumWidth(16777215)
        title_label.setMinimumHeight(0)
        title_font = title_label.font()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_fm = QFontMetrics(title_font)
        title_text_width = title_fm.horizontalAdvance("HORARIO DE CLASES")
        title_label.setMinimumWidth(title_text_width)
        title_label.setStyleSheet(
            f"color: {TEXT_WHITE}; "
            f"font-size: 20px; "
            f"font-weight: 700; "
            f"font-family: 'Public Sans', 'Segoe UI', Arial, sans-serif; "
            f"border-bottom: 1px solid {BORDER_GRAY}; "
            f"padding-bottom: 16px; "
            f"margin-bottom: 24px; "
            f"background-color: transparent; "
            f"border-left: none; "
            f"border-right: none; "
            f"border-top: none; "
            f"padding-left: 0px; "
            f"padding-right: 0px; "
            f"padding-top: 0px; "
            f"margin-left: 0px; "
            f"margin-right: 0px; "
            f"margin-top: 0px;"
        )
        schedule_layout.addWidget(title_label)
        
        # Cargar programación real por instructor
        personal_id = None
        try:
            if self._km.current_user:
                personal_id = self._km.current_user.get('id')
        except Exception:
            pass
        
        schedule = []
        day_order = ["LUNES","MARTES","MIERCOLES","JUEVES","VIERNES","SABADO","DOMINGO"]
        if personal_id:
            week = get_instructor_week_schedule(personal_id)
            for d in day_order:
                items = week.get(d, [])
                if items:
                    pretty = d.capitalize() if d != "MIERCOLES" else "Miércoles"
                    mapped = []
                    for it in items:
                        t = f"{it['inicio']} - {it['fin']}" if it.get('inicio') and it.get('fin') else (it.get('inicio') or '')
                        mapped.append((t, it.get('tipo') or 'Clase', it.get('ambiente') or '', it.get('ambiente_id')))
                    schedule.append((pretty, mapped))
        
        # Si no hay datos, mostrar mensaje informativo (exacto del HTML)
        if not schedule:
            no_data_container = QWidget(schedule_container)
            no_data_layout = QVBoxLayout(no_data_container)
            no_data_layout.setContentsMargins(40, 32, 40, 32)  # Más espacio horizontal (40px) y vertical (32px)
            no_data_layout.setSpacing(16)
            no_data_layout.setAlignment(Qt.AlignCenter)
            
            # Icono de imagen (sin círculo de fondo)
            icon_label = QLabel(no_data_container)
            icon_label.setAlignment(Qt.AlignCenter)
            
            # Cargar imagen de horario
            image_path = "images/horario.jpg"
            if not os.path.isabs(image_path):
                script_dir = os.path.dirname(os.path.abspath(__file__))
                full_image_path = os.path.join(script_dir, image_path)
            else:
                full_image_path = image_path
            
            if os.path.exists(full_image_path):
                pixmap = QPixmap(full_image_path)
                # Escalar la imagen a un tamaño adecuado (64x64 para que se vea bien)
                scaled_pixmap = pixmap.scaled(
                    64, 64,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
                icon_label.setPixmap(scaled_pixmap)
                icon_label.setStyleSheet(
                    "background-color: transparent; "
                    "border: none; "
                    "padding: 0px; "
                    "margin: 0px;"
                )
                icon_label.setFixedSize(scaled_pixmap.width(), scaled_pixmap.height())
            else:
                # Fallback si la imagen no existe
                icon_label.setText("📅")
                icon_label.setStyleSheet(
                    f"color: {TEXT_LIGHT_GRAY}; "
                    f"font-size: 36px; "
                    f"background-color: transparent; "
                    f"border: none; "
                    f"padding: 0px; "
                    f"margin: 0px;"
                )
            
            no_data_layout.addWidget(icon_label, 0, Qt.AlignCenter)
            
            # Mensaje principal - SIN ENCAPSULACIÓN
            no_data_msg = QLabel("No hay programación disponible", no_data_container)
            no_data_msg.setAlignment(Qt.AlignCenter)
            no_data_msg.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.Minimum)
            no_data_msg.setWordWrap(False)
            no_data_msg.setTextFormat(Qt.PlainText)
            no_data_msg.setOpenExternalLinks(False)
            no_data_msg.setMinimumWidth(0)
            no_data_msg.setMaximumWidth(16777215)
            no_data_msg.setMinimumHeight(0)
            no_data_font = no_data_msg.font()
            no_data_font.setPointSize(18)
            no_data_font.setWeight(QFont.Weight.Medium)  # Medium weight (500)
            no_data_msg.setFont(no_data_font)
            no_data_fm = QFontMetrics(no_data_font)
            no_data_text_width = no_data_fm.horizontalAdvance("No hay programación disponible")
            no_data_msg.setMinimumWidth(no_data_text_width)
            no_data_msg.setStyleSheet(
                f"color: {TEXT_LIGHT_GRAY}; "
                f"font-size: 18px; "
                f"font-weight: 500; "
                f"background-color: transparent; "
                f"border: none; "
                f"padding: 0px; "
                f"margin: 0px;"
            )
            no_data_layout.addWidget(no_data_msg)
            
            schedule_layout.addWidget(no_data_container)
            layout.addWidget(schedule_container)
            return
        
        # Si hay programación, guardar datos
        self._schedule_data = schedule
        
        # Aquí puedes agregar lógica para mostrar las clases programadas
        layout.addWidget(schedule_container)

    def _show_instructor_calendar_stitch(self, parent, layout):
        """Muestra la sección HORARIO DE CLASES con diseño Stitch AI"""
        SCHEDULE_DARK = "#1f2937"  # dark-800 similar al header
        TEXT_WHITE = "#ffffff"
        TEXT_LIGHT_GRAY = "#d1d5db"  # gray-300
        
        # Contenedor con fondo oscuro
        schedule_container = QWidget(parent)
        schedule_container.setStyleSheet(
            f"background-color: {SCHEDULE_DARK}; "
            f"border-radius: 12px; "
            f"padding: 24px;"
        )
        schedule_layout = QVBoxLayout(schedule_container)
        schedule_layout.setContentsMargins(0, 0, 0, 0)
        schedule_layout.setSpacing(16)
        
        # Header con icono y título
        header_row = QWidget(schedule_container)
        header_layout = QHBoxLayout(header_row)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(12)
        
        # Icono de calendario
        calendar_icon = QLabel("📅", header_row)
        calendar_icon.setStyleSheet(
            f"color: {TEXT_WHITE}; "
            f"font-size: 20px;"
        )
        header_layout.addWidget(calendar_icon)
        
        # Título en blanco
        title_label = QLabel("HORARIO DE CLASES", header_row)
        title_label.setStyleSheet(
            f"color: {TEXT_WHITE}; "
            f"font-size: 18px; "
            f"font-weight: 700; "
            f"font-family: 'Public Sans', 'Segoe UI', Arial, sans-serif;"
        )
        title_label.setWordWrap(False)
        header_layout.addWidget(title_label)
        header_layout.addStretch(1)
        
        schedule_layout.addWidget(header_row)
        
        # Cargar programación real por instructor
        personal_id = None
        try:
            if self._km.current_user:
                personal_id = self._km.current_user.get('id')
        except Exception:
            pass
        
        schedule = []
        day_order = ["LUNES","MARTES","MIERCOLES","JUEVES","VIERNES","SABADO","DOMINGO"]
        if personal_id:
            week = get_instructor_week_schedule(personal_id)
            for d in day_order:
                items = week.get(d, [])
                if items:
                    pretty = d.capitalize() if d != "MIERCOLES" else "Miércoles"
                    mapped = []
                    for it in items:
                        t = f"{it['inicio']} - {it['fin']}" if it.get('inicio') and it.get('fin') else (it.get('inicio') or '')
                        mapped.append((t, it.get('tipo') or 'Clase', it.get('ambiente') or '', it.get('ambiente_id')))
                    schedule.append((pretty, mapped))
        
        # Si no hay datos, mostrar mensaje informativo
        if not schedule:
            no_data_container = QWidget(schedule_container)
            no_data_layout = QVBoxLayout(no_data_container)
            no_data_layout.setContentsMargins(0, 0, 0, 0)
            no_data_layout.setSpacing(8)
            
            # Icono de usuario
            user_icon = QLabel("👤", no_data_container)
            user_icon.setStyleSheet(
                f"color: {TEXT_LIGHT_GRAY}; "
                f"font-size: 24px;"
            )
            no_data_layout.addWidget(user_icon)
            
            # Mensaje principal
            no_data_msg = QLabel("No hay programación disponible", no_data_container)
            no_data_msg.setStyleSheet(
                f"color: {TEXT_LIGHT_GRAY}; "
                f"font-size: 14px; "
                f"font-weight: 400;"
            )
            no_data_msg.setWordWrap(False)
            no_data_layout.addWidget(no_data_msg)
            
            # Mensaje secundario
            contact_msg = QLabel("Contacte al administrador para configurar su horario", no_data_container)
            contact_msg.setStyleSheet(
                f"color: {TEXT_LIGHT_GRAY}; "
                f"font-size: 14px; "
                f"font-weight: 400;"
            )
            contact_msg.setWordWrap(False)
            no_data_layout.addWidget(contact_msg)
            
            schedule_layout.addWidget(no_data_container)
            layout.addWidget(schedule_container)
            return
        
        # Si hay programación, mostrar los días con clases
        self._schedule_data = schedule
        
        # Aquí puedes agregar lógica para mostrar las clases programadas
        # Por ahora, simplemente agregamos el contenedor
        layout.addWidget(schedule_container)

    def _show_instructor_calendar(self, parent, layout):
        # Encabezado mejorado
        card = styles.create_card(parent)
        card_l = QVBoxLayout(card)
        card_l.setContentsMargins(20, 16, 20, 16)
        card_l.setSpacing(12)
        
        # Título con icono
        title_frame = QHBoxLayout()
        title_frame.addWidget(QLabel("📅"))
        title_frame.addWidget(styles.create_subtitle_label(card, "HORARIO DE CLASES"))
        title_frame.addStretch(1)
        card_l.addLayout(title_frame)

        # Cargar programación real por instructor
        personal_id = None
        try:
            if self._km.current_user:
                personal_id = self._km.current_user.get('id')
        except Exception:
            pass
        
        schedule = []
        day_order = ["LUNES","MARTES","MIERCOLES","JUEVES","VIERNES","SABADO","DOMINGO"]
        if personal_id:
            week = get_instructor_week_schedule(personal_id)
            for d in day_order:
                items = week.get(d, [])
                if items:
                    pretty = d.capitalize() if d != "MIERCOLES" else "Miércoles"
                    mapped = []
                    for it in items:
                        t = f"{it['inicio']} - {it['fin']}" if it.get('inicio') and it.get('fin') else (it.get('inicio') or '')
                        mapped.append((t, it.get('tipo') or 'Clase', it.get('ambiente') or '', it.get('ambiente_id')))
                    schedule.append((pretty, mapped))
        
        # Si no hay datos reales, mostrar mensaje informativo
        if not schedule:
            no_data_frame = styles.create_main_frame(card)
            no_data_l = QVBoxLayout(no_data_frame)
            no_data_l.setContentsMargins(20, 20, 20, 20)
            no_data_l.addWidget(QLabel("📭"))
            no_data_l.addWidget(styles.create_info_label(no_data_frame, "No hay programación disponible"))
            no_data_l.addWidget(styles.create_info_label(no_data_frame, "Contacte al administrador para configurar su horario"))
            card_l.addWidget(no_data_frame)
            layout.addWidget(card)
            return
            
        self._schedule_data = schedule

        # Selector de días mejorado - solo mostrar días con programación
        days_bar = QWidget(card)
        hb = QHBoxLayout(days_bar)
        hb.setContentsMargins(0, 0, 0, 0)
        hb.setSpacing(12)
        card_l.addWidget(days_bar)

        # Crear botones de días solo para días con programación
        self._day_buttons = {}
        for i, (day, _) in enumerate(schedule):
            btn = QPushButton(f"📅 {day}", days_bar)
            btn.setProperty("class", "warning")
            btn.setObjectName("warning")
            btn.setCursor(Qt.PointingHandCursor)
            # Usar una función auxiliar para evitar problemas con lambda
            def make_click_handler(day_name):
                def handler():
                    self._populate_day(day_name)
                return handler
            btn.clicked.connect(make_click_handler(day))
            hb.addWidget(btn)
            self._day_buttons[day] = btn
        hb.addStretch(1)

        # Contenedor principal para las clases
        self._day_container = QWidget(card)
        self._day_layout = QVBoxLayout(self._day_container)
        self._day_layout.setContentsMargins(0, 8, 0, 0)
        self._day_layout.setSpacing(8)
        card_l.addWidget(self._day_container)

        # Mostrar el primer día por defecto
        if schedule:
            self._populate_day(schedule[0][0])
        layout.addWidget(card)

    def _populate_day(self, day: str):
        # Limpiar contenido anterior
        while self._day_layout.count():
            item = self._day_layout.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)
        
        # Marcar botón activo visualmente
        for name, btn in self._day_buttons.items():
            try:
                if name == day:
                    btn.setStyleSheet(btn.styleSheet() + "font-weight: 800; background-color: #00d4ff; color: #0a0e1a;")
                else:
                    btn.setStyleSheet(btn.styleSheet().replace("font-weight: 800; background-color: #00d4ff; color: #0a0e1a;", ""))
            except Exception:
                pass
        
        # Cargar items del día
        items = []
        found = False
        
        for d, lst in (self._schedule_data or []):
            if d == day:
                items = lst
                found = True
                break
                
        if not found:
            # Si no hay registros para ese día, mostrar un mensaje elegante
            empty = styles.create_card(self._day_container)
            e_l = QVBoxLayout(empty)
            e_l.setContentsMargins(20, 20, 20, 20)
            e_l.addWidget(QLabel("📭"))
            e_l.addWidget(styles.create_info_label(empty, f"No hay clases programadas para {day}"))
            self._day_layout.addWidget(empty)
            return
            
        # Verificar estado actual de llaves
        current_taken = False
        try:
            if self._km and self._km.current_user:
                assignments = self._km.show_user_keys(self._km.current_user['id'])
                current_taken = len(assignments) > 0
        except Exception:
            pass
        self._status_by_day[day] = current_taken

        # Verificar si es el día actual
        import datetime
        now = datetime.datetime.now()
        weekday_map = {0: "Lunes", 1: "Martes", 2: "Miércoles", 3: "Jueves", 4: "Viernes", 5: "Sábado", 6: "Domingo"}
        today_name = weekday_map.get(now.weekday())
        today_is_selected = (day == today_name)

        # Mostrar información del día actual
        if today_is_selected:
            info_frame = styles.create_main_frame(self._day_container)
            info_l = QHBoxLayout(info_frame)
            info_l.setContentsMargins(12, 8, 12, 8)
            info_l.addWidget(QLabel("📅"))
            info_l.addWidget(styles.create_info_label(info_frame, f"Hoy es {day} - Puede gestionar llaves"))
            info_l.addStretch(1)
            self._day_layout.addWidget(info_frame)

        # Mostrar cada clase del día
        for t, title, room, ambiente_id in items:
            # Crear tarjeta para cada clase
            class_card = styles.create_card(self._day_container)
            class_l = QVBoxLayout(class_card)
            class_l.setContentsMargins(16, 12, 16, 12)
            class_l.setSpacing(8)
            
            # Información de la clase
            time_label = styles.create_subtitle_label(class_card, f"🕐 {t}")
            class_l.addWidget(time_label)
            
            class_info = QHBoxLayout()
            class_info.addWidget(QLabel("📚"))
            class_info.addWidget(styles.create_info_label(class_card, f"{title}"))
            class_info.addStretch(1)
            class_l.addLayout(class_info)
            
            room_info = QHBoxLayout()
            room_info.addWidget(QLabel("🏫"))
            room_info.addWidget(styles.create_info_label(class_card, f"{room}"))
            room_info.addStretch(1)
            class_l.addLayout(room_info)
            
            # Acciones de llave
            actions = QHBoxLayout()
            actions.setContentsMargins(0, 8, 0, 0)
            actions.setSpacing(12)
            
            # Estado actual
            if current_taken:
                status_chip = styles.create_status_chip(class_card, "🔑 Llave Tomada", "success")
            else:
                status_chip = styles.create_status_chip(class_card, "⏳ Pendiente", "warning")
            actions.addWidget(status_chip)
            
            # Botones de acción - usar funciones auxiliares para evitar problemas con lambda
            def make_take_handler(day_name, time_range, class_title, room_name, env_id):
                def handler():
                    self._take_key_flow(day_name, time_range, class_title, room_name, env_id)
                return handler
            
            def make_return_handler(day_name, time_range, class_title, room_name, env_id):
                def handler():
                    self._return_key_flow(day_name, time_range, class_title, room_name, env_id)
                return handler
            
            take_btn = QPushButton("🔑 Tomar Llave", class_card)
            take_btn.setProperty("class", "accent")
            take_btn.setObjectName("accent")
            take_btn.setCursor(Qt.PointingHandCursor)
            take_btn.clicked.connect(make_take_handler(day, t, title, room, ambiente_id))
            
            return_btn = QPushButton("↩️ Devolver", class_card)
            return_btn.setProperty("class", "danger")
            return_btn.setObjectName("danger")
            return_btn.setCursor(Qt.PointingHandCursor)
            return_btn.clicked.connect(make_return_handler(day, t, title, room, ambiente_id))
            
            # Validar si puede operar (solo en el día actual)
            can_operate = today_is_selected
            # Por ahora, permitir operar en el día actual sin validación estricta de horario
            # Esto permite mayor flexibilidad al instructor

            # Configurar botones según el estado
            take_btn.setEnabled(not current_taken and can_operate)
            return_btn.setEnabled(current_taken and can_operate)
            
            # Agregar tooltips informativos
            if not today_is_selected:
                take_btn.setToolTip("Solo puede gestionar llaves en el día actual")
                return_btn.setToolTip("Solo puede gestionar llaves en el día actual")
            else:
                take_btn.setToolTip("Hacer clic para tomar la llave del ambiente")
                return_btn.setToolTip("Hacer clic para devolver la llave del ambiente")
            
            actions.addWidget(take_btn)
            actions.addWidget(return_btn)
            actions.addStretch(1)
            
            class_l.addLayout(actions)
            self._day_layout.addWidget(class_card)

    def _create_futuristic_footer(self, parent, window, layout):
        # Footer con botón de cerrar sesión eliminado por solicitud; se usa la X de la ventana
        return

    def _get_keys_for_environment(self, environment_id: int, room_name: str) -> List[Dict[str, Any]]:
        """Busca llaves para un ambiente de manera más flexible"""
        try:
            with db_connect() as cnx:
                cur = cnx.cursor(dictionary=True)
                
                # Primero buscar llaves disponibles
                query_available = """
                    SELECT id, codigo_llave, descripcion, ambiente_id, estado, activo, 
                           angulo_grados, modulo, posicion_circular, tipo_llave
                    FROM llaves 
                    WHERE activo = 1 AND estado = 'DISPONIBLE' AND ambiente_id = %s
                    ORDER BY codigo_llave
                """
                cur.execute(query_available, (environment_id,))
                available_keys = cur.fetchall()
                
                if available_keys:
                    cur.close()
                    return available_keys
                
                # Si no hay disponibles, buscar cualquier llave del ambiente que no esté perdida
                query_any = """
                    SELECT id, codigo_llave, descripcion, ambiente_id, estado, activo, 
                           angulo_grados, modulo, posicion_circular, tipo_llave
                    FROM llaves 
                    WHERE activo = 1 AND ambiente_id = %s AND estado != 'PERDIDA'
                    ORDER BY codigo_llave
                """
                cur.execute(query_any, (environment_id,))
                any_keys = cur.fetchall()
                
                cur.close()
                return any_keys
                
        except Exception as e:
            print(f"❌ Error buscando llaves para ambiente {environment_id}: {e}")
            return []

    def _assign_key_directly(self, user_id: int, key_id: int, observations: str = "") -> bool:
        """Asigna una llave directamente sin validaciones estrictas de estado"""
        try:
            with db_connect() as cnx:
                cur = cnx.cursor()
                
                # Verificar que la llave existe y está activa
                cur.execute("SELECT id, estado FROM llaves WHERE id = %s AND activo = 1", (key_id,))
                key_info = cur.fetchone()
                if not key_info:
                    print(f"❌ La llave {key_id} no existe o no está activa")
                    return False
                
                # Crear la asignación sin verificar el estado de la llave
                insert_query = """
                    INSERT INTO asignaciones_llaves 
                    (personal_id, llave_id, fecha_asignacion, estado, motivo, created_at)
                    VALUES (%s, %s, NOW(), 'ACTIVA', %s, NOW())
                """
                cur.execute(insert_query, (user_id, key_id, observations))
                
                # Actualizar estado de la llave a ASIGNADA
                cur.execute("UPDATE llaves SET estado = 'ASIGNADA' WHERE id = %s", (key_id,))
                
                cnx.commit()
                cur.close()
                
                print(f"✅ Llave {key_id} asignada exitosamente a usuario {user_id}")
                
                # Registrar en logs
                from src.utils.db_utils import log_access
                log_access(user_id, 'ENTREGA_LLAVE', f"Llave {key_id} asignada - {observations}")
                
                return True
                
        except Exception as e:
            print(f"❌ Error en asignación directa: {e}")
            return False

    def _show_progress(self, text: str) -> QDialog:
        dlg = styles.create_modal_window(self.parent, "Procesando...", "420x160")
        try:
            dlg.setObjectName("progressDialog")
        except Exception:
            pass
        lay = QVBoxLayout(dlg)
        lay.addWidget(styles.create_subtitle_label(dlg, text))
        dlg.show()
        QApplication.processEvents()
        return dlg

    def _take_key_flow(self, day: str, time_range: str, title: str, room: str, ambiente_id: int = None):
        # Si ya hay usuario autenticado, no pedir huella
        if self._km and self._km.current_user:
            try:
                # Usar el ambiente_id de la programación si está disponible
                env_id = ambiente_id
                if not env_id:
                    from src.utils.utils import query_latest_environment
                    env_info = query_latest_environment(self._km.current_user['id'])
                    env_id = env_info[0] if env_info else None
                
                # Buscar llaves de manera más flexible
                keys = self._get_keys_for_environment(env_id, room)
                if not keys:
                    QMessageBox.information(self.parent, "Sin llaves", f"No hay llaves disponibles para el ambiente {room}")
                    return
                
                key_id = keys[0]['id']
                # Usar la función directa de db_utils en lugar de KeyManager para evitar validaciones estrictas
                ok = self._assign_key_directly(self._km.current_user['id'], key_id, f"{day} {time_range} - {title} ({room})")
                if ok:
                    # 🤖 ENVIAR COMANDO AL ARDUINO PARA MOVER MOTOR
                    self._send_arduino_command(key_id, "TOMAR")
                    
                    try:
                        from src.core.desktop_alerts import desktop_alert_system
                        desktop_alert_system.show_key_assigned_alert(keys[0]['codigo_llave'], f"{self._km.current_user['nombres']} {self._km.current_user['apellidos']}")
                    except Exception:
                        QMessageBox.information(self.parent, "✅ Llave entregada", f"Se asignó la llave {keys[0]['codigo_llave']} a {self._km.current_user['nombres']} {self._km.current_user['apellidos']}")
                    # Actualizar estado visual: tomada
                    self._status_by_day[day] = True
                    self._populate_day(day)
                else:
                    QMessageBox.critical(self.parent, "❌ Error", "No se pudo asignar la llave")
                return
            except Exception as e:
                QMessageBox.warning(self.parent, "⚠️", f"No fue posible completar la operación: {e}")
                return

        progress = self._show_progress("👆 Iniciando escaneo para tomar llave...")
        try:
            validator = FingerprintValidator()
            if not validator.connect():
                QMessageBox.critical(self.parent, "❌ Error", "No se pudo conectar al lector biométrico")
                return
            scanned = validator.scan_fingerprint()
            if not scanned:
                QMessageBox.warning(self.parent, "⚠️ Escaneo", "No se obtuvo huella válida")
                return
            user = validator.validate_fingerprint_against_database(scanned)
            validator.disconnect()
            if not user:
                QMessageBox.critical(self.parent, "Acceso denegado", "Huella no coincide con ningún usuario")
                return
            # Autenticar en KeyManager y obtener ambiente
            self._km.authenticate_user(user['id'])
            env_id = ambiente_id
            if not env_id:
                from src.utils.utils import query_latest_environment
                env_info = query_latest_environment(user['id'])
                env_id = env_info[0] if env_info else None
            
            # Buscar llaves de manera más flexible
            keys = self._get_keys_for_environment(env_id, room)
            if not keys:
                QMessageBox.information(self.parent, "Sin llaves", f"No hay llaves disponibles para el ambiente {room}")
                return
            key_id = keys[0]['id']
            # Usar la función directa de db_utils en lugar de KeyManager para evitar validaciones estrictas
            ok = self._assign_key_directly(user['id'], key_id, f"{day} {time_range} - {title} ({room})")
            if ok:
                # 🤖 ENVIAR COMANDO AL ARDUINO PARA MOVER MOTOR
                self._send_arduino_command(key_id, "TOMAR")
                
                QMessageBox.information(self.parent, "✅ Llave entregada", f"Se asignó la llave {keys[0]['codigo_llave']} a {user['nombres']} {user['apellidos']}")
            else:
                QMessageBox.critical(self.parent, "❌ Error", "No se pudo asignar la llave")
        finally:
            progress.close()

    def _return_key_directly(self, assignment_id: int, observations: str = "") -> bool:
        """Marca una asignación como devuelta y libera la llave directamente."""
        try:
            with db_connect() as cnx:
                cur = cnx.cursor()
                cur.execute("SELECT llave_id, personal_id FROM asignaciones_llaves WHERE id = %s AND estado = 'ACTIVA'", (assignment_id,))
                row = cur.fetchone()
                if not row:
                    print(f"❌ Asignación {assignment_id} no encontrada o no activa")
                    return False
                key_id = row[0]
                personal_id = row[1] if len(row) > 1 else None
                cur.execute("""
                    UPDATE asignaciones_llaves 
                    SET estado = 'DEVUELTA', fecha_devolucion = NOW(), 
                        notas = CONCAT(IFNULL(notas, ''), ' | Devolución: ', %s),
                        updated_at = NOW()
                    WHERE id = %s
                """, (observations, assignment_id))
                cur.execute("UPDATE llaves SET estado = 'DISPONIBLE' WHERE id = %s", (key_id,))
                cnx.commit()
                cur.close()
                try:
                    from src.utils.db_utils import log_access
                    if personal_id:
                        log_access(personal_id, 'DEVOLUCION_LLAVE', f"Llave {key_id} devuelta - {observations}")
                except Exception:
                    pass
                print(f"✅ Llave {key_id} devuelta (asignación {assignment_id})")
                return True
        except Exception as e:
            print(f"❌ Error en devolución directa: {e}")
            return False
    def _return_key_flow(self, day: str, time_range: str, title: str, room: str, ambiente_id: int = None):
        # Si ya hay usuario autenticado, no pedir huella
        if self._km and self._km.current_user:
            try:
                assignments = self._km.show_user_keys(self._km.current_user['id'])
                if not assignments:
                    QMessageBox.information(self.parent, "Sin asignaciones", "No hay llaves activas para devolver")
                    return
                
                # Buscar la asignación correcta por ambiente si está disponible
                assignment_id = assignments[-1]['id']  # Por defecto la última
                if ambiente_id:
                    for assignment in assignments:
                        # Verificar si la llave pertenece al ambiente correcto
                        try:
                            from src.utils.utils import get_key_environment
                            key_env = get_key_environment(assignment.get('llave_id'))
                            if key_env and key_env.get('id') == ambiente_id:
                                assignment_id = assignment['id']
                                break
                        except Exception:
                            pass
                
                # obtener código de llave y key_id para mostrar en alertas
                key_code = None
                key_id_val = None
                try:
                    assignment_obj = next(a for a in assignments if a['id'] == assignment_id)
                    key_code = assignment_obj.get('llave_codigo')
                    key_id_val = assignment_obj.get('llave_id')
                except Exception:
                    pass

                # Mover Arduino
                if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller and key_id_val is not None:
                    # Obtener ángulo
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
                        print(f"⚠️ Error obteniendo ángulo para llave {key_id_val}: {e_angle}")

                    print(f"🔄 Moviendo motor a {angle}° para devolución mediante botón UI...")
                    self.parent.arduino_controller.move_to_angle(angle)

                def proceed_after_ui_return():
                    print("✅ Confirmación aceptada. Cerrando puerta y enviando a origen...")
                    if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                        self.parent.arduino_controller.close_and_home()
                    
                    ok = self._return_key_directly(assignment_id, f"Devolución: {day} {time_range} - {title} ({room})")
                    if ok:
                        try:
                            from src.core.desktop_alerts import desktop_alert_system
                            desktop_alert_system.show_key_returned_alert(key_code, f"{self._km.current_user['nombres']} {self._km.current_user['apellidos']}")
                        except Exception:
                            if key_code:
                                QMessageBox.information(self.parent, "✅ Llave devuelta", f"Se devolvió la llave {key_code} correctamente")
                            else:
                                QMessageBox.information(self.parent, "✅ Llave devuelta", "Devolución registrada correctamente")
                        
                        # Actualizar estado visual: pendiente
                        self._status_by_day[day] = False
                        self._populate_day(day)
                    else:
                        QMessageBox.critical(self.parent, "❌ Error", "No se pudo registrar la devolución")

                from src.interfaces.dialog_utils import show_confirm
                show_confirm(
                    parent=self.parent,
                    title="Devolución de Llave",
                    message=f"La compuerta está abierta.\n¿Confirma que ya ingresó la llave asignada?",
                    on_confirm_callback=proceed_after_ui_return,
                    confirm_text="Sí, ya la devolví"
                )
                return
            except Exception as e:
                QMessageBox.warning(self.parent, "⚠️", f"No fue posible completar la operación: {e}")
                return

        progress = self._show_progress("👆 Escanee su huella para devolver la llave...")
        try:
            validator = FingerprintValidator()
            if not validator.connect():
                QMessageBox.critical(self.parent, "❌ Error", "No se pudo conectar al lector biométrico")
                return
            scanned = validator.scan_fingerprint()
            if not scanned:
                QMessageBox.warning(self.parent, "⚠️ Escaneo", "No se obtuvo huella válida")
                return
            user = validator.validate_fingerprint_against_database(scanned)
            validator.disconnect()
            if not user:
                QMessageBox.critical(self.parent, "Acceso denegado", "Huella no coincide con ningún usuario")
                return
            self._km.authenticate_user(user['id'])
            # Buscar la asignación correcta del usuario
            assignments = self._km.show_user_keys(user['id'])
            if not assignments:
                QMessageBox.information(self.parent, "Sin asignaciones", "No hay llaves activas para devolver")
                return
            
            # Buscar la asignación correcta por ambiente si está disponible
            assignment_id = assignments[-1]['id']  # Por defecto la última
            if ambiente_id:
                for assignment in assignments:
                    # Verificar si la llave pertenece al ambiente correcto
                    try:
                        from src.utils.utils import get_key_environment
                        key_env = get_key_environment(assignment.get('llave_id'))
                        if key_env and key_env.get('id') == ambiente_id:
                            assignment_id = assignment['id']
                            break
                    except Exception:
                        pass
            
            # obtener código de llave y key_id para mostrar en alertas
            key_code = None
            key_id_val = None
            try:
                assignment_obj = next(a for a in assignments if a['id'] == assignment_id)
                key_code = assignment_obj.get('llave_codigo')
                key_id_val = assignment_obj.get('llave_id')
            except Exception:
                pass
            
            # Mover Arduino
            if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller and key_id_val is not None:
                # Obtener ángulo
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
                    print(f"⚠️ Error obteniendo ángulo para llave {key_id_val}: {e_angle}")

                print(f"🔄 Moviendo motor a {angle}° para devolución mediante huella UI...")
                self.parent.arduino_controller.move_to_angle(angle)

            def proceed_after_fp_return():
                print("✅ Confirmación aceptada. Cerrando puerta y enviando a origen...")
                if hasattr(self.parent, 'arduino_controller') and self.parent.arduino_controller:
                    self.parent.arduino_controller.close_and_home()
                
                ok = self._return_key_directly(assignment_id, f"Devolución: {day} {time_range} - {title} ({room})")
                if ok:
                    try:
                        from src.core.desktop_alerts import desktop_alert_system
                        desktop_alert_system.show_key_returned_alert(key_code, f"{user['nombres']} {user['apellidos']}")
                    except Exception:
                        if key_code:
                            QMessageBox.information(self.parent, "✅ Llave devuelta", f"Se devolvió la llave {key_code} correctamente")
                        else:
                            QMessageBox.information(self.parent, "✅ Llave devuelta", "Devolución registrada correctamente")
                    
                    # Actualizar estado visual: pendiente
                    self._status_by_day[day] = False
                    self._populate_day(day)
                else:
                    QMessageBox.critical(self.parent, "❌ Error", "No se pudo registrar la devolución")

            from src.interfaces.dialog_utils import show_confirm
            show_confirm(
                parent=self.parent,
                title="Devolución de Llave",
                message=f"La compuerta está abierta.\n¿Confirma que ya ingresó la llave asignada?",
                on_confirm_callback=proceed_after_fp_return,
                confirm_text="Sí, ya la devolví"
            )
        finally:
            progress.close()

    def _send_arduino_command(self, key_id_or_assignment_id: int, action: str):
        """
        Envía comando al Arduino para mover el motor NEMA17 a la posición de la llave
        
        Args:
            key_id_or_assignment_id: ID de la llave o asignación
            action: "TOMAR" o "DEVOLVER"
        """
        try:
            from src.utils.utils import open_key_by_id_steps as open_key_by_id, open_environment_key, log_file
            from src.config.config import ARDUINO_PORT_DEFAULT, ARDUINO_BAUD_DEFAULT
            
            print(f"🤖 Enviando comando Arduino: {action} - ID: {key_id_or_assignment_id}")
            log_file(f"🤖 Comando Arduino: {action} - ID: {key_id_or_assignment_id}")
            
            if action == "TOMAR":
                # Para tomar llave, mover a la posición de la llave
                success = open_key_by_id(key_id_or_assignment_id, dwell_seconds=5)
                if success:
                    print(f"✅ Motor movido a posición de llave {key_id_or_assignment_id}")
                    log_file(f"✅ Motor movido a posición de llave {key_id_or_assignment_id}")
                else:
                    print(f"❌ Error moviendo motor a llave {key_id_or_assignment_id}")
                    log_file(f"❌ Error moviendo motor a llave {key_id_or_assignment_id}")
                    
            elif action == "DEVOLVER":
                # Para devolver llave, mover a posición HOME (0 grados)
                from src.utils.utils import send_home
                try:
                    response = send_home(ARDUINO_PORT_DEFAULT, ARDUINO_BAUD_DEFAULT)
                    if "HOME completado" in response or "Posición" in response:
                        print("✅ Motor movido a posición HOME")
                        log_file("✅ Motor movido a posición HOME")
                    else:
                        print(f"⚠️ Respuesta inesperada del Arduino: {response}")
                        log_file(f"⚠️ Respuesta Arduino: {response}")
                except Exception as e:
                    print(f"❌ Error enviando HOME al Arduino: {e}")
                    log_file(f"❌ Error enviando HOME al Arduino: {e}")
            
        except Exception as e:
            print(f"❌ Error en comando Arduino {action}: {e}")
            log_file(f"❌ Error en comando Arduino {action}: {e}")
            # No mostrar error al usuario para no interrumpir el flujo principal
            # El sistema seguirá funcionando sin el Arduino

