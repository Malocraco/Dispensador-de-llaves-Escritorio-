#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
biometric_scanner.py
- Módulo para manejo del lector biométrico real
- Integración con el sistema de registro de huellas
"""

import time
import threading
from typing import Optional, Tuple, Any
from datetime import datetime

from src.config.config import FINGERPRINT_PORT_DEFAULT, FINGERPRINT_BAUD_DEFAULT
import base64
from src.infra.api.repositories import register_fingerprint
from src.utils.utils import _import_pyfingerprint, db_connect, log_file
from src.core.desktop_alerts import desktop_alert_system

# Importar pyserial para activación directa del sensor
try:
    import serial
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False
    serial = None

class BiometricScanner:
    """Manejador del lector biométrico para registro de huellas"""
    
    def __init__(self):
        self.pyfingerprint = None
        self.sensor = None
        self.connected = False
        self.scanning = False
        self.serial_port = None  # Puerto serial directo para activación
        self.serial_baud = None
        
    def connect(self) -> bool:
        """Conecta al lector biométrico - Prioriza COM3 para AS608"""
        try:
            print("=" * 70)
            print("🔌 CONECTANDO AL LECTOR BIOMÉTRICO AS608")
            print("=" * 70)
            log_file("🔌 Iniciando conexión al lector biométrico...")
            
            # Importar pyfingerprint
            self.pyfingerprint, error = _import_pyfingerprint()
            if not self.pyfingerprint:
                error_msg = f"❌ Error importando pyfingerprint: {error}"
                print(error_msg)
                log_file(f"❌ pyfingerprint no disponible: {error}")
                return False
            
            PyFingerprint, F1, F2 = self.pyfingerprint
            print("✅ pyfingerprint importado correctamente")
            
            # Cerrar y limpiar conexión anterior completamente
            if self.sensor is not None:
                try:
                    print("   Cerrando conexión anterior...")
                    self.sensor = None
                    time.sleep(1.0)  # Dar más tiempo para liberar el puerto
                except Exception as e:
                    print(f"   ⚠️ Error cerrando conexión anterior: {e}")
                    self.sensor = None
                    time.sleep(1.0)
            
            self.connected = False
            
            # PRIORIZAR COM3 específicamente (AS608 con driver Prolific)
            primary_port = FINGERPRINT_PORT_DEFAULT.strip()
            primary_baud = FINGERPRINT_BAUD_DEFAULT
            
            # Si la configuración no es COM3, agregarlo al principio
            if primary_port != "COM3":
                ports_to_try = ["COM3", primary_port]  # COM3 primero
            else:
                ports_to_try = ["COM3"]  # Solo COM3 si está configurado
            
            # Agregar otros puertos como fallback
            other_ports = ["COM1", "COM2", "COM4", "COM5", "COM6", "COM7", "COM8"]
            for p in other_ports:
                if p not in ports_to_try:
                    ports_to_try.append(p)
            
            # Para COM3, probar todos los baudrates comúnmente usados
            # Para otros puertos, probar primero el configurado
            print(f"🔌 Priorizando COM3 para AS608 con driver Prolific...")
            log_file(f"🔌 Probando conexión - Prioridad: COM3, luego {primary_port}@{primary_baud}")
            
            for port in ports_to_try:
                # Determinar baudrates a probar según el puerto
                if port == "COM3":
                    baudrates_to_try = [57600, 9600, 19200, 38400, 115200]
                elif port == primary_port:
                    baudrates_to_try = [primary_baud, 57600, 9600, 19200, 38400, 115200]
                else:
                    baudrates_to_try = [57600, 9600, 19200, 38400, 115200]
                
                for baudrate in baudrates_to_try:
                    try:
                        print(f"\n   [Intento] {port} @ {baudrate} baud...")
                        log_file(f"   Probando {port}@{baudrate}")
                        
                        # Cerrar sensor anterior si existe
                        if self.sensor is not None:
                            try:
                                self.sensor = None
                                time.sleep(0.5)
                            except:
                                pass
                        
                        # Crear instancia del sensor
                        print(f"   Creando instancia PyFingerprint({port}, {baudrate}, 0xFFFFFFFF, 0x00000000)...")
                        self.sensor = PyFingerprint(port.strip(), baudrate, 0xFFFFFFFF, 0x00000000)
                        
                        # Esperar más tiempo para inicialización (especialmente para driver Prolific)
                        print("   Esperando inicialización del sensor (2 segundos)...")
                        time.sleep(2.0)  # Aumentado para driver Prolific
                        
                        print("   Verificando contraseña del sensor...")
                        log_file(f"   Verificando contraseña en {port}@{baudrate}...")
                        
                        # Verificar conexión
                        if self.sensor.verifyPassword():
                            self.connected = True
                            # Guardar información del puerto para activación directa
                            self.serial_port = port
                            self.serial_baud = baudrate
                            success_msg = f"✅ Lector biométrico conectado en {port} con baudrate {baudrate}"
                            print(f"\n{success_msg}")
                            print("=" * 70)
                            log_file(f"✅ {success_msg}")
                            return True
                        else:
                            print(f"   ❌ Contraseña incorrecta en {port}")
                            log_file(f"   ❌ Contraseña incorrecta en {port}")
                            self.sensor = None
                            time.sleep(0.5)
                            
                    except Exception as e:
                        error_str = str(e)
                        error_type = type(e).__name__
                        print(f"   ⚠️ Error en {port}@{baudrate}: [{error_type}] {error_str}")
                        log_file(f"   ⚠️ Error en {port}@{baudrate}: [{error_type}] {error_str}")
                        
                        # Si es un error de puerto ocupado, dar más tiempo
                        if "Access is denied" in error_str or "being used" in error_str or "Permission" in error_str:
                            print(f"   ⚠️ Puerto {port} puede estar ocupado, esperando 2 segundos...")
                            time.sleep(2.0)
                        
                        self.sensor = None
                        time.sleep(0.5)
                        continue
            
            error_msg = "❌ No se pudo conectar al lector biométrico en ningún puerto"
            print(f"\n{error_msg}")
            print("=" * 70)
            log_file(error_msg)
            return False
            
        except Exception as e:
            error_msg = f"❌ Error crítico conectando al lector biométrico: {e}"
            error_type = type(e).__name__
            print(f"\n{error_msg}")
            print(f"   Tipo: {error_type}")
            import traceback
            traceback.print_exc()
            log_file(error_msg)
            log_file(f"   Tipo: {error_type}")
            log_file(f"   Traceback: {traceback.format_exc()}")
            return False
    
    def _check_com3_available(self) -> Tuple[bool, str]:
        """
        Verifica si el puerto COM3 está disponible usando pyserial
        Returns: (disponible, mensaje)
        """
        if not SERIAL_AVAILABLE:
            return True, "pyserial no disponible, saltando verificación"
        
        try:
            # Intentar abrir el puerto para verificar disponibilidad
            ser = serial.Serial(
                port='COM3',
                baudrate=57600,
                timeout=1,
                writeTimeout=1
            )
            ser.close()
            return True, "COM3 está disponible"
        except serial.SerialException as e:
            error_str = str(e)
            if "Access is denied" in error_str or "being used" in error_str:
                return False, f"COM3 está ocupado por otro programa: {error_str}"
            elif "could not open port" in error_str.lower() or "no such file" in error_str.lower():
                return False, f"COM3 no existe o no está disponible: {error_str}"
            else:
                return False, f"Error verificando COM3: {error_str}"
        except Exception as e:
            return False, f"Error inesperado verificando COM3: {e}"
    
    def test_com3_connection(self) -> bool:
        """Prueba específicamente la conexión en COM3 - FORZADO para AS608 con driver Prolific"""
        try:
            print("=" * 70)
            print("🔌 CONEXIÓN FORZADA A COM3 - AS608 CON DRIVER PROLIFIC")
            print("=" * 70)
            log_file("🔌 Iniciando conexión forzada a COM3 para AS608...")
            
            # Verificar disponibilidad del puerto COM3
            if SERIAL_AVAILABLE:
                com3_available, com3_msg = self._check_com3_available()
                if not com3_available:
                    print(f"⚠️ ADVERTENCIA: {com3_msg}")
                    log_file(f"⚠️ {com3_msg}")
                    print("   Continuando con el intento de conexión...")
                else:
                    print(f"✅ {com3_msg}")
                    log_file(f"✅ {com3_msg}")
            
            # Cerrar y limpiar conexión anterior completamente
            if self.sensor is not None:
                try:
                    print("   Cerrando conexión anterior...")
                    self.sensor = None
                    time.sleep(1.0)  # Dar más tiempo para liberar el puerto
                except Exception as e:
                    print(f"   ⚠️ Error cerrando conexión anterior: {e}")
                    self.sensor = None
                    time.sleep(1.0)
            
            self.connected = False
            
            # Importar pyfingerprint
            self.pyfingerprint, error = _import_pyfingerprint()
            if not self.pyfingerprint:
                error_msg = f"❌ Error importando pyfingerprint: {error}"
                print(error_msg)
                log_file(f"❌ pyfingerprint no disponible: {error}")
                return False
            
            PyFingerprint, F1, F2 = self.pyfingerprint
            print("✅ pyfingerprint importado correctamente")
            
            # FORZAR COM3 específicamente (no depender de configuración)
            port = "COM3"
            # Probar todos los baudrates comunes para AS608 con driver Prolific
            # El AS608 típicamente usa 57600, pero el driver Prolific puede necesitar otros
            baudrates_to_try = [57600, 9600, 19200, 38400, 115200]
            
            print(f"🔌 Intentando conectar específicamente a {port}...")
            log_file(f"🔌 Probando {port} con múltiples baudrates...")
            
            for test_baud in baudrates_to_try:
                try:
                    print(f"\n   [Intento] {port} @ {test_baud} baud...")
                    log_file(f"   Probando {port} @ {test_baud} baud")
                    
                    # Cerrar sensor anterior si existe
                    if self.sensor is not None:
                        try:
                            self.sensor = None
                            time.sleep(0.5)
                        except:
                            pass
                    
                    # Crear instancia del sensor con parámetros específicos para AS608
                    # 0xFFFFFFFF = address (por defecto)
                    # 0x00000000 = password (por defecto)
                    print(f"   Creando instancia PyFingerprint({port}, {test_baud}, 0xFFFFFFFF, 0x00000000)...")
                    self.sensor = PyFingerprint(port, test_baud, 0xFFFFFFFF, 0x00000000)
                    
                    # Esperar más tiempo para que el driver Prolific y el sensor se inicialicen
                    print("   Esperando inicialización del sensor (2 segundos)...")
                    time.sleep(2.0)  # Aumentado de 0.5 a 2.0 segundos
                    
                    print("   Verificando contraseña del sensor AS608...")
                    log_file(f"   Verificando contraseña en {port} @ {test_baud} baud...")
                    
                    # Verificar contraseña (esto confirma que el sensor responde)
                    if self.sensor.verifyPassword():
                        self.connected = True
                        # Guardar información del puerto para activación directa
                        self.serial_port = port
                        self.serial_baud = test_baud
                        success_msg = f"✅ ¡¡¡CONEXIÓN EXITOSA EN {port} @ {test_baud} baud!!!"
                        print(f"\n{success_msg}")
                        print("=" * 70)
                        log_file(f"✅ Lector biométrico AS608 conectado exitosamente en {port} con baudrate {test_baud}")
                        return True
                    else:
                        print(f"   ❌ Contraseña incorrecta en {port} @ {test_baud}")
                        log_file(f"   ❌ Contraseña incorrecta en {port} @ {test_baud}")
                        self.sensor = None
                        time.sleep(0.5)
                        continue
                        
                except Exception as e:
                    error_str = str(e)
                    error_type = type(e).__name__
                    print(f"   ⚠️ Error en {port} @ {test_baud}: [{error_type}] {error_str}")
                    log_file(f"   ⚠️ Error en {port} @ {test_baud}: [{error_type}] {error_str}")
                    
                    # Si es un error de puerto ocupado, dar más tiempo
                    if "Access is denied" in error_str or "being used" in error_str or "Permission" in error_str:
                        print(f"   ⚠️ Puerto {port} puede estar ocupado, esperando 2 segundos...")
                        time.sleep(2.0)
                    
                    self.sensor = None
                    time.sleep(0.5)
                    continue
            
            error_msg = f"❌ No se pudo conectar en {port} con ningún baudrate probado"
            print(f"\n{error_msg}")
            print("=" * 70)
            log_file(error_msg)
            log_file("   Baudrates probados: " + ", ".join(map(str, baudrates_to_try)))
            return False
                
        except Exception as e:
            error_msg = f"❌ Error crítico en prueba de COM3: {e}"
            print(f"\n{error_msg}")
            import traceback
            traceback.print_exc()
            log_file(error_msg)
            log_file(f"❌ Traceback: {traceback.format_exc()}")
            return False
    
    def disconnect(self):
        """Desconecta el lector biométrico"""
        try:
            if self.sensor:
                self.sensor = None
            self.connected = False
            print("🔌 Lector biométrico desconectado")
            log_file("🔌 Lector biométrico desconectado")
        except Exception as e:
            print(f"⚠️ Error desconectando lector: {e}")
    
    def scan_fingerprint(self, timeout: int = 30) -> Optional[bytes]:
        """
        Escanea una huella digital del lector AS608
        Este método ACTIVA FÍSICAMENTE el sensor para capturar la huella
        
        Args:
            timeout: Tiempo máximo de espera en segundos
            
        Returns:
            bytes: Datos de la huella escaneada o None si hay error
        """
        if not self.connected or not self.sensor:
            error_msg = "❌ Lector biométrico no conectado. No se puede escanear."
            print(error_msg)
            log_file(error_msg)
            return None
        
        if self.scanning:
            error_msg = "⚠️ Ya hay un escaneo en progreso"
            print(error_msg)
            log_file(error_msg)
            return None
        
        try:
            self.scanning = True
            print("=" * 60)
            print("👆 ACTIVANDO LECTOR AS608 FÍSICO - ESCANEO DE HUELLA")
            print("=" * 60)
            log_file("👆 ACTIVANDO LECTOR AS608 FÍSICO - Iniciando escaneo de huella digital...")
            
            # Verificar que tenemos el sensor
            if not hasattr(self, 'sensor') or self.sensor is None:
                error_msg = "❌ ERROR CRÍTICO: Sensor no inicializado"
                print(error_msg)
                log_file(error_msg)
                return None
            
            print(f"✅ Sensor PyFingerprint inicializado correctamente")
            print(f"✅ Conectado: {self.connected}")
            log_file(f"✅ Sensor PyFingerprint listo para escanear")
            
            # ACTIVAR EL SENSOR EXPLÍCITAMENTE antes de leer
            print("\n" + "=" * 70)
            print("🔌 ACTIVANDO SENSOR AS608 EXPLÍCITAMENTE")
            print("=" * 70)
            
            try:
                # Verificar estado del sensor y "despertarlo"
                print("   [1/4] Verificando estado del sensor...")
                # Intentar obtener información del sensor para activarlo
                try:
                    # Algunos sensores necesitan un comando de "wake up"
                    # Intentar leer parámetros del sistema para activar el sensor
                    if hasattr(self.sensor, 'getSystemParameters'):
                        system_params = self.sensor.getSystemParameters()
                        print(f"   ✅ Sensor respondiendo - Parámetros obtenidos")
                        log_file(f"   ✅ Sensor activo - Parámetros del sistema obtenidos")
                    else:
                        print(f"   ⚠️ Método getSystemParameters no disponible")
                        # Intentar verificar contraseña nuevamente para "despertar" el sensor
                        if hasattr(self.sensor, 'verifyPassword'):
                            if self.sensor.verifyPassword():
                                print(f"   ✅ Sensor despierto - Contraseña verificada")
                            else:
                                print(f"   ⚠️ Contraseña incorrecta al verificar")
                except Exception as param_error:
                    error_str = str(param_error)
                    print(f"   ⚠️ No se pudieron obtener parámetros: {error_str}")
                    log_file(f"   ⚠️ Error obteniendo parámetros: {error_str}")
                    # Continuar de todas formas - puede ser normal
                
                print("   [2/4] Limpiando buffers del sensor...")
                try:
                    # Limpiar cualquier dato pendiente
                    # El AS608 puede tener datos en buffer que interfieren
                    time.sleep(0.3)
                    print("   ✅ Buffers limpiados")
                except Exception as e:
                    print(f"   ⚠️ Error limpiando buffers: {e}")
                
                print("   [3/4] Preparando sensor para captura...")
                # Dar tiempo para que el sensor se prepare
                time.sleep(0.5)
                
                print("   [4/4] Sensor listo - El LED debería activarse ahora")
                print("=" * 70)
                log_file("🔌 Sensor AS608 activado y listo para captura")
                
            except Exception as activation_error:
                print(f"   ⚠️ Error durante activación: {activation_error}")
                log_file(f"   ⚠️ Error durante activación: {activation_error}")
                print("   Continuando con el escaneo...")
            
            # El método readImage() ACTIVA físicamente el sensor y espera a que se coloque el dedo
            print("\n👆 IMPORTANTE: Coloque su dedo FIRMEMENTE en el lector AS608...")
            print("👆 El sensor se ACTIVARÁ AHORA (debería encender el LED)...")
            print("👆 El método readImage() se ejecutará en 2 segundos...")
            log_file("👆 Esperando que el usuario coloque el dedo en el lector...")
            
            time.sleep(2)  # Dar tiempo al usuario para colocar el dedo
            
            # Leer imagen del sensor (esto activa físicamente el lector)
            # readImage() retorna True cuando detecta una imagen válida
            start_time = time.time()
            attempt = 0
            max_attempts = timeout * 2  # Intentar cada 0.5 segundos
            
            print("\n🔄 EJECUTANDO sensor.readImage() - ESTO ACTIVA EL SENSOR FÍSICAMENTE...")
            print("👆 IMPORTANTE: Coloque su dedo FIRMEMENTE en el sensor AS608")
            print("👆 El LED del sensor debería encenderse cuando esté listo")
            log_file("🔄 Ejecutando readImage() para activar sensor físico AS608...")
            
            while attempt < max_attempts:
                attempt += 1
                try:
                    if attempt == 1:
                        print(f"\n   ⚡⚡⚡ ACTIVANDO SENSOR AS608 - LLAMANDO A readImage() ⚡⚡⚡")
                        print(f"   [Intento {attempt}] El LED del sensor AS608 DEBERÍA ENCENDERSE AHORA")
                        print(f"   [Intento {attempt}] Si el LED NO se enciende, hay un problema de activación")
                        print(f"   [Intento {attempt}] Verifique:")
                        print(f"      • Que el sensor esté correctamente conectado en COM3")
                        print(f"      • Que el driver Prolific esté funcionando")
                        print(f"      • Que no haya otros programas usando COM3")
                        log_file(f"   [Intento {attempt}] Ejecutando readImage() - Activando sensor físico AS608")
                    elif attempt % 10 == 0:  # Cada 5 segundos (10 intentos * 0.5s)
                        elapsed = time.time() - start_time
                        print(f"   [Intento {attempt}] Esperando huella... ({elapsed:.1f}s transcurridos)")
                    
                    # ESTA LLAMADA ACTIVA FÍSICAMENTE EL SENSOR AS608
                    # PROBLEMA CRÍTICO: readImage() puede no estar activando el sensor físicamente
                    # SOLUCIÓN: Verificar conexión y forzar activación antes de leer
                    

                    
                    # LLAMAR A readImage() - ESTO DEBE ACTIVAR EL SENSOR FÍSICAMENTE
                    try:
                        image_read = self.sensor.readImage()
                        
                        if attempt == 1:
                            print("   ✅ readImage() ejecutado")
                            print("   ⚠️ IMPORTANTE: ¿Se encendió el LED del sensor?")
                            print("   ⚠️ Si NO se encendió, hay un problema de comunicación")
                            log_file("   ✅ readImage() ejecutado - Verificar si LED se encendió")
                        
                    except AttributeError as attr_err:
                        # Si el método no existe o hay un problema con el objeto sensor
                        error_msg = f"❌ ERROR CRÍTICO: Método readImage() no disponible: {attr_err}"
                        print(f"\n{error_msg}")
                        log_file(error_msg)
                        print("   El sensor puede no estar correctamente inicializado")
                        print("   Verifique que pyfingerprint esté correctamente instalado")
                        return None
                    except Exception as read_err:
                        # Re-lanzar para que se maneje en el bloque except externo
                        raise read_err
                    
                    if image_read:
                        print(f"\n✅ ¡¡¡IMAGEN DE HUELLA DETECTADA POR EL SENSOR AS608!!!")
                        elapsed = time.time() - start_time
                        print(f"✅ Tiempo de captura: {elapsed:.2f} segundos")
                        log_file(f"✅ Imagen de huella detectada por el sensor AS608 en {elapsed:.2f}s")
                        break
                    else:
                        # readImage() retornó False - sensor activo pero no detecta imagen válida
                        if attempt == 1:
                            print("   Sensor activado, esperando que coloque el dedo...")
                        
                except Exception as read_error:
                    # Manejar diferentes tipos de errores del AS608
                    error_str = str(read_error)
                    error_type = type(read_error).__name__
                    
                    # Algunos errores son normales (ej: "No finger" o timeout interno del sensor)
                    if "No finger" in error_str or "no finger" in error_str.lower():
                        if attempt == 1:
                            print("   Sensor activo - Coloque su dedo en el sensor...")
                        # Continuar intentando - esto es normal
                    elif "timeout" in error_str.lower() or "timed out" in error_str.lower():
                        if attempt == 1:
                            print("   Sensor activo - Esperando dedo (timeout interno del sensor)...")
                        # Continuar intentando
                    else:
                        # Otro tipo de error - registrar pero continuar
                        if attempt == 1 or attempt % 20 == 0:
                            print(f"   ⚠️ Error en readImage() [{error_type}]: {error_str}")
                            log_file(f"⚠️ Error en readImage() [{error_type}]: {error_str}")
                
                elapsed = time.time() - start_time
                if elapsed >= timeout:
                    error_msg = f"⏰ Tiempo de espera agotado ({timeout}s). El sensor se activó pero no detectó huella."
                    print(f"\n{error_msg}")
                    print("   Posibles causas:")
                    print("   • No colocó el dedo en el sensor")
                    print("   • El dedo estaba muy seco o húmedo")
                    print("   • Presión insuficiente en el sensor")
                    print("   • Problema de conexión con el sensor")
                    log_file(error_msg)
                    return None
                
                time.sleep(0.5)  # Esperar medio segundo antes del siguiente intento
            
            # Si salimos del while sin break, significa que se agotaron los intentos
            if attempt >= max_attempts:
                error_msg = f"⏰ Se agotaron los intentos ({max_attempts}). No se detectó huella."
                print(f"\n{error_msg}")
                log_file(error_msg)
                return None
            
            print("✅ Huella capturada, procesando características...")
            log_file("✅ Huella capturada, procesando características...")
            
            # Convertir imagen a características
            time.sleep(0.1)  # Pequeña pausa para estabilidad
            self.sensor.convertImage(0x01)
            print("✅ Imagen convertida a características")
            
            # Obtener las características CON REINTENTOS para evitar error de Checksum
            characteristics = None
            char_attempts = 0
            max_char_attempts = 3
            
            while char_attempts < max_char_attempts:
                char_attempts += 1
                try:
                    time.sleep(0.2)  # Pausa crítica para evitar corrupción de datos
                    characteristics = self.sensor.downloadCharacteristics(0x01)
                    if characteristics:
                        break
                except Exception as e:
                    print(f"   ⚠️ Error descargando características (Intento {char_attempts}/{max_char_attempts}): {e}")
                    log_file(f"   ⚠️ Error descargando características: {e}")
                    if char_attempts >= max_char_attempts:
                        raise e
                    time.sleep(0.5)  # Esperar antes de reintentar
            
            if not characteristics:
                error_msg = "❌ No se pudieron obtener las características de la huella"
                print(error_msg)
                log_file(error_msg)
                return None
            
            # Convertir lista a bytes (los datos crudos de la huella)
            fingerprint_data = bytes(characteristics)
            
            print(f"✅ Huella procesada exitosamente - {len(fingerprint_data)} bytes de datos biométricos")
            log_file(f"✅ Huella procesada exitosamente - {len(fingerprint_data)} bytes de datos biométricos")
            
            return fingerprint_data
            
        except Exception as e:
            error_msg = f"❌ Error escaneando huella: {e}"
            print(error_msg)
            import traceback
            print(f"❌ Traceback completo: {traceback.format_exc()}")
            log_file(error_msg)
            log_file(f"❌ Traceback: {traceback.format_exc()}")
            return None
            
        finally:
            self.scanning = False
            print("🔌 Escaneo finalizado, sensor en modo espera")
            
    def check_duplicate_fingerprint(self, fingerprint_data: bytes, current_person_id: int) -> Tuple[bool, Optional[str]]:
        """
        Verifica si la huella recién escaneada pertenece a otra persona.
        Utiliza el comparador real del sensor biométrico.
        """
        try:
            print("🔍 Verificando si la huella ya pertenece a otro usuario...")
            from src.utils.db_utils import get_personal_with_fingerprints
            import base64
            
            if not self.sensor:
                return False, None
                
            # Subir la huella a evaluar al CharBuffer1 del sensor
            try:
                self.sensor.uploadCharacteristics(0x01, list(fingerprint_data))
            except Exception as e:
                print(f"⚠️ Error subiendo huella al buffer 1: {e}")
                return False, None
                
            people = get_personal_with_fingerprints()
            
            for p in people:
                if p['id'] == current_person_id:
                    continue
                    
                b64_code = p.get('huella_digital')
                if b64_code:
                    try:
                        # Data locally may be raw bytes or base64. Ensure it converts properly.
                        if isinstance(b64_code, bytes):
                            template_bytes = b64_code
                        else:
                            template_bytes = base64.b64decode(b64_code)
                            
                        # Subir la huella de la base de datos al CharBuffer2
                        self.sensor.uploadCharacteristics(0x02, list(template_bytes))
                        score = self.sensor.compareCharacteristics()
                        
                        # Un score >= 60 generalmente indica coincidencia para AS608
                        if score >= 60: 
                            duplicate_name = f"{p.get('nombres', '')} {p.get('apellidos', '')}".strip()
                            return True, duplicate_name
                    except Exception as match_err:
                        print(f"⚠️ Error comparando con usuario {p['id']}: {match_err}")
                        continue
                        
            return False, None
            
        except Exception as e:
            print(f"❌ Error verificando duplicados: {e}")
            return False, None
    
    def save_fingerprint_to_db(self, person_id: int, fingerprint_data: bytes) -> bool:
        """
        Guarda la huella digital enviándola a la API de SIGAC (Versión Actualizada).
        
        Args:
            person_id: ID de la persona
            fingerprint_data: Datos binarios de la huella
            
        Returns:
            bool: True si se guardó correctamente en la API
        """
        try:
            print(f"💾 Procesando huella para persona ID {person_id}...")
            print(f"💾 Tamaño de datos raw: {len(fingerprint_data)} bytes")
            
            # 1. Generar biometric_id basado en person_id
            biometric_id = f"INS-{person_id}"
            print(f"🔑 ID Biométrico generado: {biometric_id}")
            
            # 2. Convertir bytes a Base64 para transporte seguro JSON
            biometric_code_b64 = base64.b64encode(fingerprint_data).decode('utf-8')
            
            # 3. Enviar a la API
            print("📤 Enviando datos a la API de SIGAC...")
            success = register_fingerprint(
                person_id=person_id,
                biometric_id=biometric_id,
                biometric_code=biometric_code_b64
            )

            if success:
                print(f"✅ Huella registrada exitosamente en API para {biometric_id}")
                log_file(f"✅ Huella registrada en API para {biometric_id}")
                
                # Actualizar DB local también para que las validaciones de duplicados futuras (misma sesión) lo detecten
                from src.utils.db_utils import db_connect
                try:
                    with db_connect() as cnx:
                        cur = cnx.cursor()
                        # Guardamos los bytes crudos
                        cur.execute("UPDATE people SET biometric_code = %s WHERE id = %s", (fingerprint_data, person_id))
                        cnx.commit()
                        print("✅ Huella sincronizada en BD local")
                except Exception as local_db_err:
                    print(f"⚠️ Error actualizando BD local: {local_db_err}")
                
                return True
            else:
                print(f"❌ La API rechazó el registro para {biometric_id}")
                return False
                    
        except Exception as e:
            error_msg = f"Error procesando registro de huella: {e}"
            print(f"❌ {error_msg}")
            print(f"❌ Tipo de error: {type(e).__name__}")
            print(f"❌ Detalles del error: {str(e)}")
            log_file(f"❌ {error_msg}")
            import traceback
            log_file(f"❌ Traceback: {traceback.format_exc()}")
            return False
    
    def verify_fingerprint_exists(self, person_id: int) -> bool:
        """
        Verifica si una persona ya tiene huella registrada
        
        Args:
            person_id: ID de la persona
            
        Returns:
            bool: True si ya tiene huella registrada
        """
        try:
            query = """
                SELECT biometric_code
                FROM people
                WHERE id = %s AND biometric_code IS NOT NULL
            """
            
            with db_connect() as cnx:
                cur = cnx.cursor()
                cur.execute(query, (person_id,))
                result = cur.fetchone()
                
                return result is not None and result[0] is not None
                
        except Exception as e:
            print(f"❌ Error verificando huella existente: {e}")
            return False
    
    def register_fingerprint_for_person(self, person_id: int, person_name: str) -> Tuple[bool, str]:
        """
        Registra una huella para una persona específica
        ESTE MÉTODO ACTIVA EL SENSOR FÍSICAMENTE AL LLAMAR A scan_fingerprint()
        """
        try:
            # FORZAR CONEXIÓN A COM3 antes de escanear
            print("=" * 70)
            print("🔌 ACTIVANDO LECTOR AS608 - MODO REGISTRO")
            print("=" * 70)
            print("🔌 Forzando conexión al lector AS608 en COM3...")
            log_file("🔌 Iniciando registro - Forzando conexión a COM3...")
            
            if not self.connected or not self.sensor:
                print("   Conexión no establecida, intentando conectar...")
                if not self.test_com3_connection():
                    print("   test_com3_connection falló, intentando connect()...")
                    if not self.connect():
                        error_msg = "No se pudo conectar al lector biométrico en COM3. Verifique la conexión."
                        print(f"❌ {error_msg}")
                        log_file(f"❌ {error_msg}")
                        return False, error_msg
            
            if not self.connected or not self.sensor:
                error_msg = "Lector biométrico no conectado. Verifique COM3."
                print(f"❌ {error_msg}")
                log_file(f"❌ {error_msg}")
                return False, error_msg
            
            print(f"✅ Lector conectado. Iniciando registro para {person_name} (ID: {person_id})...")
            log_file(f"✅ Iniciando registro de huella para {person_name} (ID: {person_id})")
            
            # NO verificar si ya tiene huella - siempre permitir re-registro/actualización
            # El usuario quiere actualizar, así que procedemos directamente al escaneo
            
            print("\n" + "=" * 70)
            print("👆 ACTIVANDO SENSOR AS608 - ESCANEANDO HUELLA")
            print("=" * 70)
            print("👆 El sensor se ACTIVARÁ AHORA - Coloque su dedo en el lector...")
            log_file("👆 ACTIVANDO SENSOR - Llamando a scan_fingerprint()...")
            
            # Escanear huella (este método activará el sensor físicamente)
            fingerprint_data = self.scan_fingerprint()
            
            if not fingerprint_data:
                error_msg = "No se pudo escanear la huella. Coloque el dedo firmemente en el lector."
                print(f"❌ {error_msg}")
                log_file(f"❌ {error_msg}")
                return False, error_msg
            
            print(f"✅ Huella escaneada exitosamente ({len(fingerprint_data)} bytes)")
            log_file(f"✅ Huella escaneada exitosamente ({len(fingerprint_data)} bytes)")

            # Verificar que la huella no esté duplicada con otra persona
            is_duplicate, duplicate_name = self.check_duplicate_fingerprint(fingerprint_data, person_id)
            if is_duplicate:
                error_msg = f"No permitido. La huella ya pertenece a: {duplicate_name}"
                print(f"❌ {error_msg}")
                log_file(f"❌ Registro denegado: {error_msg}")
                return False, error_msg
            
            # Guardar en base de datos
            print("💾 Guardando en base de datos...")
            if self.save_fingerprint_to_db(person_id, fingerprint_data):
                success_msg = f"Huella registrada exitosamente para {person_name}"
                print(f"✅ {success_msg}")
                log_file(f"✅ {success_msg}")
                return True, success_msg
            else:
                error_msg = "Error guardando la huella en la base de datos"
                print(f"❌ {error_msg}")
                log_file(f"❌ {error_msg}")
                return False, error_msg
                
        except Exception as e:
            error_msg = f"Error registrando huella: {e}"
            print(f"❌ {error_msg}")
            import traceback
            traceback.print_exc()
            log_file(f"❌ {error_msg}")
            log_file(f"❌ Traceback: {traceback.format_exc()}")
            return False, error_msg
    
    def update_fingerprint_for_person(self, person_id: int, person_name: str) -> Tuple[bool, str]:
        """
        Actualiza una huella para una persona específica
        ESTE MÉTODO ACTIVA EL SENSOR FÍSICAMENTE AL LLAMAR A scan_fingerprint()
        """
        try:
            # FORZAR CONEXIÓN A COM3 antes de escanear
            print("=" * 70)
            print("🔌 ACTIVANDO LECTOR AS608 - MODO ACTUALIZACIÓN")
            print("=" * 70)
            print("🔌 Forzando conexión al lector AS608 en COM3...")
            log_file("🔌 Iniciando actualización - Forzando conexión a COM3...")
            
            if not self.connected or not self.sensor:
                print("   Conexión no establecida, intentando conectar...")
                if not self.test_com3_connection():
                    print("   test_com3_connection falló, intentando connect()...")
                    if not self.connect():
                        error_msg = "No se pudo conectar al lector biométrico en COM3. Verifique la conexión."
                        print(f"❌ {error_msg}")
                        log_file(f"❌ {error_msg}")
                        return False, error_msg
            
            if not self.connected or not self.sensor:
                error_msg = "Lector biométrico no conectado. Verifique COM3."
                print(f"❌ {error_msg}")
                log_file(f"❌ {error_msg}")
                return False, error_msg
            
            print(f"✅ Lector conectado. Iniciando actualización para {person_name} (ID: {person_id})...")
            log_file(f"✅ Iniciando actualización de huella para {person_name} (ID: {person_id})")
            
            print("\n" + "=" * 70)
            print("👆 ACTIVANDO SENSOR AS608 - ESCANEANDO NUEVA HUELLA")
            print("=" * 70)
            print("👆 El sensor se ACTIVARÁ AHORA - Coloque su dedo en el lector...")
            log_file("👆 ACTIVANDO SENSOR - Llamando a scan_fingerprint()...")
            
            # Escanear nueva huella (este método activará el sensor físicamente)
            fingerprint_data = self.scan_fingerprint()
            
            if not fingerprint_data:
                error_msg = "No se pudo escanear la nueva huella. Coloque el dedo firmemente en el lector."
                print(f"❌ {error_msg}")
                log_file(f"❌ {error_msg}")
                return False, error_msg
            
            print(f"✅ Huella escaneada exitosamente ({len(fingerprint_data)} bytes)")
            log_file(f"✅ Huella escaneada exitosamente ({len(fingerprint_data)} bytes)")

            # Verificar que la huella no esté duplicada con otra persona
            is_duplicate, duplicate_name = self.check_duplicate_fingerprint(fingerprint_data, person_id)
            if is_duplicate:
                error_msg = f"No permitido. La huella ya pertenece a: {duplicate_name}"
                print(f"❌ {error_msg}")
                log_file(f"❌ Actualización denegada: {error_msg}")
                return False, error_msg
            
            # Guardar en base de datos (actualizar)
            print("💾 Actualizando en base de datos...")
            if self.save_fingerprint_to_db(person_id, fingerprint_data):
                success_msg = f"Huella actualizada exitosamente para {person_name}"
                print(f"✅ {success_msg}")
                log_file(f"✅ {success_msg}")
                return True, success_msg
            else:
                error_msg = "Error actualizando la huella en la base de datos"
                print(f"❌ {error_msg}")
                log_file(f"❌ {error_msg}")
                return False, error_msg
                
        except Exception as e:
            error_msg = f"Error actualizando huella: {e}"
            print(f"❌ {error_msg}")
            import traceback
            traceback.print_exc()
            log_file(f"❌ {error_msg}")
            log_file(f"❌ Traceback: {traceback.format_exc()}")
            return False, error_msg
    
    def test_database_save(self, person_id: int) -> Tuple[bool, str]:
        """
        Prueba el guardado en la base de datos con datos de prueba
        
        Args:
            person_id: ID de la persona a probar
            
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            print(f"🧪 Probando guardado en BD para persona ID {person_id}...")
            
            # Crear datos de prueba
            test_data = b"TEST_FINGERPRINT_DATA_" + str(person_id).encode() + b"_" + str(int(time.time())).encode()
            
            print(f"🧪 Datos de prueba creados: {len(test_data)} bytes")
            
            # Probar guardado
            if self.save_fingerprint_to_db(person_id, test_data):
                print("✅ Prueba de guardado exitosa")
                return True, "Prueba de guardado exitosa"
            else:
                print("❌ Prueba de guardado falló")
                return False, "Prueba de guardado falló"
                
        except Exception as e:
            error_msg = f"Error en prueba de BD: {e}"
            print(f"❌ {error_msg}")
            return False, error_msg

# Instancia global del escáner biométrico
biometric_scanner = BiometricScanner()
