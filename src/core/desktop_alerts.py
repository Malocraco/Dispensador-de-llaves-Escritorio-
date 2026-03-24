#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
desktop_alerts.py
- Sistema de alertas nativas de escritorio (PySide6)
- Refactorizado para usar CustomAlert (Diseño Monocromático)
"""

from typing import Optional
from src.app.gui.custom_alerts import CustomAlert

class DesktopAlertSystem:
    """Sistema de alertas nativas de escritorio unificado."""

    def __init__(self):
        pass

    def show_access_denied_alert(self, role: str, user_name: Optional[str] = None):
        # Usar la nueva alerta profesional de "Rol No Reconocido"
        CustomAlert.show_role_not_recognized(role_name=role.upper())

    def show_fingerprint_not_found_alert(self):
        CustomAlert.show_fingerprint_not_found()

    def show_fingerprint_success_alert(self, message: str):
        """Muestra alerta de éxito para registro/actualización de huella"""
        CustomAlert.show_success(message=message)

    def show_access_granted_alert(self, role: str, user_name: str):
        CustomAlert.show_access_granted(user_name, role)

    def show_key_assigned_alert(self, key_code: str, user_name: str):
        # Prompt: "Se asignó la llave [CODIGO]"
        CustomAlert.show_key_assigned(key_code)

    def show_key_returned_alert(self, key_code: str | None, user_name: str):
        CustomAlert.show_key_returned(key_code)

    def show_generic_error(self, title: str, message: str):
        """
        Muestra un error genérico con el diseño de CustomAlert.
        """
        CustomAlert.show_role_not_recognized(role_name=f"{title}\n{message}") # Usamos este layout por ahora o creamos uno nuevo
        # O mejor, usamos una alerta warning genérica si CustomAlert lo soporta.
        # CustomAlert.show_role_not_recognized es visualmente una alerta de warning/error.
    
    def close_all_alerts(self):
        # CustomAlerts son modales (evaluados con .exec()), 
        # así que el flujo de código se detiene hasta que se cierran.
        # No hay lista activa para cerrar externamente en este diseño simple.
        pass

    def cleanup(self):
        pass

# Instancia global del sistema de alertas de escritorio
desktop_alert_system = DesktopAlertSystem()
