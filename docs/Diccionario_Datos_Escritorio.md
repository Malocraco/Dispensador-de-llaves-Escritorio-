# DICCIONARIO DE DATOS: SICEFA ESCRITORIO

## 1. Información General

| **Proyecto** | SICEFA - Sistema de Control y Dispensación Biométrica |
| :--- | :--- |
| **Módulo** | ESCRITORIO (Desktop App) |
| **Documento** | Diccionario de Datos Filtrado |
| **Fecha de Generación** | 14 de February de 2026 |
| **Total Tablas** | 18 |

---

## 2. Detalle de Tablas

A continuación se detalla la estructura de las tablas utilizadas por el sistema de escritorio.

### 2.1 Tabla: `COURSES`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **code** | INT | 11 |  |
| **start_date** | DATE | - |  |
| **end_date** | DATE | - |  |
| **start_production_date** | DATE | - |  |
| **school_end_date** | DATE | - |  |
| **status** | ENUM | 'Activo','Inactivo' | Estado actual del registro. |
| **program_id** | BIGINT | 20 | Clave foránea referenciando a program. |
| **municipality_id** | BIGINT | 20 | Clave foránea referenciando a municipality. |
| **person_id** | BIGINT | 20 | Clave foránea referenciando a person. |
| **deschooling** | ENUM | 'Presencial','Virtual' |  |
| **deleted_at** | TIMESTAMP | - | Fecha y hora de eliminación lógica (Soft Delete). |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.2 Tabla: `DISPENSERS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **name** | VARCHAR | 100 | Nombre representativo en dispensers. |
| **location_notes** | VARCHAR | 255 |  |
| **home_angle_deg** | DECIMAL | 6,3 |  |
| **max_slots** | TINYINT | - |  |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.3 Tabla: `ENVIRONMENT_INSTRUCTOR_PROGRAMS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **instructor_program_id** | BIGINT | 20 | Clave foránea referenciando a instructor_program. |
| **environment_id** | BIGINT | 20 | Clave foránea referenciando a environment. |
| **deleted_at** | TIMESTAMP | - | Fecha y hora de eliminación lógica (Soft Delete). |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.4 Tabla: `ENVIRONMENT_KEYS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **environment_id** | BIGINT | 20 | Clave foránea referenciando a environment. |
| **key_id** | BIGINT | 20 | Clave foránea referenciando a key. |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.5 Tabla: `ENVIRONMENTS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **name** | VARCHAR | 255 | Nombre representativo en environments. |
| **picture** | VARCHAR | 255 |  |
| **description** | VARCHAR | 255 | Descripción detallada. |
| **length** | VARCHAR | 255 |  |
| **latitude** | VARCHAR | 255 |  |
| **farm_id** | BIGINT | 20 | Clave foránea referenciando a farm. |
| **status** | ENUM('DISPONIBLE','NO | - | Estado actual del registro. |
| **type_environment** | VARCHAR | 255 |  |
| **class_environment_id** | BIGINT | 20 | Clave foránea referenciando a class_environment. |
| **deleted_at** | TIMESTAMP | - | Fecha y hora de eliminación lógica (Soft Delete). |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.6 Tabla: `INSTRUCTOR_PROGRAM_PEOPLE`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **instructor_program_id** | BIGINT | 20 | Clave foránea referenciando a instructor_program. |
| **person_id** | BIGINT | 20 | Clave foránea referenciando a person. |
| **deleted_at** | TIMESTAMP | - | Fecha y hora de eliminación lógica (Soft Delete). |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.7 Tabla: `INSTRUCTOR_PROGRAMS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **course_id** | BIGINT | 20 | Clave foránea referenciando a course. |
| **date** | DATE | - |  |
| **start_time** | TIME | - |  |
| **end_time** | TIME | - |  |
| **quarter_number** | ENUM | '1','2','3','4','5','6','7' |  |
| **state** | ENUM | 'Programado','Cancelado','Pendiente' |  |
| **modality** | ENUM('PRESENCIAL','MEDIOS | - |  |
| **activity_name** | VARCHAR | 20 |  |
| **activity_description** | VARCHAR | 255 |  |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.8 Tabla: `KEY_MOVEMENTS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **status** | ENUM | 'occupied','empty','blocked','SUCCESS' | Estado actual del registro. |
| **action** | ENUM | 'DISPENSE','RETURN','RETURNFORCE_RETURN','BLOCK' |  |
| **slot_id** | BIGINT | 20 | Clave foránea referenciando a slot. |
| **key_id** | BIGINT | 20 | Clave foránea referenciando a key. |
| **environment_id** | BIGINT | 20 | Clave foránea referenciando a environment. |
| **instructor_programs_id** | BIGINT | 20 | Clave foránea referenciando a instructor_programs. |
| **person_id** | BIGINT | 20 | Clave foránea referenciando a person. |
| **ts** | DATETIME | - |  |

### 2.9 Tabla: `KEYS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **label** | VARCHAR | 100 |  |
| **tag_code** | VARCHAR | 300 |  |
| **status** | ENUM | 'OK','available','reserved','dispensed','lost','maintenance','IN_USE' | Estado actual del registro. |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.10 Tabla: `PEOPLE`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **document_type** | ENUM('CÉDULA | - |  |
| **document_number** | BIGINT | 20 |  |
| **date_of_issue** | DATE | - |  |
| **first_name** | VARCHAR | 255 |  |
| **first_last_name** | VARCHAR | 255 |  |
| **second_last_name** | VARCHAR | 255 |  |
| **date_of_birth** | DATE | - |  |
| **blood_type** | ENUM('NO | - |  |
| **gender** | ENUM('NO | - |  |
| **eps_id** | BIGINT | 20 | Clave foránea referenciando a eps. |
| **marital_status** | ENUM('NO | - |  |
| **military_card** | INT | 11 |  |
| **socioeconomical_status** | ENUM('NO | - |  |
| **sisben_level** | ENUM | 'A','B','C','D' |  |
| **address** | VARCHAR | 255 |  |
| **telephone1** | BIGINT | 20 |  |
| **telephone2** | BIGINT | 20 |  |
| **telephone3** | BIGINT | 20 |  |
| **personal_email** | VARCHAR | 255 |  |
| **misena_email** | VARCHAR | 255 |  |
| **sena_email** | VARCHAR | 255 |  |
| **avatar** | VARCHAR | 255 |  |
| **biometric_code** | BLOB | - |  |
| **population_group_id** | BIGINT | 20 | Clave foránea referenciando a population_group. |
| **pension_entity_id** | BIGINT | 20 | Clave foránea referenciando a pension_entity. |
| **deleted_at** | TIMESTAMP | - | Fecha y hora de eliminación lógica (Soft Delete). |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.11 Tabla: `PERSON_ENVIRONMENT_ACCESS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **person_id** | BIGINT | 20 | Clave foránea referenciando a person. |
| **environment_id** | BIGINT | 20 | Clave foránea referenciando a environment. |
| **valid_from** | DATETIME | - |  |
| **valid_to** | DATETIME | - |  |
| **access_level** | ENUM | 'normal','temporal','supervisor' |  |

### 2.12 Tabla: `PROGRAMS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **sofia_code** | INT | 11 |  |
| **version** | TINYINT | - |  |
| **training_type** | ENUM('SIN | - |  |
| **name** | TEXT | - | Nombre representativo en programs. |
| **quarter_number** | INT | 11 |  |
| **knowledge_network_id** | BIGINT | 20 | Clave foránea referenciando a knowledge_network. |
| **program_type** | ENUM('AUXILIAR','COMPLEMENTARIA | - |  |
| **maximum_duration** | INT | 11 |  |
| **modality** | ENUM('SIN | - |  |
| **priority_bets** | ENUM('SIN | - |  |
| **fic** | ENUM | 'No','Si' |  |
| **months_lectiva** | INT | 11 |  |
| **months_productiva** | INT | 11 |  |
| **deleted_at** | TIMESTAMP | - | Fecha y hora de eliminación lógica (Soft Delete). |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.13 Tabla: `ROLE_USER`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **role_id** | BIGINT | 20 | Clave foránea referenciando a role. |
| **user_id** | BIGINT | 20 | Clave foránea referenciando a user. |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.14 Tabla: `ROLES`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **name** | VARCHAR | 255 | Nombre representativo en roles. |
| **slug** | VARCHAR | 255 |  |
| **description** | TEXT | - | Descripción detallada. |
| **description_english** | TEXT | - |  |
| **full_access** | ENUM | 'Si','No' |  |
| **app_id** | BIGINT | 20 | Clave foránea referenciando a app. |
| **deleted_at** | TIMESTAMP | - | Fecha y hora de eliminación lógica (Soft Delete). |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.15 Tabla: `USERS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **nickname** | VARCHAR | 255 |  |
| **person_id** | BIGINT | 20 | Clave foránea referenciando a person. |
| **email** | VARCHAR | 255 |  |
| **email_verified_at** | TIMESTAMP | - |  |
| **password** | VARCHAR | 255 |  |
| **remember_token** | VARCHAR | 100 |  |
| **deleted_at** | TIMESTAMP | - | Fecha y hora de eliminación lógica (Soft Delete). |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.16 Tabla: `WHEEL_SLOTS`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único del registro. |
| **dispenser_id** | BIGINT | 20 | Clave foránea referenciando a dispenser. |
| **slot_number** | INT | 11 |  |
| **status** | ENUM | 'free','ready','available','BUSY' | Estado actual del registro. |
| **angle_deg** | DECIMAL | 6,2 |  |
| **current_key_id** | BIGINT | 20 | Clave foránea referenciando a current_key. |
| **created_at** | TIMESTAMP | - | Fecha y hora de creación del registro. |
| **updated_at** | TIMESTAMP | - | Fecha y hora de última actualización. |

### 2.17 Tabla: `LOGS_ACCESO`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único. |
| **personal_id** | BIGINT | 20 | Clave foránea referenciando a person. |
| **tipo_accion** | VARCHAR | 255 | Tipo de acción realizada (e.g. login, logout). |
| **fecha_hora** | DATETIME | - | Fecha y hora del evento. |
| **exitoso** | TINYINT | 1 | Indicador de éxito (1=Si, 0=No). |
| **ip_address** | VARCHAR | 45 | Dirección IP desde donde se realizó la acción. |
| **notas** | TEXT | - | Notas adicionales o detalles del error. |
| **calidad_huella** | INT | 11 | Calidad de la lectura biométrica (si aplica). |

### 2.18 Tabla: `ASIGNACIONES_LLAVES`

| **Campo** | **Tipo de Dato** | **Tamaño** | **Descripción** |
| :--- | :--- | :--- | :--- |
| **id** | BIGINT | 20 | Identificador único. |
| **personal_id** | BIGINT | 20 | Clave foránea referenciando a person. |
| **llave_id** | BIGINT | 20 | Clave foránea referenciando a keys/llaves. |
| **fecha_asignacion** | DATETIME | - | Fecha de préstamo de la llave. |
| **fecha_devolucion** | DATETIME | - | Fecha de retorno de la llave. |
| **estado** | ENUM | 'ACTIVA','DEVUELTA' | Estado del préstamo. |
| **motivo** | TEXT | - | Motivo del préstamo o lugar de destino. |
| **notas** | TEXT | - | Notas adicionales (e.g. observaciones al devolver). |
| **created_at** | TIMESTAMP | - | Fecha de creación. |
| **updated_at** | TIMESTAMP | - | Fecha de última actualización. |


---
**Generado automáticamente por SICEFA Assistant**