#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
arduino_controller.py
- Controlador mejorado para Arduino con motor NEMA17
- Integra con la base de datos para obtener grados de llaves
- Manejo de comunicación serial y control del dispensador
"""

import time
import threading
from typing import Optional, Dict, Any, Tuple
from datetime import datetime

from src.config.settings import settings
from src.config.config import ARDUINO_PORT_DEFAULT, ARDUINO_BAUD_DEFAULT, DEFAULT_DWELL
from src.utils.db_utils import get_available_keys, get_environments, db_connect
from src.utils.utils import _import_serial, log_file
from PySide6.QtCore import QObject, Signal

class ArduinoSignals(QObject):
    rfid_detected = Signal(str)

class ArduinoController:
    """Controlador para Arduino con motor NEMA17"""
    
    def __init__(self, port: str = ARDUINO_PORT_DEFAULT, baud: int = ARDUINO_BAUD_DEFAULT):
        self.port = port
        self.baud = baud
        self.connected = False
        self.serial_connection = None
        self.current_position = 0
        self.is_moving = False
        
        # Señales para eventos asíncronos (RFID)
        self.signals = ArduinoSignals()
        self._stop_reader = False
        self._pause_reader = False # Nueva bandera para pausar lector durante comandos síncronos
        self._reader_thread = None
        
    
    def connect(self) -> bool:
        """Conecta al Arduino por puerto serial con auto-escaneo"""
        try:
            serial, err = _import_serial()
            if not serial:
                print(f"Error: PySerial no disponible: {err}")
                return False
            
            # Lista de puertos a intentar: configurar + comunes
            ports_to_try = [self.port, "COM3", "COM4", "COM5", "COM6", "COM7", "COM8", "/dev/ttyUSB0", "/dev/ttyACM0"]
            
            # Intentar excluir el puerto del sensor de huellas
            from src.config.settings import settings
            fingerprint_port = settings.fingerprint_port_default
            
            # Filtrar puertos: eliminar duplicados y excluir puerto de huella
            ports_to_try = list(dict.fromkeys(ports_to_try))
            if fingerprint_port in ports_to_try:
                # Solo excluir si no es el mismo que el puerto configurado para Arduino (caso raro de mala config)
                if fingerprint_port != self.port:
                    if fingerprint_port in ports_to_try:
                        ports_to_try.remove(fingerprint_port)
            
            for port in ports_to_try:
                try:
                    print(f"Intentando conectar al Arduino en {port}...")
                    self.serial_connection = serial.Serial(
                        port=port,
                        baudrate=self.baud,
                        timeout=5.0
                    )
                    
                    # Esperar a que Arduino esté listo (bootloader)
                    time.sleep(4)
                    
                    # Verificar conexión
                    if self._test_connection():
                        self.connected = True
                        self.port = port
                        print(f"Arduino conectado en {self.port}")
                        log_file(f"Arduino conectado en {self.port}")
                        
                        # Iniciar hilo de lectura
                        self._start_reader_thread()
                        return True
                    else:
                        self.serial_connection.close()
                        
                except Exception as e:
                    print(f"Fallo conexion en {port}: {e}")
            
            print("Error: No se pudo establecer comunicacion con Arduino en ningun puerto")
            return False
                
        except Exception as e:
            print(f"Error critico conectando al Arduino: {e}")
            log_file(f"Error critico conectando al Arduino: {e}")
            return False

    def reconnect(self) -> bool:
        """Intenta reconectar al Arduino"""
        print("Intentando reconexion al Arduino...")
        self.disconnect()
        time.sleep(1)
        return self.connect()
    
    def disconnect(self):
        """Desconecta del Arduino"""
        try:
            self._stop_reader = True
            if self._reader_thread and self._reader_thread.is_alive():
                self._reader_thread.join(timeout=1.0)
                
            if self.serial_connection and self.serial_connection.is_open:
                self.serial_connection.close()
            self.connected = False
            print("Arduino desconectado")
            log_file("Arduino desconectado")
            
        except Exception as e:
            print(f"Error desconectando Arduino: {e}")
            
    def _start_reader_thread(self):
        """Inicia el hilo de lectura en segundo plano"""
        self._stop_reader = False
        self._pause_reader = False
        self._reader_thread = threading.Thread(target=self._arduino_reader_worker, daemon=True)
        self._reader_thread.start()
        
    def _arduino_reader_worker(self):
        """Worker que lee constantemente del puerto serial"""
        while not self._stop_reader and self.connected and self.serial_connection:
            if self._pause_reader:
                time.sleep(0.05)
                continue

            try:
                if self.serial_connection and self.serial_connection.is_open and self.serial_connection.in_waiting > 0:
                    line = self.serial_connection.readline().decode('utf-8', errors='ignore').strip()
                    
                    if not line:
                        continue
                        
                    # 1. Detectar TAG RFID
                    if line.startswith("TAG:"):
                        tag_code = line.split(":", 1)[1].strip()
                        print(f"🔔 RFID DETECTADO: {tag_code}")
                        self.signals.rfid_detected.emit(tag_code)
                        
                    # 2. Logs de depuración de otros mensajes
                    elif any(x in line for x in ["MOV:", "SEQ:", "STATUS:", "CMD_RECV:", "ARDUINO_"]):
                        # Estos son mensajes de protocolo, los ignoramos aquí porque 
                        # las funciones síncronas (move_to_angle, etc.) los leerán.
                        # PERO: Si el motor no se está moviendo, podríamos imprimirlos.
                        pass
                    else:
                        print(f"Arduino [LOG]: {line}")
                        
                else:
                    time.sleep(0.05)
                    
            except Exception as e:
                if not self._stop_reader:
                    print(f"Error en hilo de lectura Arduino: {e}")
                    time.sleep(1)

    def _test_connection(self) -> bool:
        """Prueba la conexión con Arduino"""
        try:
            if not self.serial_connection:
                return False
            
            # Pausar lector para prueba síncrona
            self._pause_reader = True
            
            # Intentar handshake varias veces por si hay basura inicial
            for i in range(3):
                # Enviar comando de estado
                self._send_command(f"STATUS", pause_reader_check=False) # Evitar recursión infinita de pausa
                response = self._read_response(timeout=2.0)
                if response:
                     print(f"   >>> Intento {i+1}/3 Handshake: '{response.strip()}'")
                
                # Aceptar "ARDUINO_READY_RFID" o "OK"
                if "ARDUINO_READY" in response or "OK" in response:
                    self._pause_reader = False
                    return True
                
                time.sleep(0.5)
            
            self._pause_reader = False
            return False
            
        except Exception as e:
            print(f"Error probando conexion: {e}")
            self._pause_reader = False
            return False
    
    def _send_command(self, command: str, pause_reader_check: bool = True) -> bool:
        """Envía comando al Arduino"""
        try:
            # Permitir envío si hay conexión serial física, aunque el flag lógico no esté activo (necesario para handshake)
            if not self.serial_connection or not self.serial_connection.is_open:
                print("Arduino no conectado (Sin puerto serial abierto)")
                return False
            
            # Pausar el lector de fondo si es un comando que espera respuesta síncrona
            if pause_reader_check:
                self._pause_reader = True

            # Limpiar buffer de entrada
            self.serial_connection.reset_input_buffer()
            self.serial_connection.reset_output_buffer()
            
            # Enviar comando con CRLF para mayor compatibilidad
            command_bytes = f"{command}\n".encode('utf-8') # Solo \n es suficiente para Serial.readStringUntil o similar, pero user usa char by char
            self.serial_connection.write(command_bytes)
            self.serial_connection.flush()
            
            print(f"Comando enviado: {command}")
            return True
            
        except Exception as e:
            print(f"Error enviando comando: {e}")
            self._pause_reader = False # Restaurar si falla envío
            return False
    
    def _read_response(self, timeout: float = 5.0) -> str:
        """Lee respuesta del Arduino"""
        try:
            if not self.serial_connection or not self.serial_connection.is_open:
                self._pause_reader = False
                return ""
            
            response = ""
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                if self.serial_connection.in_waiting > 0:
                    line = self.serial_connection.readline().decode('utf-8', errors='ignore').strip()
                    if line:
                        response += line + "\n"
                        print(f"Respuesta: {line}")
                        # Si recibimos confirmación de movimiento, podemos salir antes (opcional, pero seguro)
                        if "Movimiento completado" in line:
                            self._pause_reader = False
                            return response
                time.sleep(0.1)
            
            self._pause_reader = False
            return response
            
        except Exception as e:
            print(f"Error leyendo respuesta: {e}")
            self._pause_reader = False
            return ""
    
    def home_motor(self) -> bool:
        """Mueve el motor a posición inicial (0 grados) - NO USADO EN FIRMWARE v2"""
        # El firmware del usuario devuelve solo tras finalizar la maniobra, NO tiene comando HOME explicito aparte de volver a 0
        # Pero podemos simularlo yendo a 0 si fuera necesario, aunque el firmware lo hace auto.
        return True # Asumimos que siempre vuelve a 0 solo.
    
    def move_to_key_position(self, key_id: int, dwell_seconds: int = None) -> bool:
        """Mueve el motor a la posición de una llave específica"""
        try:
            # Obtener información de la llave desde la base de datos
            key_info = self._get_key_info(key_id)
            if not key_info:
                print(f"Llave {key_id} no encontrada en la base de datos")
                return False
            
            degrees = key_info.get('angulo_grados', 0)
            if degrees is None or degrees < 0 or degrees > 360:
                print(f"Angulo invalido para llave {key_id}: {degrees}")
                return False
            
            # El firmware v2 maneja el tiempo internamente (5s), ignoramos dwell_seconds
            
            print(f"Moviendo a llave {key_id} - Angulo: {degrees} grados")
            
            # Enviar comando al Arduino format v2: "OPEN <grados>"
            command = f"OPEN {degrees}"
            if self._send_command(command):
                # Esperar respuesta "Movimiento completado"
                # El firmware espera 5s allá, así que el timeout debe ser mayor (ej 10s)
                response = self._read_response(15.0)
                if "Movimiento completado" in response:
                    self.current_position = degrees
                    print(f"Motor movido a {degrees} grados - Llave {key_id} disponible")
                    log_file(f"Motor movido a {degrees} grados para llave {key_id}")
                    return True
                else:
                    print("Error en movimiento del motor (Timeout o fallo)")
                    return False
            return False
            
        except Exception as e:
            print(f"Error moviendo a llave {key_id}: {e}")
            return False
    
    def move_to_environment(self, environment_id: int, dwell_seconds: int = None) -> bool:
        """Mueve el motor a la posición de un ambiente específico"""
        try:
            # Obtener llaves del ambiente
            keys = self._get_keys_for_environment(environment_id)
            if not keys:
                print(f"No hay llaves disponibles para ambiente {environment_id}")
                return False
            
            # Usar la primera llave disponible del ambiente
            key = keys[0]
            key_id = key['id']
            degrees = key.get('angulo_grados', 0)
            
            print(f"Moviendo a ambiente {environment_id} - Llave: {key['codigo_llave']}")
            print(f"Angulo: {degrees} grados")
            
            return self.move_to_key_position(key_id, dwell_seconds)
            
        except Exception as e:
            print(f"Error moviendo a ambiente {environment_id}: {e}")
            return False

    def move_to_angle(self, angle: float, dwell_seconds: int = None) -> bool:
        """
        Mueve el motor a un ángulo específico directamente (Abre pero NO cierra solo).
        """
        try:
            angle = float(angle)
            if angle < 0 or angle > 360:
                print(f"Angulo invalido: {angle}")
                return False
            
            if not self.connected:
                self.reconnect()
            
            print(f"Moviendo a angulo especifico: {angle} grados")
            
            # Enviar comando formato v2: "OPEN <angle>"
            command = f"OPEN {angle}"
            if self._send_command(command):
                response = self._read_response(15.0)
                if "Movimiento completado" in response:
                    self.current_position = angle
                    print(f"Motor movido a {angle} grados")
                    return True
            
            return False
            
        except Exception as e:
            print(f"Error moviendo al angulo {angle}: {e}")
            return False

    def move_to_angle_auto(self, angle: float, dwell_seconds: int = None) -> bool:
        """
        Mueve el motor, abre el servo, espera 5s, cierra y hace home de forma automática.
        Ideal para procesos de devolución desatendidos.
        """
        try:
            angle = float(angle)
            if angle < 0 or angle > 360:
                print(f"Angulo invalido: {angle}")
                return False
            
            if not self.connected:
                self.reconnect()
            
            print(f"Automático -> Moviendo a angulo: {angle} grados")
            
            # COMANDO NUEVO DE RETORNO
            command = f"OPEN_AUTO {angle}"
            if self._send_command(command):
                response = self._read_response(15.0)
                if "Movimiento completado" in response:
                    self.current_position = angle
                    print(f"Motor movido a {angle} grados para devolución")
                    return True
            
            return False
            
        except Exception as e:
            print(f"Error moviendo en modo auto {angle}: {e}")
            return False

    def close_and_home(self) -> bool:
        """
        Envía el comando para cerrar el servo y volver a la calibración home.
        """
        try:
            if not self.connected:
                self.reconnect()
            print("Enviando comando de cierre y calibracion (CLOSE_AND_HOME)...")
            # IMPORTANTE: pause_reader_check=False evita que el hilo del lector RFID se quede pausado
            return self._send_command("CLOSE_AND_HOME", pause_reader_check=False)
        except Exception as e:
            print(f"Error enviando CLOSE_AND_HOME: {e}")
            return False            
        except Exception as e:
            print(f"Error moviendo a angulo {angle}: {e}")
            return False
    
    def get_motor_status(self) -> Dict[str, Any]:
        """Obtiene el estado actual del motor"""
        try:
            if self._send_command("STATUS"):
                response = self._read_response(5.0)
                
                status = {
                    'connected': self.connected,
                    'position': self.current_position,
                    'moving': self.is_moving,
                    'response': response
                }
                
                # Parsear información de la respuesta
                if "Posición actual:" in response:
                    try:
                        pos_line = [line for line in response.split('\n') if 'Posición actual:' in line][0]
                        pos_value = pos_line.split(':')[1].strip().split()[0]
                        status['position'] = int(pos_value)
                    except:
                        pass
                
                if "Estado:" in response:
                    try:
                        state_line = [line for line in response.split('\n') if 'Estado:' in line][0]
                        state_value = state_line.split(':')[1].strip()
                        status['moving'] = 'MOVIÉNDOSE' in state_value
                    except:
                        pass
                
                return status
            else:
                return {'connected': False, 'error': 'No se pudo obtener estado'}
                
        except Exception as e:
            print(f"Error obteniendo estado: {e}")
            return {'connected': False, 'error': str(e)}
    
    def reset_motor(self) -> bool:
        """Resetea el motor a posición inicial"""
        try:
            print("Reseteando motor...")
            if self._send_command("RESET"):
                response = self._read_response(5.0)
                if "Motor reseteado" in response:
                    self.current_position = 0
                    self.is_moving = False
                    print("Motor reseteado")
                    return True
            return False
            
        except Exception as e:
            print(f"Error reseteando motor: {e}")
            return False
    
    def _get_key_info(self, key_id: int) -> Optional[Dict[str, Any]]:
        """Obtiene información de una llave desde la base de datos"""
        try:
            with db_connect() as cnx:
                cur = cnx.cursor(dictionary=True)
                query = """
                    SELECT id, codigo_llave, descripcion, ambiente_id, estado, 
                           angulo_grados, modulo, posicion_circular, tipo_llave
                    FROM llaves 
                    WHERE id = %s AND activo = 1
                """
                cur.execute(query, (key_id,))
                key = cur.fetchone()
                cur.close()
                return key
                
        except Exception as e:
            print(f"Error obteniendo informacion de llave {key_id}: {e}")
            return None
    
    def _get_keys_for_environment(self, environment_id: int) -> list:
        """Obtiene llaves disponibles para un ambiente"""
        try:
            with db_connect() as cnx:
                cur = cnx.cursor(dictionary=True)
                query = """
                    SELECT id, codigo_llave, descripcion, ambiente_id, estado, 
                           angulo_grados, modulo, posicion_circular, tipo_llave
                    FROM llaves 
                    WHERE ambiente_id = %s AND activo = 1 AND estado = 'DISPONIBLE'
                    ORDER BY codigo_llave
                """
                cur.execute(query, (environment_id,))
                keys = cur.fetchall()
                cur.close()
                return keys
                
        except Exception as e:
            print(f"Error obteniendo llaves para ambiente {environment_id}: {e}")
            return []
    
    def show_available_keys_with_angles(self) -> None:
        """Muestra llaves disponibles con sus ángulos"""
        try:
            keys = get_available_keys()
            if not keys:
                print("No hay llaves disponibles")
                return
            
            print(f"\nLLAVES DISPONIBLES CON ANGULOS ({len(keys)}):")
            print("-" * 90)
            print(f"{'ID':<5} {'CODIGO':<15} {'DESCRIPCION':<30} {'AMBIENTE':<15} {'ANGULO':<10} {'MODULO':<10}")
            print("-" * 90)
            
            for key in keys:
                ambiente = "N/A"
                if key['ambiente_id']:
                    environments = get_environments()
                    for env in environments:
                        if env['id'] == key['ambiente_id']:
                            ambiente = env['nombre'][:14]
                            break
                
                print(f"{key['id']:<5} {key['codigo_llave']:<15} {key['descripcion'][:29]:<30} {ambiente:<15} {key['angulo_grados']:<10} {key.get('modulo', 'N/A'):<10}")
            
        except Exception as e:
            print(f"Error mostrando llaves: {e}")
    
    def test_motor_sequence(self) -> bool:
        """Prueba una secuencia completa del motor"""
        try:
            print("INICIANDO PRUEBA DEL MOTOR NEMA17")
            print("=" * 50)
            
            # 1. Home
            print("1. Enviando HOME...")
            if not self.home_motor():
                return False
            
            time.sleep(2)
            
            # 2. Mover a 90 grados
            print("2. Moviendo a 90 grados...")
            if self._send_command("OPEN 90 3"):
                response = self._read_response(10.0)
                if "Movimiento completado" not in response:
                    print("Error en movimiento a 90 grados")
                    return False
            
            time.sleep(2)
            
            # 3. Mover a 180 grados
            print("3. Moviendo a 180 grados...")
            if self._send_command("OPEN 180 3"):
                response = self._read_response(10.0)
                if "Movimiento completado" not in response:
                    print("Error en movimiento a 180 degrees")
                    return False
            
            time.sleep(2)
            
            # 4. Volver a HOME
            print("4. Volviendo a HOME...")
            if not self.home_motor():
                return False
            
            print("PRUEBA COMPLETADA EXITOSAMENTE")
            return True
            
        except Exception as e:
            print(f"Error en prueba del motor: {e}")
            return False


def main():
    """Función principal de demostración"""
    print("CONTROLADOR ARDUINO NEMA17 - Sistema de Llaves CEFA")
    print("=" * 60)
    
    # Crear controlador
    controller = ArduinoController()
    
    try:
        # Conectar al Arduino
        if not controller.connect():
            print("No se pudo conectar al Arduino")
            print("Verifica:")
            print("   - Puerto COM correcto en config.py")
            print("   - Arduino conectado y encendido")
            print("   - Codigo Arduino cargado")
            return
        
        # Mostrar estado inicial
        print("\nESTADO INICIAL DEL MOTOR")
        status = controller.get_motor_status()
        print(f"   - Conectado: {status.get('connected', False)}")
        print(f"   - Posicion: {status.get('position', 'N/A')} grados")
        print(f"   - Moviendose: {status.get('moving', False)}")
        
        # Mostrar llaves disponibles
        print("\nLLAVES DISPONIBLES EN LA BASE DE DATOS")
        controller.show_available_keys_with_angles()
        
        # Prueba del motor
        print("\nPRUEBA DEL MOTOR")
        if controller.test_motor_sequence():
            print("Motor funcionando correctamente")
        else:
            print("Error en prueba del motor")
        
        # Mostrar estado final
        print("\nESTADO FINAL DEL MOTOR")
        final_status = controller.get_motor_status()
        print(f"   - Posicion final: {final_status.get('position', 'N/A')} grados")
        
        print("\nDEMOSTRACION COMPLETADA")
        print("\nPara usar en produccion:")
        print("   1. Integra con el sistema principal")
        print("   2. Usa move_to_key_position() para llaves especificas")
        print("   3. Usa move_to_environment() para ambientes")
        
    except KeyboardInterrupt:
        print("\n\nOperacion interrumpida por el usuario")
    except Exception as e:
        print(f"\n\nError durante la demostracion: {e}")
        import traceback
        traceback.print_exc()
    finally:
        controller.disconnect()


if __name__ == "__main__":
    main()

if __name__ == "__main__":
    main()
