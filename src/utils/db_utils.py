#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
db_utils.py
- Utilidades específicas para la base de datos sistema_llaves_v2
- Manejo de personal, huellas digitales y tipos de personal
"""

import json
import time
from datetime import datetime, timedelta
from typing import List, Tuple, Optional, Dict, Any
from src.config.config import DB_CONFIG
import aiomysql

def _import_mysql():
    """Importa mysql.connector de forma diferida"""
    try:
        import mysql.connector as mysql
        return mysql, None
    except Exception as e:
        return None, e

def _db_params_from_config() -> Dict[str, Any]:
    """Normaliza los parámetros de conexión tomados de DB_CONFIG."""
    cfg = DB_CONFIG or {}
    return {
        "host": cfg.get("host", "localhost"),
        "user": cfg.get("user", "root"),
        "password": cfg.get("password", ""),
        "database": cfg.get("database") or cfg.get("db") or cfg.get("name"),
        "db": cfg.get("database") or cfg.get("db") or cfg.get("name"),
        "port": int(cfg.get("port", 3306)),
    }

def db_connect():
    """Conexión síncrona a MySQL (compatibilidad con vistas PySide6)."""
    mysql, err = _import_mysql()
    if not mysql:
        raise ImportError(f"mysql.connector no disponible: {err}")
    params = _db_params_from_config()
    return mysql.connect(
        host=params["host"],
        user=params["user"],
        password=params["password"],
        database=params["database"],
        autocommit=True,
        port=params["port"],
    )

async def async_db_connect():
    """Conexión asíncrona a MySQL."""
    params = _db_params_from_config()
    return await aiomysql.connect(
        host=params["host"],
        user=params["user"],
        password=params["password"],
        db=params["db"],
        port=params["port"],
        autocommit=True
    )

async def async_get_people(limit: int = 200) -> List[Dict[str, Any]]:
    """
    Obtiene usuarios de la tabla `people` de forma asíncrona (flujo ligero).
    Se limita la cantidad por defecto para no bloquear la UI.
    """
    try:
        rows: List[Dict[str, Any]] = []
        async for batch in async_stream_people(batch_size=min(limit, 1000), max_records=limit):
            rows.extend(batch)
            if len(rows) >= limit:
                break
        return rows[:limit]
    except Exception as e:
        print(f"❌ Error obteniendo people (async): {e}")
        return []


async def async_stream_people(batch_size: int = 500, max_records: Optional[int] = None):
    """
    Generador asíncrono que obtiene personas de `people` en lotes ordenados por ID.
    - batch_size controla cuántos registros se traen por viaje a la BD.
    - max_records permite cortar la transmisión si se quiere un máximo.
    Pensado para UIs: reduce el riesgo de congelar el hilo principal al cargar tablas grandes.
    """
    cnx = None
    cur = None
    delivered = 0
    try:
        cnx = await async_db_connect()
        cur = await cnx.cursor(aiomysql.DictCursor)
        query = """
            SELECT
                id,
                document_type,
                document_number,
                first_name,
                first_last_name,
                second_last_name,
                misena_email,
                sena_email,
                personal_email,
                biometric_code,
                biometric_id,
                created_at,
                updated_at
            FROM people
            WHERE deleted_at IS NULL
              AND id > %s
            ORDER BY id ASC
            LIMIT %s
        """
        last_id = 0
        while True:
            limit = batch_size
            if max_records is not None:
                remaining = max_records - delivered
                if remaining <= 0:
                    break
                limit = min(limit, remaining)
            await cur.execute(query, (last_id, limit))
            rows = await cur.fetchall()
            if not rows:
                break
            last_id = rows[-1]["id"]
            delivered += len(rows)
            yield rows
            if max_records is not None and delivered >= max_records:
                break
    except Exception as e:
        print(f"❌ Error obteniendo people en streaming (async): {e}")
        return
    finally:
        try:
            if cur:
                await cur.close()
        except Exception:
            pass
        try:
            if cnx:
                cnx.close()
        except Exception:
            pass

def get_personal_types() -> List[Dict[str, Any]]:
    """Obtiene tipos de personal desde la tabla roles (tipos_personal no existe en sicefa)"""
    query = """
        SELECT id,
               name AS nombre,
               COALESCE(description, '') AS descripcion,
               5 AS max_llaves_por_dia,
               NULL AS permisos_especiales,
               1 AS activo
        FROM roles
        WHERE deleted_at IS NULL
        ORDER BY name
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query)
            types = cur.fetchall()
            cur.close()
            return types
    except Exception as e:
        print(f"❌ Error obteniendo tipos de personal: {e}")
        return []


def get_all_personal(limit: int = 500) -> List[Dict[str, Any]]:
    """Obtiene todo el personal activo desde la tabla personal"""
    query = """
        SELECT p.id, 0 as tipo_personal_id, p.document_type as documento_tipo, p.document_number as documento_numero,
               p.first_name as nombres,
               CONCAT(p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as apellidos,
               COALESCE(p.sena_email, p.misena_email, p.personal_email, '') as email,
               p.telephone1 as telefono, p.address as direccion,
               p.date_of_birth as fecha_nacimiento, p.gender as genero, p.biometric_code as huella_digital, p.updated_at as fecha_registro_huella,
               1 as activo, NULL as fecha_contratacion, NULL as fecha_terminacion,
               COALESCE((
                    SELECT r.name
                    FROM users u
                    JOIN role_user ru ON u.id = ru.user_id
                    JOIN roles r ON ru.role_id = r.id
                    WHERE u.person_id = p.id
                    LIMIT 1
               ), 'SIN TIPO') as tipo_personal_nombre,
               5 as max_llaves_por_dia
        FROM people p
        WHERE p.deleted_at IS NULL
        ORDER BY p.first_name, p.first_last_name
        LIMIT %s
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query, (limit,))
            personal = cur.fetchall()
            cur.close()
            print(f"🔍 DEBUG - get_all_personal: {len(personal)} registros obtenidos")
            if personal:
                print(f"🔍 DEBUG - Primer registro: {personal[0]}")
            return personal
    except Exception as e:
        print(f"❌ Error obteniendo personal: {e}")
        import traceback
        traceback.print_exc()
        return []

def get_personal_with_fingerprints() -> List[Dict[str, Any]]:
    """Obtiene personal con huellas digitales registradas"""
    query = """
        SELECT p.id, 0 as tipo_personal_id, p.document_type as documento_tipo, p.document_number as documento_numero,
               p.first_name as nombres,
               CONCAT(p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as apellidos,
               COALESCE(p.sena_email, p.misena_email, p.personal_email, '') as email,
               p.telephone1 as telefono, p.address as direccion,
               p.date_of_birth as fecha_nacimiento, p.gender as genero, p.biometric_code as huella_digital, p.updated_at as fecha_registro_huella,
               1 as activo, NULL as fecha_contratacion, NULL as fecha_terminacion,
               COALESCE((
                    SELECT r.name
                    FROM users u
                    JOIN role_user ru ON u.id = ru.user_id
                    JOIN roles r ON ru.role_id = r.id
                    WHERE u.person_id = p.id
                    LIMIT 1
               ), 'SIN TIPO') as tipo_personal_nombre,
               5 as max_llaves_por_dia
        FROM people p
        WHERE p.biometric_code IS NOT NULL
          AND p.deleted_at IS NULL
        ORDER BY p.first_name, p.first_last_name
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query)
            personal = cur.fetchall()
            cur.close()
            return personal
    except Exception as e:
        print(f"❌ Error obteniendo personal con huellas: {e}")
        return []

def get_personal_by_id(personal_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene información de una persona específica por ID"""
    query = """
        SELECT p.id, 0 as tipo_personal_id, p.document_type as documento_tipo, p.document_number as documento_numero,
               p.first_name as nombres,
               CONCAT(p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as apellidos,
               COALESCE(p.sena_email, p.misena_email, p.personal_email, '') as email,
               p.telephone1 as telefono, p.address as direccion,
               p.date_of_birth as fecha_nacimiento, p.gender as genero, p.biometric_code as huella_digital, p.biometric_id, p.updated_at as fecha_registro_huella,
               1 as activo, NULL as fecha_contratacion, NULL as fecha_terminacion,
               COALESCE((
                    SELECT r.name
                    FROM users u
                    JOIN role_user ru ON u.id = ru.user_id
                    JOIN roles r ON ru.role_id = r.id
                    WHERE u.person_id = p.id
                    LIMIT 1
               ), 'SIN TIPO') as tipo_personal_nombre,
               5 as max_llaves_por_dia,
               NULL as permisos_especiales
        FROM people p
        WHERE p.id = %s AND p.deleted_at IS NULL
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query, (personal_id,))
            person = cur.fetchone()
            cur.close()
            return person
    except Exception as e:
        print(f"❌ Error obteniendo personal ID {personal_id}: {e}")
        return None

def get_personal_by_document(document_type: str, document_number: str) -> Optional[Dict[str, Any]]:
    """Obtiene información de una persona por tipo y número de documento"""
    query = """
        SELECT p.id, 0 as tipo_personal_id, p.document_type as documento_tipo, p.document_number as documento_numero,
               p.first_name as nombres,
               CONCAT(p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as apellidos,
               COALESCE(p.sena_email, p.misena_email, p.personal_email, '') as email,
               p.telephone1 as telefono, p.address as direccion,
               p.date_of_birth as fecha_nacimiento, p.gender as genero, p.biometric_code as huella_digital, p.updated_at as fecha_registro_huella,
               1 as activo, NULL as fecha_contratacion, NULL as fecha_terminacion,
               COALESCE((
                    SELECT r.name
                    FROM users u
                    JOIN role_user ru ON u.id = ru.user_id
                    JOIN roles r ON ru.role_id = r.id
                    WHERE u.person_id = p.id
                    LIMIT 1
               ), 'SIN TIPO') as tipo_personal_nombre,
               5 as max_llaves_por_dia,
               NULL as permisos_especiales
        FROM people p
        WHERE p.document_type = %s AND p.document_number = %s
          AND p.deleted_at IS NULL
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query, (document_type, document_number))
            person = cur.fetchone()
            cur.close()
            return person
    except Exception as e:
        print(f"❌ Error obteniendo personal por documento {document_type} {document_number}: {e}")
        return None

def get_available_keys() -> List[Dict[str, Any]]:
    """Obtiene las llaves disponibles desde la tabla llaves"""
    query = """
        SELECT id, codigo_llave, descripcion, ambiente_id, estado, activo,
               angulo_grados, modulo, posicion_circular, tipo_llave
        FROM llaves
        WHERE activo = 1 AND estado = 'DISPONIBLE'
        ORDER BY codigo_llave
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query)
            keys = cur.fetchall()
            cur.close()
            return keys
    except Exception as e:
        print(f"❌ Error obteniendo llaves disponibles: {e}")
        return []

def get_environments() -> List[Dict[str, Any]]:
    """Obtiene los ambientes disponibles"""
    query = """
        SELECT id, nombre, descripcion, ubicacion, capacidad, activo, estado
        FROM ambientes
        WHERE activo = 1
        ORDER BY nombre
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query)
            environments = cur.fetchall()
            cur.close()
            return environments
    except Exception as e:
        print(f"❌ Error obteniendo ambientes: {e}")
        return []

def get_active_key_assignments() -> List[Dict[str, Any]]:
    """Obtiene las asignaciones activas de llaves"""
    query = """
        SELECT al.id, al.personal_id, al.llave_id, al.fecha_asignacion,
               al.fecha_devolucion, al.estado, al.motivo, al.notas,
               p.first_name as nombres, CONCAT(p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as apellidos, p.document_number as documento_numero,
               l.codigo_llave as llave_codigo, l.descripcion as llave_descripcion,
               a.nombre as ambiente_nombre
        FROM asignaciones_llaves al
        JOIN people p ON al.personal_id = p.id
        JOIN llaves l ON al.llave_id = l.id
        JOIN ambientes a ON l.ambiente_id = a.id
        WHERE al.estado = 'ACTIVA'
        ORDER BY al.fecha_asignacion DESC
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query)
            assignments = cur.fetchall()
            cur.close()
            return assignments
    except Exception as e:
        print(f"❌ Error obteniendo asignaciones activas: {e}")
        return []

def get_active_key_assignment_by_key_id(key_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene la asignación activa de una llave específica (basado en key_movements)"""
    query = """
        SELECT km.id, km.person_id as personal_id, km.key_id as llave_id, km.ts as fecha_asignacion,
               'ACTIVA' as estado,
               p.first_name as nombres, CONCAT(p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as apellidos, p.document_number as documento_numero,
               k.label as llave_codigo, k.label as llave_descripcion,
               e.name as ambiente_nombre
        FROM `keys` k
        LEFT JOIN key_movements km ON k.id = km.key_id
        LEFT JOIN people p ON km.person_id = p.id
        LEFT JOIN environment_keys ek ON k.id = ek.key_id
        LEFT JOIN environments e ON ek.environment_id = e.id
        WHERE k.id = %s
          AND k.status IN ('dispensed', 'IN_USE')
          AND km.action = 'DISPENSE'
        ORDER BY km.ts DESC
        LIMIT 1
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            print(f"  🔍 DB_UTILS DEBUG: Executing query for key_id={key_id}")
            cur.execute(query, (key_id,))
            assignment = cur.fetchone()
            print(f"  🔍 DB_UTILS DEBUG: Query result: {assignment}")

            # Fallback: Si no hay movimiento activo, buscar el ÚLTIMO historial de quien la tuvo
            if not assignment:
                print(f"  🔍 DB_UTILS DEBUG: Checking history fallback for key_id={key_id}")

                # Buscar el último DISPENSE registrado, sin importar el estado actual de la llave
                history_query = """
                    SELECT km.id, km.person_id as personal_id, km.key_id as llave_id, km.ts as fecha_asignacion,
                        'HISTORICAL' as estado,
                        p.first_name as nombres, CONCAT(p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as apellidos, p.document_number as documento_numero,
                        k.label as llave_codigo, k.label as llave_descripcion,
                        e.name as ambiente_nombre
                    FROM key_movements km
                    JOIN `keys` k ON km.key_id = k.id
                    JOIN people p ON km.person_id = p.id
                    LEFT JOIN environment_keys ek ON k.id = ek.key_id
                    LEFT JOIN environments e ON ek.environment_id = e.id
                    WHERE km.key_id = %s AND km.action = 'DISPENSE'
                    ORDER BY km.ts DESC
                    LIMIT 1
                """
                cur.execute(history_query, (key_id,))
                history_res = cur.fetchone()

                if history_res:
                    print(f"✅ Recuperada asignación histórica para llave {key_id}: {history_res.get('nombres')} {history_res.get('apellidos')}")
                    return history_res

                # Si ni siquiera hay historial, entonces sí es un Limbo total
                cur.execute("SELECT id, status, label FROM `keys` WHERE id = %s", (key_id,))
                k_res = cur.fetchone()
                print(f"  🔍 DB_UTILS DEBUG: Fallback key status: {k_res}")

                if k_res:
                    print(f"⚠️ Llave {key_id} sin historial de movimiento. Creando asignación dummy.")
                    return {
                        'id': -1 * key_id,
                        'personal_id': 0,
                        'llave_id': key_id,
                        'llave_codigo': k_res['label'],
                        'llave_descripcion': k_res['label'],
                        'ambiente_nombre': 'Desconocido',
                        'estado': 'ACTIVA',
                        'nombres': 'Limbo',
                        'apellidos': 'User'
                    }

            cur.close()
            return assignment
    except Exception as e:
        print(f"❌ Error obteniendo asignación activa para llave {key_id}: {e}")
        return None

def verify_emergency_pin(pin: str) -> Optional[Dict[str, Any]]:
    """Verifica el PIN de emergencia y retorna el usuario si coincide."""
    query = """
        SELECT p.id, p.document_type as documento_tipo, p.document_number as documento_numero,
               p.first_name as nombres,
               CONCAT(p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as apellidos,
               COALESCE(p.sena_email, p.misena_email, p.personal_email, '') as email,
               p.telephone1 as telefono, p.address as direccion,
               p.date_of_birth as fecha_nacimiento, p.gender as genero, p.biometric_code as huella_digital, p.biometric_id, p.updated_at as fecha_registro_huella,
               1 as activo, NULL as fecha_contratacion, NULL as fecha_terminacion,
               COALESCE((
                    SELECT r.name
                    FROM users u
                    JOIN role_user ru ON u.id = ru.user_id
                    JOIN roles r ON ru.role_id = r.id
                    WHERE u.person_id = p.id
                    LIMIT 1
               ), 'SIN TIPO') as tipo_personal_nombre,
               5 as max_llaves_por_dia,
               NULL as permisos_especiales,
               COALESCE(
                   (SELECT CASE 
                              WHEN r.name LIKE '%%Admin%%' THEN 7 
                              WHEN r.name LIKE '%%Seguridad%%' THEN 6 
                              ELSE NULL 
                           END
                    FROM users u JOIN role_user ru ON u.id = ru.user_id JOIN roles r ON ru.role_id = r.id
                    WHERE u.person_id = p.id LIMIT 1),
                   e.employee_type_id
               ) as tipo_personal_id
        FROM people p
        LEFT JOIN employees e ON p.id = e.person_id
        WHERE p.pin = %s AND p.deleted_at IS NULL
        HAVING tipo_personal_id IN (6, 7)
        LIMIT 1
    """
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query, (pin,))
            person = cur.fetchone()
            cur.close()
            return person
    except Exception as e:
        print(f"❌ Error verificando PIN: {e}")
        return None

def update_emergency_pin(person_id: int, new_pin: str) -> bool:
    """Actualiza el PIN de emergencia de un usuario."""
    query = "UPDATE people SET pin = %s WHERE id = %s"
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            cur.execute(query, (new_pin, person_id))
            cnx.commit()
            cur.close()
            return True
    except Exception as e:
        print(f"❌ Error actualizando PIN: {e}")
        return False


def create_logs_table_if_not_exists():
    """Crea la tabla de logs locales si no existe"""
    query = """
    CREATE TABLE IF NOT EXISTS desktop_access_logs (
        id INT AUTO_INCREMENT PRIMARY KEY,
        person_id INT NULL,
        biometric_id VARCHAR(50) NULL,
        action VARCHAR(50),
        details VARCHAR(255),
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            cur.execute(query)
            cur.close()
    except Exception as e:
        print(f"❌ Error creando tabla de logs: {e}")

def log_desktop_access(biometric_id: str, person_id: int = None, action: str = "INFO", details: str = ""):
    """Registra un evento local en desktop_access_logs"""
    try:
        # Asegurar que la tabla existe
        create_logs_table_if_not_exists()

        query = """
            INSERT INTO desktop_access_logs (biometric_id, person_id, action, details, created_at)
            VALUES (%s, %s, %s, %s, NOW())
        """
        with db_connect() as cnx:
            cur = cnx.cursor()
            cur.execute(query, (biometric_id, person_id, action, details))
            cnx.commit()
            cur.close()
    except Exception as e:
        print(f"❌ Error registrando log local: {e}")

def get_system_logs(limit: int = 200) -> List[Dict[str, Any]]:
    """Obtiene historial unificado de key_movements y desktop_access_logs"""
    # Intentamos crear la tabla por si acaso
    create_logs_table_if_not_exists()

    query = """
        SELECT * FROM (
            -- 1. Movimientos de Llaves (Éxitos)
            SELECT
                km.ts as fecha,
                CONCAT(p.first_name, ' ', p.first_last_name) as usuario,
                p.document_number as documento,
                CONCAT('Ambiente: ', a.name) as evento,
                km.action as tipo,
                km.status as detalles
            FROM key_movements km
            JOIN people p ON km.person_id = p.id
            LEFT JOIN environments a ON km.environment_id = a.id

            UNION ALL

            -- 2. Logs Locales (Fallos/Intentos)
            SELECT
                dal.created_at as fecha,
                COALESCE(CONCAT(p.first_name, ' ', p.first_last_name), 'Desconocido') as usuario,
                COALESCE(p.document_number, dal.biometric_id) as documento,
                'Sistema Desktop' as evento,
                dal.action as tipo,
                dal.details as detalles
            FROM desktop_access_logs dal
            LEFT JOIN people p ON dal.person_id = p.id
        ) as all_logs
        ORDER BY fecha DESC
        LIMIT %s
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query, (limit,))
            logs = cur.fetchall()
            cur.close()
            return logs
    except Exception as e:
        print(f"❌ Error obteniendo logs del sistema: {e}")
        return []


def assign_key_to_person(personal_id: int, key_id: int, observations: str = "") -> bool:
    """Asigna una llave a una persona y actualiza el estado del ambiente (SICEFA v2)"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()

            # 1. Verificar disponibilidad en tabla KEYS
            cur.execute("SELECT status FROM `keys` WHERE id = %s", (key_id,))
            key_result = cur.fetchone()

            if not key_result:
                print(f"❌ La llave {key_id} no existe en tabla keys")
                return False

            key_status = key_result[0] # tuple index 0

            # En SICEFA, los estados son: 'OK', 'available', 'reserved', 'dispensed', 'lost', 'maintenance'
            # Permitimos asignar si está OK o available
            if key_status not in ('OK', 'available'):
                print(f"❌ La llave {key_id} no está disponible (estado: {key_status})")
                return False

            # 2. Obtener datos adicionales para el log (environment_id, slot_id)
            # Environment
            cur.execute("SELECT environment_id FROM environment_keys WHERE key_id = %s LIMIT 1", (key_id,))
            env_res = cur.fetchone()
            environment_id = env_res[0] if env_res else None

            # Slot
            cur.execute("SELECT id FROM wheel_slots WHERE current_key_id = %s LIMIT 1", (key_id,))
            slot_res = cur.fetchone()
            slot_id = slot_res[0] if slot_res else None

            # 3. Registrar movimiento en key_movements
            # status: 'SUCCESS', action: 'DISPENSE'
            insert_query = """
                INSERT INTO key_movements
                (status, action, slot_id, key_id, environment_id, person_id, ts)
                VALUES ('SUCCESS', 'DISPENSE', %s, %s, %s, %s, NOW())
            """
            cur.execute(insert_query, (slot_id, key_id, environment_id, personal_id))

            # 4. Actualizar estado de la llave
            cur.execute("UPDATE `keys` SET status = 'dispensed' WHERE id = %s", (key_id,))

            # 5. Actualizar estado del ambiente a "No Disponible" si corresponde
            if environment_id:
                # Verificar si quedan llaves disponibles
                cur.execute("""
                    SELECT COUNT(*) FROM `keys` k
                    INNER JOIN environment_keys ek ON k.id = ek.key_id
                    WHERE ek.environment_id = %s AND k.status IN ('OK', 'available')
                """, (environment_id,))

                available_keys = cur.fetchone()[0]
                if available_keys == 0:
                    update_environment_status(environment_id, 'No Disponible')

            cnx.commit()
            cur.close()
            print(f"✅ Llave {key_id} asignada exitosamente a personal {personal_id}")
            return True

    except Exception as e:
        print(f"❌ Error asignando llave: {e}")
        import traceback
        traceback.print_exc()
        return False

def return_key_from_person(assignment_id: int, observations: str = "") -> bool:
    """Devuelve una llave de una persona y actualiza el estado del ambiente (SICEFA v2)"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()

            key_id = None
            person_id = None
            slot_id = None
            environment_id = None

            # 1. Obtener información de la asignación (key_movements)
            # a) Si assignment_id > 0, buscamos en key_movements
            if assignment_id > 0:
                cur.execute("SELECT key_id, person_id, slot_id, environment_id FROM key_movements WHERE id = %s", (assignment_id,))
                res = cur.fetchone()
                if res:
                    key_id = res[0]
                    person_id = res[1]
                    slot_id = res[2]
                    environment_id = res[3]

            # b) Si assignment_id < 0, es un dummy creado por get_active_key_assignment
            elif assignment_id < 0:
                key_id = abs(assignment_id)
                print(f"⚠️ Retornando llave en estado 'limbo' (activada manualmente o sin registro): {key_id}")

                # Intentar recuperar info auxiliar
                cur.execute("SELECT environment_id FROM environment_keys WHERE key_id = %s LIMIT 1", (key_id,))
                env_res = cur.fetchone()
                environment_id = env_res[0] if env_res else None

                cur.execute("SELECT id FROM wheel_slots WHERE current_key_id = %s LIMIT 1", (key_id,))
                slot_res = cur.fetchone()
                slot_id = slot_res[0] if slot_res else None

                person_id = None # No sabemos quién la tenía

            if not key_id:
                # Fallback final
                print(f"❌ No se encontró movimiento/asignación con ID {assignment_id}")
                return False

            # 2. Registrar retorno en key_movements
            insert_query = """
                INSERT INTO key_movements
                (status, action, slot_id, key_id, environment_id, person_id, ts)
                VALUES ('SUCCESS', 'RETURN', %s, %s, %s, %s, NOW())
            """
            cur.execute(insert_query, (slot_id, key_id, environment_id, person_id))

            # 3. Actualizar estado de la llave a 'available'
            cur.execute("UPDATE `keys` SET status = 'available' WHERE id = %s", (key_id,))

            # 4. Actualizar estado del ambiente a "Disponible" si corresponde
            if environment_id:
                # Verificar si hay llaves activas/ocupadas del ambiente (dispensed, IN_USE)
                cur.execute("""
                    SELECT COUNT(*) FROM `keys` k
                    INNER JOIN environment_keys ek ON k.id = ek.key_id
                    WHERE ek.environment_id = %s AND k.status IN ('dispensed', 'IN_USE')
                """, (environment_id,))

                occupied_keys = cur.fetchone()[0]
                if occupied_keys == 0:
                    update_environment_status(environment_id, 'Disponible')

            cnx.commit()
            cur.close()
            print(f"✅ Llave {key_id} devuelta exitosamente")
            return True

    except Exception as e:
        print(f"❌ Error devolviendo llave: {e}")
        import traceback
        traceback.print_exc()
        return False

def return_key_by_id(key_id: int, observations: str = "") -> bool:
    """Devuelve una llave directamente por su ID (nuevo método)"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()

            # Actualizar estado de la llave
            try:
                cur.execute("UPDATE keys SET status = 'available' WHERE id = %s", (key_id,))
                is_new_schema = True
            except Exception:
                cur.execute("UPDATE llaves SET estado = 'DISPONIBLE' WHERE id = %s", (key_id,))
                is_new_schema = False

            # Obtener el ambiente asociado y actualizar su estado
            environment_id = get_environment_by_key(key_id)
            if environment_id:
                # Verificar si hay llaves activas del ambiente
                has_active_keys = check_environment_has_active_keys(environment_id)
                if not has_active_keys:
                    # No hay llaves activas, marcar ambiente como disponible
                    update_environment_status(environment_id, 'Disponible')

            cnx.commit()
            cur.close()
            print(f"✅ Llave {key_id} devuelta exitosamente")
            if environment_id:
                print(f"   🏢 Ambiente {environment_id} actualizado a Disponible")
            return True

    except Exception as e:
        print(f"❌ Error devolviendo llave: {e}")
        import traceback
        traceback.print_exc()
        return False

def log_access(personal_id: int, action: str, details: str = "") -> bool:
    """Registra un acceso en la tabla logs_acceso"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()

            insert_query = """
                INSERT INTO logs_acceso
                (personal_id, tipo_accion, fecha_hora, exitoso, ip_address, notas)
                VALUES (%s, %s, NOW(), 1, '127.0.0.1', %s)
            """
            cur.execute(insert_query, (personal_id, action, details))

            cnx.commit()
            cur.close()
            return True

    except Exception as e:
        print(f"❌ Error registrando acceso: {e}")
        return False

def get_access_logs(limit: int = 100) -> List[Dict[str, Any]]:
    """Obtiene los logs de acceso más recientes"""
    query = """
        SELECT l.id, l.personal_id, l.fecha_hora, l.tipo_accion, l.notas,
               l.ip_address, l.exitoso, l.calidad_huella, p.nombres, p.apellidos, p.documento_numero
        FROM logs_acceso l
        JOIN personal p ON l.personal_id = p.id
        ORDER BY l.fecha_hora DESC
        LIMIT %s
    """

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(query, (limit,))
            logs = cur.fetchall()
            cur.close()
            return logs
    except Exception as e:
        print(f"❌ Error obteniendo logs de acceso: {e}")
        return []

def test_database_connection() -> bool:
    """Prueba la conexión a la base de datos"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            cur.execute("SELECT 1")
            result = cur.fetchone()
            cur.close()

            if result and result[0] == 1:
                print("✅ Conexión a la base de datos exitosa")
                return True
            else:
                print("❌ Conexión a la base de datos falló")
                return False

    except Exception as e:
        print(f"❌ Error conectando a la base de datos: {e}")
        return False

# ============ FUNCIONES PARA PERSON_ENVIRONMENT_ACCESS ============

def get_person_environment_access(person_id: int) -> List[Dict[str, Any]]:
    """Obtiene los ambientes asignados a una persona"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute("""
                SELECT
                    pea.id,
                    pea.person_id,
                    pea.environment_id,
                    pea.valid_from,
                    pea.valid_to,
                    pea.access_level,
                    e.name as environment_name,
                    e.status as environment_status
                FROM person_environment_access pea
                INNER JOIN environments e ON pea.environment_id = e.id
                WHERE pea.person_id = %s
                  AND e.deleted_at IS NULL
                  AND (pea.valid_to IS NULL OR pea.valid_to >= CURDATE())
                ORDER BY e.name
            """, (person_id,))
            accesses = cur.fetchall()
            cur.close()
            return accesses
    except Exception as e:
        print(f"❌ Error obteniendo accesos de ambiente: {e}")
        return []

def create_person_environment_access(person_id: int, environment_id: int,
                                     access_level: str = 'normal',
                                     valid_from: Optional[datetime] = None,
                                     valid_to: Optional[datetime] = None) -> bool:
    """Crea un acceso de persona a ambiente"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()

            # Verificar si ya existe
            cur.execute("""
                SELECT id FROM person_environment_access
                WHERE person_id = %s AND environment_id = %s
            """, (person_id, environment_id))
            if cur.fetchone():
                print(f"⚠️  Acceso ya existe para persona {person_id} y ambiente {environment_id}")
                return True

            # Si no se especifica, usar fechas por defecto
            if not valid_from:
                from datetime import datetime
                valid_from = datetime.now()
            if not valid_to:
                from datetime import timedelta
                valid_to = valid_from + timedelta(days=365)

            cur.execute("""
                INSERT INTO person_environment_access
                (person_id, environment_id, valid_from, valid_to, access_level)
                VALUES (%s, %s, %s, %s, %s)
            """, (person_id, environment_id, valid_from, valid_to, access_level))

            cnx.commit()
            cur.close()
            print(f"✅ Acceso creado: persona {person_id} -> ambiente {environment_id}")
            return True
    except Exception as e:
        print(f"❌ Error creando acceso: {e}")
        return False

def update_environment_status(environment_id: int, status: str) -> bool:
    """Actualiza el estado de un ambiente (Disponible/No Disponible)"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            cur.execute("""
                UPDATE environments
                SET status = %s, updated_at = NOW()
                WHERE id = %s AND deleted_at IS NULL
            """, (status, environment_id))
            cnx.commit()
            affected = cur.rowcount
            cur.close()
            if affected > 0:
                print(f"✅ Estado de ambiente {environment_id} actualizado a: {status}")
                return True
            else:
                print(f"⚠️  Ambiente {environment_id} no encontrado o no se actualizó")
                return False
    except Exception as e:
        print(f"❌ Error actualizando estado de ambiente: {e}")
        return False

def get_environment_by_key(key_id: int) -> Optional[int]:
    """Obtiene el ID del ambiente asociado a una llave"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            cur.execute("""
                SELECT environment_id
                FROM environment_keys
                WHERE key_id = %s
                LIMIT 1
            """, (key_id,))
            result = cur.fetchone()
            cur.close()
            if result:
                return result[0]
            return None
    except Exception as e:
        print(f"❌ Error obteniendo ambiente por llave: {e}")
        return None

def check_environment_has_active_keys(environment_id: int) -> bool:
    """Verifica si un ambiente tiene llaves asignadas activamente"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            # Verificar si hay llaves del ambiente con estado 'dispensed' o 'reserved'
            cur.execute("""
                SELECT COUNT(*)
                FROM keys k
                INNER JOIN environment_keys ek ON k.id = ek.key_id
                WHERE ek.environment_id = %s
                  AND k.status IN ('dispensed', 'reserved')
            """, (environment_id,))
            count = cur.fetchone()[0]
            cur.close()
            return count > 0
    except Exception as e:
        print(f"❌ Error verificando llaves activas: {e}")
        return False

def get_environments_by_access(person_id: int, include_unavailable: bool = False) -> List[Dict[str, Any]]:
    """
    Obtiene los ambientes a los que una persona tiene acceso.
    Si include_unavailable es True, incluye también los no disponibles (para administradores).
    """
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)

            if include_unavailable:
                # Administrador: ver todos los ambientes con acceso
                query = """
                    SELECT DISTINCT
                        e.id,
                        e.name,
                        e.description,
                        e.status,
                        e.length,
                        e.latitude,
                        pea.access_level,
                        pea.valid_from,
                        pea.valid_to
                    FROM person_environment_access pea
                    INNER JOIN environments e ON pea.environment_id = e.id
                    WHERE pea.person_id = %s
                      AND e.deleted_at IS NULL
                      AND (pea.valid_to IS NULL OR pea.valid_to >= CURDATE())
                    ORDER BY e.name
                """
            else:
                # Usuario normal: solo ambientes disponibles
                query = """
                    SELECT DISTINCT
                        e.id,
                        e.name,
                        e.description,
                        e.status,
                        e.length,
                        e.latitude,
                        pea.access_level,
                        pea.valid_from,
                        pea.valid_to
                    FROM person_environment_access pea
                    INNER JOIN environments e ON pea.environment_id = e.id
                    WHERE pea.person_id = %s
                      AND e.deleted_at IS NULL
                      AND e.status = 'Disponible'
                      AND (pea.valid_to IS NULL OR pea.valid_to >= CURDATE())
                    ORDER BY e.name
                """

            cur.execute(query, (person_id,))
            environments = cur.fetchall()
            cur.close()
            return environments
    except Exception as e:
        print(f"❌ Error obteniendo ambientes por acceso: {e}")
        return []

def get_daily_programming_from_db(day: str, person_id: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    Obtiene la programación de instructores desde la base de datos (fallback).
    Intenta usar la vista 'vw_current_instructor_environments' o la tabla 'instructor_programs'.
    Allows filtering by person_id.
    """

    # Base queries
    query_view_base = """
        SELECT
            person_id,
            first_name,
            first_last_name,
            second_last_name,
            date,
            start_time,
            end_time,
            environment_name,
            program_name,
            competence_name
        FROM vw_current_instructor_environments
        WHERE date = %s
    """

    query_manual_base = """
        SELECT
            p.id as person_id,
            p.first_name,
            p.first_last_name,
            p.second_last_name,
            ip.date,
            ip.start_time,
            ip.end_time,
            e.name as environment_name,
            pr.name as program_name,
            NULL as competence_name
        FROM instructor_programs ip
        JOIN instructor_program_people ipp ON ip.id = ipp.instructor_program_id
        JOIN people p ON ipp.person_id = p.id
        LEFT JOIN environment_instructor_programs eip ON ip.id = eip.instructor_program_id
        LEFT JOIN environments e ON eip.environment_id = e.id
        LEFT JOIN courses c ON ip.course_id = c.id
        LEFT JOIN programs pr ON c.program_id = pr.id
        WHERE ip.date = %s
    """

    params = [day]

    if person_id:
        query_view_base += " AND person_id = %s"
        query_manual_base += " AND p.id = %s"
        params.append(person_id)

    query_view_base += " ORDER BY start_time ASC"
    query_manual_base += " ORDER BY ip.start_time ASC"

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)

            # Try view first (if it exists and matches schema)
            try:
                # Adapting the view query projection to match the new dynamic query structure
                # We need to construct the full query string here again because the previous function layout
                # had the SELECT part hardcoded inside execute.
                # Let's reconstruct it properly.

                # Dynamic View Query
                view_select = """
                    SELECT
                        person_id,
                        first_name,
                        first_last_name,
                        NULL as second_last_name,
                        date,
                        start_time,
                        end_time,
                        environment_name,
                        'Programa' as program_name,
                        NULL as competence_name
                    FROM vw_current_instructor_environments
                    WHERE date = %s
                """
                view_params = [day]
                if person_id:
                    view_select += " AND person_id = %s"
                    view_params.append(person_id)
                view_select += " ORDER BY start_time ASC"

                cur.execute(view_select, tuple(view_params))
                results = cur.fetchall()
                if results:
                    return results
            except Exception as e:
                # print(f"⚠️ View access failed: {e}")
                pass

            # Fallback to manual query
            cur.execute(query_manual_base, tuple(params))
            return cur.fetchall()

    except Exception as e:
        print(f"❌ Error obtaining daily programming from DB: {e}")
        return []



def is_user_admin(person_id: int) -> bool:
    """Verifica si un usuario es administrador según su rol en staff"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            cur.execute("""
                SELECT role
                FROM staff
                WHERE person_id = %s
                  AND deleted_at IS NULL
                  AND state = 'Activo'
                ORDER BY created_at DESC
                LIMIT 1
            """, (person_id,))
            result = cur.fetchone()
            cur.close()
            if result:
                role = result[0].upper()
                return 'ADMIN' in role or role == 'ADMINISTRADOR'
            return False
    except Exception as e:
        print(f"❌ Error verificando si es admin: {e}")
        return False

def get_daily_schedule(date=None) -> List[Dict[str, Any]]:
    """Obtiene la programación del día especificado desde la base de datos"""
    if date is None:
        from datetime import datetime
        date = datetime.now().strftime('%Y-%m-%d')

    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)

            # Consulta para obtener programación del día con información de instructores y ambientes
            # Consulta para obtener programación del día con información de instructores y ambientes
            # Usamos instructor_programs como fuente de verdad
            query = """
                SELECT
                    p.id as instructor_id,
                    CONCAT(p.first_name, ' ', p.first_last_name, ' ', COALESCE(p.second_last_name, '')) as instructor_nombre,
                    a.nombre as ambiente_nombre,
                    a.descripcion as ambiente_descripcion,
                    'INSTRUCTOR' as tipo_personal,
                    ip.date as fecha_asignacion,
                    ip.start_time,
                    ip.end_time,
                    k.id as key_id,
                    k.codigo_llave,
                    k.descripcion as llave_descripcion
                FROM instructor_programs ip
                JOIN instructor_program_people ipp ON ip.id = ipp.instructor_program_id
                JOIN people p ON ipp.person_id = p.id
                JOIN environment_instructor_programs eip ON ip.id = eip.instructor_program_id
                JOIN environments a ON eip.environment_id = a.id
                LEFT JOIN keys_environments ke ON a.id = ke.environment_id
                LEFT JOIN `keys` k ON ke.key_id = k.id
                WHERE ip.date = %s
                  AND (ip.state = 'active' OR ip.state IS NULL)
                ORDER BY ip.start_time ASC
            """

            cur.execute(query, (date,))
            results = cur.fetchall()
            cur.close()

            # Si no hay datos reales, devolver lista vacía
            if not results:
                print(f"📭 No hay asignaciones de llaves para la fecha: {date}")
                return []

            # Procesar datos reales
            schedule_data = []
            for i, row in enumerate(results):
                # Generar horarios basados en la hora de asignación
                hora_inicio = "08:00" if i == 0 else f"{8 + (i * 2):02d}:00"
                hora_fin = f"{10 + (i * 2):02d}:00"

                schedule_data.append({
                    'id': row['instructor_id'],
                    'ambiente': row['ambiente_nombre'],
                    'instructor': row['instructor_nombre'],
                    'programa_formacion': f"{row['llave_descripcion']} - Ficha {row['codigo_llave']}",
                    'hora_inicio': hora_inicio,
                    'hora_fin': hora_fin,
                    'fecha': date,
                    'tipo_personal': row['tipo_personal']
                })

            return schedule_data

    except Exception as e:
        print(f"❌ Error obteniendo programación real: {e}")
        return []

async def get_weekly_schedule() -> List[Dict[str, Any]]:
    """
    Versión asíncrona de get_weekly_schedule().
    Obtiene programación real desde SICEFA usando aiomysql.
    """
    try:
        cnx = await async_db_connect()
        cur = await cnx.cursor(aiomysql.DictCursor)

        query = """
            SELECT
                ip.id,
                ip.date,
                ip.start_time,
                ip.end_time,
                ip.activity_name,
                ip.activity_description,
                ip.course_id,
                COALESCE(e.name, '') AS environment_name,
                COALESCE(e.description, '') AS environment_description,
                COALESCE(CONCAT_WS(' ', p.first_name, p.first_last_name, p.second_last_name), 'Sin instructor') AS instructor_name
            FROM instructor_programs ip
            LEFT JOIN instructor_program_people ipp ON ipp.instructor_program_id = ip.id
            LEFT JOIN people p ON p.id = ipp.person_id
            LEFT JOIN environment_instructor_programs eip ON eip.instructor_program_id = ip.id
            LEFT JOIN environments e ON e.id = eip.environment_id
            ORDER BY ip.date ASC, ip.start_time ASC
            LIMIT 500
        """

        await cur.execute(query)
        results = await cur.fetchall()
        await cur.close()
        cnx.close()

        if not results:
            print("📭 No hay programación en SICEFA")
            return []

        day_names = ["LUNES", "MARTES", "MIERCOLES", "JUEVES", "VIERNES", "SABADO", "DOMINGO"]

        schedule_data = []

        for row in results:
            fecha = row["date"]

            try:
                dia_semana = day_names[fecha.weekday()]
            except Exception:
                dia_semana = "DIA"

            programa = row.get("activity_name") or ""
            if not programa:
                programa = f"Curso {row.get('course_id')}"
            if row.get("activity_description"):
                programa = f"{programa} - {row['activity_description']}"

            schedule_data.append(
                {
                    "id": row["id"],
                    "dia_semana": dia_semana,
                    "instructor": row["instructor_name"],
                    "ambiente": row["environment_name"] or "Sin ambiente",
                    "programa_formacion": programa,
                    "hora_inicio": str(row["start_time"])[:5] if row.get("start_time") else "",
                    "hora_fin": str(row["end_time"])[:5] if row.get("end_time") else "",
                    "tipo_programacion": row.get("activity_name") or "",
                    "notas": row.get("activity_description") or "",
                    "tipo_personal": "INSTRUCTOR",
                    "fecha": str(fecha),
                }
            )

        print(f"✅ Programación cargada: {len(schedule_data)} elementos")
        return schedule_data

    except Exception as e:
        print(f"❌ Error obteniendo programación: {e}")
        return []

def get_sample_schedule_data(date) -> List[Dict[str, Any]]:
    """Datos de ejemplo mejorados para la programación"""
    return [
        {
            'id': 1,
            'ambiente': 'Aula 101 - Programación',
            'instructor': 'Carlos Mendoza',
            'programa_formacion': 'Programación Básica - Ficha 001',
            'hora_inicio': '08:00',
            'hora_fin': '10:00',
            'fecha': date,
            'tipo_personal': 'INSTRUCTOR'
        },
        {
            'id': 2,
            'ambiente': 'Laboratorio 201 - Desarrollo',
            'instructor': 'Ana García',
            'programa_formacion': 'Desarrollo Web - Ficha 002',
            'hora_inicio': '10:00',
            'hora_fin': '12:00',
            'fecha': date,
            'tipo_personal': 'INSTRUCTOR'
        },
        {
            'id': 3,
            'ambiente': 'Aula 102 - Bases de Datos',
            'instructor': 'Luis Rodríguez',
            'programa_formacion': 'Bases de Datos - Ficha 003',
            'hora_inicio': '14:00',
            'hora_fin': '16:00',
            'fecha': date,
            'tipo_personal': 'INSTRUCTOR'
        },
        {
            'id': 4,
            'ambiente': 'Laboratorio 202 - Algoritmos',
            'instructor': 'María López',
            'programa_formacion': 'Algoritmos - Ficha 004',
            'hora_inicio': '16:00',
            'hora_fin': '18:00',
            'fecha': date,
            'tipo_personal': 'INSTRUCTOR'
        },
        {
            'id': 5,
            'ambiente': 'Aula 103 - Avanzado',
            'instructor': 'Pedro Sánchez',
            'programa_formacion': 'Programación Avanzada - Ficha 005',
            'hora_inicio': '18:00',
            'hora_fin': '20:00',
            'fecha': date,
            'tipo_personal': 'INSTRUCTOR'
        },
        {
            'id': 6,
            'ambiente': 'Laboratorio 203 - IA',
            'instructor': 'Sofia Martínez',
            'programa_formacion': 'Inteligencia Artificial - Ficha 006',
            'hora_inicio': '20:00',
            'hora_fin': '22:00',
            'fecha': date,
            'tipo_personal': 'INSTRUCTOR'
        }
    ]

def search_schedule_by_name(search_term: str, date=None) -> List[Dict[str, Any]]:
    """Busca en la programación por nombre del instructor"""
    if not search_term:
        return get_daily_schedule(date)

    all_schedule = get_daily_schedule(date)
    search_term_lower = search_term.lower()

    # Filtrar por nombre del instructor
    filtered_schedule = [
        item for item in all_schedule
        if search_term_lower in item['instructor'].lower()
    ]

    return filtered_schedule

def get_database_info() -> Dict[str, Any]:
    """Obtiene información general de la base de datos"""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)

            # Contar registros en cada tabla principal
            # 'personal' -> 'people', 'tipos_personal' -> 'roles'
            tables = ['people', 'roles', 'llaves', 'ambientes', 'asignaciones_llaves']
            counts = {}

            for table in tables:
                cur.execute(f"SELECT COUNT(*) as count FROM {table}")
                result = cur.fetchone()
                counts[table] = result['count'] if result else 0

            # Contar personal con huellas
            cur.execute("SELECT COUNT(*) as count FROM people WHERE biometric_code IS NOT NULL")
            result = cur.fetchone()
            counts['people_con_huellas'] = result['count'] if result else 0

            # Contar llaves disponibles
            cur.execute("SELECT COUNT(*) as count FROM llaves WHERE estado = 'DISPONIBLE'")
            result = cur.fetchone()
            counts['llaves_disponibles'] = result['count'] if result else 0

            cur.close()

            return {
                'total_personal': counts.get('people', 0),
                'personal_con_huellas': counts.get('people_con_huellas', 0),
                'tipos_personal': counts.get('roles', 0),
                'total_llaves': counts.get('llaves', 0),
                'llaves_disponibles': counts.get('llaves_disponibles', 0),
                'total_ambientes': counts.get('ambientes', 0),
                'asignaciones_activas': counts.get('asignaciones_llaves', 0)
            }

    except Exception as e:
        print(f"❌ Error obteniendo información de la base de datos: {e}")
        return {}


def get_instructor_week_schedule(personal_id: int) -> Dict[str, List[Dict[str, Any]]]:
    """Obtiene programación semanal del instructor desde `programaciones`.
    Retorna un dict por día con items: { 'inicio': 'HH:MM', 'fin': 'HH:MM', 'ambiente': str, 'tipo': str }
    """
    order = ['LUNES', 'MARTES', 'MIERCOLES', 'JUEVES', 'VIERNES', 'SABADO', 'DOMINGO']
    out: Dict[str, List[Dict[str, Any]]] = {d: [] for d in order}
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute(
                """
                SELECT p.dia_semana, p.hora_inicio, p.hora_fin, p.tipo_programacion,
                       a.id AS ambiente_id, a.nombre AS ambiente_nombre
                FROM programaciones p
                JOIN ambientes a ON a.id = p.ambiente_id
                WHERE p.personal_id = %s AND (p.activo = 1 OR p.activo IS NULL)
                ORDER BY FIELD(p.dia_semana,'LUNES','MARTES','MIERCOLES','JUEVES','VIERNES','SABADO','DOMINGO'), p.hora_inicio
                """,
                (personal_id,)
            )
            rows = cur.fetchall() or []
            cur.close()
        for r in rows:
            day = (r.get('dia_semana') or '').upper()
            if day not in out:
                out[day] = []
            def _fmt(t):
                try:
                    return str(r[t])[:5]
                except Exception:
                    val = r.get(t)
                    return val.strftime('%H:%M') if hasattr(val, 'strftime') else (val or '')
            out[day].append({
                'inicio': _fmt('hora_inicio'),
                'fin': _fmt('hora_fin'),
                'ambiente': r.get('ambiente_nombre') or '',
                'ambiente_id': r.get('ambiente_id'),
                'tipo': r.get('tipo_programacion') or ''
            })
        # limpiar días sin items
        return {d: out[d] for d in order if out.get(d)}
    except Exception as e:
        print(f"❌ Error obteniendo programación semanal del instructor {personal_id}: {e}")
        return {}

def get_last_dispensed_key(person_id: int) -> Optional[Dict[str, Any]]:
    """
    Obtiene la última llave dispensada a una persona que aún no ha sido devuelta.
    Consulta la tabla `key_movements`.
    Retorna un dict con {key_id, slot_id, key_name, slot_number, etc.} o None.
    """
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)

            # Buscar el último movimiento de esta persona
            # Si es DISPENSE, asumimos que tiene la llave.
            # Si es RETURN, ya la devolvió.
            query = """
                SELECT
                    km.id, km.action, km.key_id, km.slot_id, km.ts,
                    k.label as key_code,
                    ws.slot_number, ws.angle_deg
                FROM key_movements km
                JOIN `keys` k ON km.key_id = k.id
                JOIN wheel_slots ws ON km.slot_id = ws.id
                WHERE km.person_id = %s
                ORDER BY km.id DESC
                LIMIT 1
            """
            cur.execute(query, (person_id,))
            last_movement = cur.fetchone()
            cur.close()

            if last_movement and last_movement['action'] == 'DISPENSE':
                print(f"🔍 Persona {person_id} tiene llave pendiente: {last_movement['key_code']} (Slot {last_movement['slot_number']})")
                return last_movement

            return None

    except Exception as e:
        print(f"❌ Error verificando llave pendiente: {e}")
        return None

def get_all_keys_with_details() -> List[Dict[str, Any]]:
    """Obtiene todas las llaves y sus detalles (ángulo en wheel_slots, ambiente)."""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            query = """
                SELECT k.id, k.label as nombre_llave, k.tag_code, k.status,
                       ws.angle_deg as angulo, e.name as ambiente_nombre, e.id as ambiente_id
                FROM `keys` k
                LEFT JOIN wheel_slots ws ON k.id = ws.current_key_id
                LEFT JOIN environment_keys ek ON k.id = ek.key_id
                LEFT JOIN environments e ON ek.environment_id = e.id
                ORDER BY k.id DESC
            """
            cur.execute(query)
            keys = cur.fetchall()
            cur.close()
            return keys
    except Exception as e:
        print(f"❌ Error obteniendo detalles de llaves: {e}")
        return []

def register_new_key(label: str, tag_code: str, angle_deg: float) -> bool:
    """Registra una nueva llave y la asigna a un wheel_slot disponible o crea uno nuevo."""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            
            # Buscar un wheel_slot disponible
            cur.execute("SELECT id FROM wheel_slots WHERE current_key_id IS NULL AND status IN ('available', 'free') LIMIT 1")
            slot = cur.fetchone()

            # Insertar la llave
            insert_key = "INSERT INTO `keys` (label, tag_code, status, created_at) VALUES (%s, %s, 'available', NOW())"
            cur.execute(insert_key, (label, tag_code if tag_code else None))
            key_id = cur.lastrowid

            if slot:
                # Actualizar el wheel_slot
                slot_id = slot[0]
                update_slot = "UPDATE wheel_slots SET current_key_id = %s, status = 'BUSY', angle_deg = %s WHERE id = %s"
                cur.execute(update_slot, (key_id, angle_deg, slot_id))
            else:
                # Crear un nuevo wheel_slot asumiendo un incremento en el slot_number
                cur.execute("SELECT MAX(slot_number) FROM wheel_slots")
                max_slot = cur.fetchone()[0]
                next_slot = 1 if max_slot is None else max_slot + 1
                insert_slot = "INSERT INTO wheel_slots (slot_number, status, angle_deg, current_key_id, created_at) VALUES (%s, 'BUSY', %s, %s, NOW())"
                cur.execute(insert_slot, (next_slot, angle_deg, key_id))
            
            cnx.commit()
            cur.close()
            return True
    except Exception as e:
        print(f"❌ Error registrando nueva llave: {e}")
        return False

def update_key_details(key_id: int, label: str, tag_code: str, angle_deg: float) -> bool:
    """Actualiza los detalles de una llave existente, incluyendo su ángulo en el dispensador."""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            
            # Actualizar llave
            cur.execute("UPDATE `keys` SET label = %s, tag_code = %s, updated_at = NOW() WHERE id = %s", 
                        (label, tag_code if tag_code else None, key_id))
            
            # Buscar si tiene un wheel_slot asignado
            cur.execute("SELECT id FROM wheel_slots WHERE current_key_id = %s LIMIT 1", (key_id,))
            slot = cur.fetchone()
            
            if slot:
                # Actualizar el ángulo
                cur.execute("UPDATE wheel_slots SET angle_deg = %s WHERE id = %s", (angle_deg, slot[0]))
            else:
                # Crear nuevo slot para esta llave
                cur.execute("SELECT MAX(slot_number) FROM wheel_slots")
                max_slot = cur.fetchone()[0]
                next_slot = 1 if max_slot is None else max_slot + 1
                insert_slot = "INSERT INTO wheel_slots (slot_number, status, angle_deg, current_key_id, created_at) VALUES (%s, 'BUSY', %s, %s, NOW())"
                cur.execute(insert_slot, (next_slot, angle_deg, key_id))
            
            cnx.commit()
            cur.close()
            return True
    except Exception as e:
        print(f"❌ Error actualizando llave: {e}")
        return False

def update_key_rfid_tag(key_id: int, tag_code: str) -> bool:
    """Actualiza el código RFID (tag) de una llave."""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            query = "UPDATE `keys` SET tag_code = %s, updated_at = NOW() WHERE id = %s"
            cur.execute(query, (tag_code, key_id))
            cnx.commit()
            cur.close()
            return True
    except Exception as e:
        print(f"❌ Error actualizando tag RFID: {e}")
        return False

def get_unassigned_environments() -> List[Dict[str, Any]]:
    """Obtiene ambientes sin llaves asignadas (solo Aulas y Laboratorios)."""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            query = """
                SELECT e.id, e.name, ce.name as clase
                FROM environments e
                JOIN class_environments ce ON e.class_environment_id = ce.id
                LEFT JOIN environment_keys ek ON e.id = ek.environment_id
                WHERE ek.key_id IS NULL AND e.deleted_at IS NULL AND ce.name IN ('Aula Convencional', 'Laboratorio')
                ORDER BY ce.name, e.name
            """
            cur.execute(query)
            envs = cur.fetchall()
            cur.close()
            return envs
    except Exception as e:
        print(f"❌ Error obteniendo ambientes no asignados: {e}")
        return []

def assign_environment_to_key(key_id: int, environment_id: int) -> bool:
    """Asigna un nuevo ambiente a la llave (elimina asociación previa si existe)."""
    try:
        with db_connect() as cnx:
            cur = cnx.cursor()
            
            # Borrar asociaciones anteriores para esta llave
            cur.execute("DELETE FROM environment_keys WHERE key_id = %s", (key_id,))
            
            # Insertar nueva asignación
            cur.execute("INSERT INTO environment_keys (environment_id, key_id) VALUES (%s, %s)", (environment_id, key_id))
            
            cnx.commit()
            cur.close()
            return True
    except Exception as e:
        print(f"❌ Error asignando ambiente a llave {key_id}: {e}")
        return False

def get_available_environments_with_class() -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    import re
    try:
        with db_connect() as conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT e.id, e.name, e.description, e.status,
                       ce.name AS clase
                FROM environments e
                LEFT JOIN class_environments ce ON ce.id = e.class_environment_id
                WHERE e.deleted_at IS NULL
                  AND e.status = 'Disponible'
                  AND e.farm_id = 1
                  AND ce.name IN ('Aula Convencional', 'Laboratorio')
                ORDER BY ce.name, e.name
            """)
            rows = cur.fetchall()
            cur.close()

            def _num_key(name):
                parts = re.split(r'(\d+)', name)
                return [int(p) if p.isdigit() else p.lower() for p in parts]

            aulas = sorted(
                [r for r in rows if r['clase'] == 'Aula Convencional'],
                key=lambda r: _num_key(r['name'])
            )
            labs = sorted(
                [r for r in rows if r['clase'] == 'Laboratorio'],
                key=lambda r: _num_key(r['name'])
            )
            return aulas, labs
    except Exception as e:
        print(f"❌ Error obteniendo ambientes con clase: {e}")
        return [], []

def get_key_data_for_environment(ambiente_id: int) -> Optional[Dict[str, Any]]:
    try:
        with db_connect() as cnx:
            cur = cnx.cursor(dictionary=True)
            cur.execute("SELECT k.id, k.status, k.label FROM environment_keys ek JOIN `keys` k ON ek.key_id = k.id WHERE ek.environment_id = %s LIMIT 1", (ambiente_id,))
            key_data = cur.fetchone()
            
            if key_data:
                cur.execute("SELECT angle_deg, id FROM wheel_slots WHERE current_key_id = %s LIMIT 1", (key_data['id'],))
                slot = cur.fetchone()
                if slot:
                    key_data['angle_deg'] = float(slot['angle_deg'])
                    key_data['slot_id'] = slot['id']
            cur.close()
            return key_data
    except Exception as e:
        print(f"❌ Error obteniendo datos de llave para ambiente {ambiente_id}: {e}")
        return None
