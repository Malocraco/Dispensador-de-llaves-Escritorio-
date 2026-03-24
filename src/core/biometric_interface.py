#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
biometric_interface.py
- Interface unificada para el sistema biométrico
- Permite cambiar entre escáner real y simulador
"""

import os
from typing import Optional, Tuple, Any, Dict, List
from datetime import datetime

# Importar el sistema real
from src.core.biometric_scanner import BiometricScanner

class BiometricInterface:
    """Interface unificada para el sistema biométrico"""

    def __init__(self, use_simulator: bool = False):
        """
        Inicializa la interfaz biométrica
        (Simulator flag is ignored, real scanner is always used)
        """
        print("🔬 Usando ESCÁNER BIOMÉTRICO REAL")
        self.scanner = BiometricScanner()

    def _is_hardware_available(self) -> bool:
        """
        Verifica si el hardware biométrico está disponible
        Por ahora, simplemente verifica si estamos en modo desarrollo
        """
        # Verificar variable de entorno para forzar el uso del simulador
        # Siempre intentamos hardware real; cualquier error se maneja en BiometricScanner
        return True

    def connect(self) -> bool:
        """Conecta al dispositivo biométrico"""
        try:
            return self.scanner.connect()
        except Exception as e:
            print(f"❌ Error conectando al dispositivo: {e}")
            return False

    def disconnect(self):
        """Desconecta del dispositivo biométrico"""
        try:
            self.scanner.disconnect()
        except Exception as e:
            print(f"⚠️ Error desconectando dispositivo: {e}")

    @property
    def connected(self) -> bool:
        """Verifica si el dispositivo está conectado"""
        return getattr(self.scanner, 'connected', False)

    def test_com3_connection(self) -> bool:
        """
        Prueba específicamente la conexión en COM3
        Solo disponible en el escáner real
        """
        if hasattr(self.scanner, 'test_com3_connection'):
            return self.scanner.test_com3_connection()
        return False

    def scan_fingerprint(self, timeout: int = 30) -> Optional[bytes]:
        """
        Escanea una huella digital

        Args:
            timeout: Tiempo máximo de espera en segundos

        Returns:
            bytes: Datos de la huella escaneada o None si hay error
        """
        try:
            return self.scanner.scan_fingerprint(timeout)
        except Exception as e:
            print(f"❌ Error escaneando huella: {e}")
            return None

    def save_fingerprint_to_db(self, person_id: int, fingerprint_data: bytes) -> bool:
        """
        Guarda la huella digital en la base de datos

        Args:
            person_id: ID de la persona
            fingerprint_data: Datos binarios de la huella

        Returns:
            bool: True si se guardó correctamente
        """
        if hasattr(self.scanner, 'save_fingerprint_to_db'):
            return self.scanner.save_fingerprint_to_db(person_id, fingerprint_data)

        return False

    def verify_fingerprint_exists(self, person_id: int) -> bool:
        """
        Verifica si una persona ya tiene huella registrada

        Args:
            person_id: ID de la persona

        Returns:
            bool: True si ya tiene huella registrada
        """
        if hasattr(self.scanner, 'verify_fingerprint_exists'):
            return self.scanner.verify_fingerprint_exists(person_id)

        return False

    def register_fingerprint_for_person(self, person_id: int, person_name: str) -> Tuple[bool, str]:
        """
        Registra una huella para una persona específica

        Args:
            person_id: ID de la persona
            person_name: Nombre de la persona

        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        if hasattr(self.scanner, 'register_fingerprint_for_person'):
            return self.scanner.register_fingerprint_for_person(person_id, person_name)
            
        return False, "Error: BiometricScanner no cuenta con el método register_fingerprint_for_person"

    def update_fingerprint_for_person(self, person_id: int, person_name: str) -> Tuple[bool, str]:
        """
        Actualiza una huella para una persona específica

        Args:
            person_id: ID de la persona
            person_name: Nombre de la persona

        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        if hasattr(self.scanner, 'update_fingerprint_for_person'):
            return self.scanner.update_fingerprint_for_person(person_id, person_name)

        return self.register_fingerprint_for_person(person_id, person_name)

    def validate_fingerprint_against_database(self, scanned_characteristics: bytes) -> Optional[Dict[str, Any]]:
        """
        Valida la huella escaneada contra la base de datos

        Args:
            scanned_characteristics: Datos de la huella escaneada

        Returns:
            Optional[Dict[str, Any]]: Información del usuario si coincide, None si no
        """
        if hasattr(self.scanner, 'validate_fingerprint_against_database'):
            return self.scanner.validate_fingerprint_against_database(scanned_characteristics)

        return None

# Instancia global de la interfaz biométrica
# Forzamos el uso del escáner real (el usuario solicitó eliminar todas las simulaciones)
_use_sim = False

biometric_interface = BiometricInterface()
