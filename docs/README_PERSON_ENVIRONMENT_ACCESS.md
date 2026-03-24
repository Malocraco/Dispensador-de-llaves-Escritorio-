# 📋 FLUJO PERSON_ENVIRONMENT_ACCESS

## Descripción General

Este documento describe el flujo completo implementado para gestionar el acceso de personas a ambientes mediante la tabla `person_environment_access`. El sistema permite:

1. **Registrar personas** con huellas biométricas en la tabla `people`
2. **Crear usuarios** para cada persona en la tabla `users`
3. **Asignar roles** a través de la tabla `staff`
4. **Asignar ambientes** mediante `person_environment_access`
5. **Gestionar llaves** que marcan ambientes como ocupados o disponibles

## 🔄 Flujo de Trabajo Completo

```
people (con biometric_code) 
  → users (crear usuario)
  → staff (asignar rol: ADMINISTRADOR, SEGURIDAD, LIMPIEZA, ADMINISTRATIVO, INSTRUCTOR)
  → person_environment_access (asignar ambiente)
  → environments (marcar como ocupado/disponible)
  → keys (asignar llave del ambiente)
```

## 🚀 Inicio Rápido

### 1. Completar el flujo para personas existentes

Ejecuta el script para completar el flujo para todas las personas que ya tienen huellas registradas:

```bash
python scripts/complete_person_workflow.py
```

Este script:
- ✅ Crea usuarios para cada persona con huella
- ✅ Asigna roles en la tabla `staff`
- ✅ Crea accesos en `person_environment_access`
- ✅ Asigna ambientes según disponibilidad

### 2. Funciones Disponibles

#### Gestionar Accesos a Ambientes

```python
from src.utils.db_utils import (
    get_person_environment_access,
    create_person_environment_access,
    get_environments_by_access,
    is_user_admin
)

# Obtener ambientes asignados a una persona
person_id = 123
accesses = get_person_environment_access(person_id)

# Crear acceso de persona a ambiente
create_person_environment_access(
    person_id=123,
    environment_id=5,
    access_level='normal',  # 'normal', 'temporal', 'supervisor'
    valid_from=datetime.now(),
    valid_to=datetime.now() + timedelta(days=365)
)

# Obtener ambientes disponibles para una persona
environments = get_environments_by_access(person_id, include_unavailable=False)

# Verificar si es administrador
if is_user_admin(person_id):
    # Administrador ve todos los ambientes
    all_envs = get_environments_by_access(person_id, include_unavailable=True)
```

#### Gestionar Estado de Ambientes

```python
from src.utils.db_utils import (
    update_environment_status,
    get_environment_by_key,
    check_environment_has_active_keys
)

# Actualizar estado de ambiente
update_environment_status(environment_id=5, status='No Disponible')
update_environment_status(environment_id=5, status='Disponible')

# Obtener ambiente asociado a una llave
key_id = 10
environment_id = get_environment_by_key(key_id)

# Verificar si ambiente tiene llaves activas
has_active = check_environment_has_active_keys(environment_id)
```

#### Asignar y Devolver Llaves

```python
from src.utils.db_utils import assign_key_to_person, return_key_from_person, return_key_by_id

# Asignar llave (automáticamente marca ambiente como ocupado si es la última disponible)
assign_key_to_person(
    personal_id=123,
    key_id=10,
    observations="Asignación para clase de programación"
)

# Devolver llave (automáticamente marca ambiente como disponible si no hay más activas)
return_key_from_person(assignment_id=5, observations="Devolución normal")

# Devolver llave por ID (método alternativo)
return_key_by_id(key_id=10, observations="Devolución por ID")
```

#### Consultar Ambientes Disponibles

```python
from src.utils.utils import get_available_environments

# Para usuario normal (solo ambientes disponibles)
person_id = 123
available_envs = get_available_environments(person_id=person_id, include_unavailable=False)

# Para administrador (todos los ambientes)
admin_envs = get_available_environments(person_id=person_id, include_unavailable=True)

# Sin filtro de persona (todos los ambientes disponibles)
all_available = get_available_environments()
```

## 📊 Estructura de Datos

### Tabla `person_environment_access`

```sql
CREATE TABLE `person_environment_access` (
  `id` bigint unsigned NOT NULL AUTO_INCREMENT,
  `person_id` bigint unsigned NOT NULL,
  `environment_id` bigint unsigned NOT NULL,
  `valid_from` datetime DEFAULT NULL,
  `valid_to` datetime DEFAULT NULL,
  `access_level` enum('normal','temporal','supervisor') NOT NULL DEFAULT 'normal',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_person_env` (`person_id`,`environment_id`),
  FOREIGN KEY (`person_id`) REFERENCES `people` (`id`) ON DELETE CASCADE,
  FOREIGN KEY (`environment_id`) REFERENCES `environments` (`id`) ON DELETE CASCADE
);
```

### Estados de Ambientes

- **Disponible**: El ambiente está disponible (tiene llaves disponibles)
- **No Disponible**: El ambiente está ocupado (no hay llaves disponibles)

### Niveles de Acceso

- **normal**: Acceso estándar al ambiente
- **temporal**: Acceso temporal con fecha de expiración
- **supervisor**: Acceso de supervisor (puede ver y gestionar otros usuarios)

## 🔐 Comportamiento por Rol

### Administrador

- ✅ Ve **todos** los ambientes (disponibles y no disponibles)
- ✅ Puede ver trazabilidad completa
- ✅ Puede gestionar accesos de otras personas
- ✅ Puede ver historial completo

### Seguridad / Limpieza / Administrativo / Instructor

- ✅ Ven **solo** ambientes disponibles
- ✅ Solo ven ambientes asignados en `person_environment_access`
- ✅ No ven ambientes ocupados
- ✅ Acceso limitado a sus ambientes asignados

## 🏢 Gestión de Estados

Cuando una persona toma custodia de una llave:

1. La llave se marca como `dispensed` (o `ASIGNADA` en esquema antiguo)
2. Se verifica si el ambiente tiene más llaves disponibles
3. Si **no hay más llaves disponibles**, el ambiente se marca como **"No Disponible"**
4. Los usuarios normales ya **no verán** ese ambiente en la lista

Cuando se devuelve una llave:

1. La llave se marca como `available` (o `DISPONIBLE`)
2. Se verifica si hay más llaves activas del ambiente
3. Si **no hay más llaves activas**, el ambiente se marca como **"Disponible"**
4. Los usuarios normales **volverán a ver** ese ambiente

## 🔧 Integración con Interfaces

### SecurityInterface

```python
# Al tomar llave, el ambiente se marca automáticamente como ocupado
assign_key_to_person(person_id, key_id, "Entrega a seguridad")
```

### CleaningInterface

```python
# Al tomar llave para limpieza
assign_key_to_person(person_id, key_id, "Limpieza programada")
```

### AdministrativeInterface

```python
# Al tomar llave administrativa
assign_key_to_person(person_id, key_id, "Gestión administrativa")
```

### AdminInterface

```python
# Administrador puede ver todos los ambientes
all_environments = get_available_environments(
    person_id=admin_id, 
    include_unavailable=True
)
```

## 📝 Ejemplo Completo

```python
from src.utils.db_utils import (
    create_person_environment_access,
    assign_key_to_person,
    get_environments_by_access,
    is_user_admin
)
from datetime import datetime, timedelta

# 1. Asignar ambiente a persona
person_id = 123
environment_id = 5

create_person_environment_access(
    person_id=person_id,
    environment_id=environment_id,
    access_level='normal',
    valid_from=datetime.now(),
    valid_to=datetime.now() + timedelta(days=365)
)

# 2. Obtener llave del ambiente
from src.utils.db_utils import get_environment_by_key

# (Obtener key_id desde environment_keys)

# 3. Asignar llave (marca ambiente como ocupado si es necesario)
key_id = 10
assign_key_to_person(
    personal_id=person_id,
    key_id=key_id,
    observations="Clase de programación"
)

# 4. Consultar ambientes disponibles
if is_user_admin(person_id):
    # Admin ve todos
    environments = get_environments_by_access(person_id, include_unavailable=True)
else:
    # Usuario normal solo ve disponibles
    environments = get_environments_by_access(person_id, include_unavailable=False)
```

## ⚠️ Notas Importantes

1. **Roles**: Los roles se asignan en la tabla `staff`. Un usuario es administrador si su rol contiene "ADMIN" o es "ADMINISTRADOR".

2. **Validación de Acceso**: La función `get_environments_by_access` verifica:
   - Que exista un registro en `person_environment_access`
   - Que el acceso esté vigente (valid_to >= hoy)
   - Que el ambiente no esté eliminado (deleted_at IS NULL)

3. **Estados de Llaves**: 
   - En esquema SICEFA: `OK`, `available`, `reserved`, `dispensed`, `lost`, `maintenance`
   - En esquema antiguo: `DISPONIBLE`, `ASIGNADA`, `PERDIDA`, `MANTENIMIENTO`

4. **Ambientes Ocupados**: Se marcan automáticamente cuando se asigna la última llave disponible del ambiente.

5. **Ambientes Disponibles**: Se marcan automáticamente cuando se devuelve la última llave activa del ambiente.

## 🐛 Troubleshooting

### No veo ambientes disponibles

- Verifica que exista un registro en `person_environment_access` para la persona
- Verifica que `valid_to >= CURDATE()`
- Verifica que el ambiente esté en estado "Disponible"
- Si eres admin, usa `include_unavailable=True`

### Ambiente no se marca como ocupado

- Verifica que haya una relación en `environment_keys` entre la llave y el ambiente
- Verifica que la función `assign_key_to_person` se ejecutó correctamente
- Revisa los logs para ver si hubo errores

### Error al crear acceso

- Verifica que la persona exista en `people`
- Verifica que el ambiente exista en `environments`
- Verifica que no exista ya un acceso duplicado (hay UNIQUE constraint)

