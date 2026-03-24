

## Tabla: `LOGS_ACCESO` (Inferred from Code)

| Campo | Tipo de Dato | Tamaño | Descripción |
|---|---|---|---|
| id | BIGINT | 20 | Identificador único. |
| personal_id | BIGINT | 20 | Clave foránea referenciando a person. |
| tipo_accion | VARCHAR | 255 | Tipo de acción realizada (e.g. login, logout). |
| fecha_hora | DATETIME | - | Fecha y hora del evento. |
| exitoso | TINYINT | 1 | Indicador de éxito (1=Si, 0=No). |
| ip_address | VARCHAR | 45 | Dirección IP desde donde se realizó la acción. |
| notas | TEXT | - | Notas adicionales o detalles del error. |
| calidad_huella | INT | 11 | Calidad de la lectura biométrica (si aplica). |

## Tabla: `ASIGNACIONES_LLAVES` (Inferred from Code - Legacy/Fallback)

| Campo | Tipo de Dato | Tamaño | Descripción |
|---|---|---|---|
| id | BIGINT | 20 | Identificador único. |
| personal_id | BIGINT | 20 | Clave foránea referenciando a person. |
| llave_id | BIGINT | 20 | Clave foránea referenciando a keys/llaves. |
| fecha_asignacion | DATETIME | - | Fecha de préstamo de la llave. |
| fecha_devolucion | DATETIME | - | Fecha de retorno de la llave. |
| estado | ENUM | 'ACTIVA','DEVUELTA' | Estado del préstamo. |
| motivo | TEXT | - | Motivo del préstamo o lugar de destino. |
| notas | TEXT | - | Notas adicionales (e.g. observaciones al devolver). |
| created_at | TIMESTAMP | - | Fecha de creación. |
| updated_at | TIMESTAMP | - | Fecha de última actualización. |
