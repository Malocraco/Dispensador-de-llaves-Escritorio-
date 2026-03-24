# Diccionario de Datos - SICEFA

## Tabla: `activities`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **productive_unit_id** | bigint unsigned NOT NULL |
| **activity_type_id** | bigint unsigned NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **period** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **status** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Activo' |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `activity_type_id` -> `activity_types`.`id`
  - `productive_unit_id` -> `productive_units`.`id`

---
## Tabla: `activity_environmental_aspect`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **activity_id** | bigint unsigned NOT NULL |
| **environmental_aspect_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `activity_id` -> `activities`.`id`
  - `environmental_aspect_id` -> `environmental_aspects`.`id`

---
## Tabla: `activity_types`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `agricultural_labors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **labor_id** | bigint unsigned NOT NULL |
| **application_method** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **objective** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `labor_id` -> `labors`.`id`

---
## Tabla: `app_productive_units`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **app_id** | bigint unsigned NOT NULL |
| **productive_unit_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `app_id` -> `apps`.`id`
  - `productive_unit_id` -> `productive_units`.`id`

---
## Tabla: `apprentice_asistencia`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **apprentice_id** | bigint unsigned NOT NULL |
| **asistencia_id** | bigint unsigned NOT NULL |
| **asistencia** | enum('si','no') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT 'no' |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `apprentice_id` -> `apprentices`.`id`
  - `asistencia_id` -> `asistencias`.`id`

---
## Tabla: `apprentices`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **course_id** | bigint unsigned NOT NULL |
| **apprentice_status** | enum('NO REGISTRA','CERTIFICADO','EN FORMACIÓN','RETIRO VOLUNTARIO','CANCELADO','TRASLADADO','APLAZADO','INDUCCIÓN','CONDICIONADO') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **guardian** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **guardian_telephone** | int unsigned DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `course_id` -> `courses`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `apps`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **url** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **color** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **icon** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description_english** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `asistencias`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **date** | date NOT NULL |
| **guardado** | tinyint(1) DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `attendance_apprentices`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **date** | date NOT NULL |
| **state** | enum('P','MF','FJ','FI') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **instructor_program_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `instructor_program_id` -> `instructor_programs`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `attendance_senaempresas`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **staff_senaempresa_id** | bigint unsigned NOT NULL |
| **start_datetime** | datetime NOT NULL |
| **end_datetime** | datetime DEFAULT NULL |
| **duration** | time DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `staff_senaempresa_id` -> `staff_senaempresas`.`id`

---
## Tabla: `attendances`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **date** | date NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **entry_time** | time DEFAULT NULL |
| **exit_time** | time DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `person_id` -> `people`.`id`

---
## Tabla: `audits`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **user_type** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **user_id** | bigint unsigned DEFAULT NULL |
| **event** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **auditable_type** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **auditable_id** | bigint unsigned NOT NULL |
| **old_values** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **new_values** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **url** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **ip_address** | varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **user_agent** | varchar(1023) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **tags** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `authorizeds`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **election_id** | bigint unsigned NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **jury_id** | bigint unsigned NOT NULL |
| **code** | int unsigned NOT NULL |
| **status** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `election_id` -> `elections`.`id`
  - `jury_id` -> `juries`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `cache`

### Columnas
| Campo | Definición |
|---|---|
| **key** | varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL |
| **value** | mediumtext COLLATE utf8mb4_unicode_ci NOT NULL |
| **expiration** | int NOT NULL |

### Restricciones
- **Primary Key**: `key`

---
## Tabla: `cache_locks`

### Columnas
| Campo | Definición |
|---|---|
| **key** | varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL |
| **owner** | varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL |
| **expiration** | int NOT NULL |

### Restricciones
- **Primary Key**: `key`

---
## Tabla: `candidates`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **election_id** | bigint unsigned NOT NULL |
| **number** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **avatar** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `election_id` -> `elections`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `cash_counts`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **productive_unit_warehouse_id** | bigint unsigned NOT NULL |
| **opening_date** | datetime NOT NULL |
| **initial_balance** | int NOT NULL |
| **final_balance** | int DEFAULT NULL |
| **closing_date** | datetime DEFAULT NULL |
| **total_sales** | int DEFAULT NULL |
| **state** | enum('Abierta','Cerrada') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Abierta' |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `person_id` -> `people`.`id`
  - `productive_unit_warehouse_id` -> `productive_unit_warehouses`.`id`

---
## Tabla: `categories`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **kind_of_property** | enum('Devolutivo','Bodega') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `class_environment_competencies`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **class_environment_id** | bigint unsigned NOT NULL |
| **competencie_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `class_environment_id` -> `class_environments`.`id`
  - `competencie_id` -> `competencies`.`id`

---
## Tabla: `class_environments`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `climaticdata`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **date_time** | datetime NOT NULL |
| **temperature** | decimal(8,2) NOT NULL |
| **precipitation** | decimal(8,2) NOT NULL |
| **relative_humidity** | decimal(8,2) NOT NULL |
| **solar_radiation** | decimal(8,2) NOT NULL |
| **winds_peed** | decimal(8,2) NOT NULL |
| **winds_direction** | decimal(8,2) NOT NULL |
| **unit** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `person_id` -> `people`.`id`

---
## Tabla: `competencie_professions`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **competencie_id** | bigint unsigned NOT NULL |
| **profession_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `competencie_id` -> `competencies`.`id`
  - `profession_id` -> `professions`.`id`

---
## Tabla: `competencies`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **program_id** | bigint unsigned NOT NULL |
| **name** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **hour** | int NOT NULL |
| **type** | enum('Técnico','Transversal','Bilingüismo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **code** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `program_id` -> `programs`.`id`

---
## Tabla: `consumables`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **labor_id** | bigint unsigned NOT NULL |
| **inventory_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **price** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `inventory_id` -> `inventories`.`id`
  - `labor_id` -> `labors`.`id`

---
## Tabla: `contractor_types`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `contractors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **supervisor_id** | bigint unsigned NOT NULL |
| **contract_number** | int NOT NULL |
| **contract_year** | year NOT NULL |
| **contract_start_date** | date NOT NULL |
| **contract_end_date** | date NOT NULL |
| **total_contract_value** | int NOT NULL |
| **contractor_type_id** | bigint unsigned NOT NULL |
| **contract_object** | longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **contract_obligations** | longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **amount_hours** | int NOT NULL |
| **assigment_value** | int NOT NULL |
| **sesion** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **sesion_date** | date DEFAULT NULL |
| **employee_type_id** | bigint unsigned NOT NULL |
| **SIIF_code** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **insurer_entity_id** | bigint unsigned NOT NULL |
| **policy_number** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **policy_issue_date** | date NOT NULL |
| **policy_approval_date** | date NOT NULL |
| **policy_effective_date** | date NOT NULL |
| **policy_expiration_date** | date NOT NULL |
| **risk_type** | enum('I','II','III','IV','V') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **state** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `contractor_type_id` -> `contractor_types`.`id`
  - `employee_type_id` -> `employee_types`.`id`
  - `insurer_entity_id` -> `insurer_entities`.`id`
  - `person_id` -> `people`.`id`
  - `supervisor_id` -> `people`.`id`

---
## Tabla: `coordinates`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **length** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **latitude** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **environment_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `environment_id` -> `environments`.`id`

---
## Tabla: `countries`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `course_senaempresa`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **course_id** | bigint unsigned NOT NULL |
| **senaempresa_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `course_id` -> `courses`.`id`
  - `senaempresa_id` -> `senaempresas`.`id`

---
## Tabla: `course_training_projects`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **course_id** | bigint unsigned NOT NULL |
| **training_project_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `course_id` -> `courses`.`id`
  - `training_project_id` -> `training_projects`.`id`

---
## Tabla: `course_vacancy`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **course_id** | bigint unsigned NOT NULL |
| **vacancy_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `course_id` -> `courses`.`id`
  - `vacancy_id` -> `vacancies`.`id`

---
## Tabla: `courses`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **code** | int unsigned NOT NULL |
| **start_date** | date NOT NULL |
| **end_date** | date NOT NULL |
| **start_production_date** | date DEFAULT NULL |
| **school_end_date** | date DEFAULT NULL |
| **status** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Activo' |
| **program_id** | bigint unsigned NOT NULL |
| **municipality_id** | bigint unsigned NOT NULL DEFAULT '4796' |
| **person_id** | bigint unsigned NOT NULL DEFAULT '6754' |
| **deschooling** | enum('Presencial','Virtual') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT 'Presencial' |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `municipality_id` -> `municipalities`.`id`
  - `person_id` -> `people`.`id`
  - `program_id` -> `programs`.`id`

---
## Tabla: `crop_environments`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **crop_id** | bigint unsigned NOT NULL |
| **environment_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `crop_id` -> `crops`.`id`
  - `environment_id` -> `environments`.`id`

---
## Tabla: `crop_labors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **crop_id** | bigint unsigned NOT NULL |
| **labor_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `crop_id` -> `crops`.`id`
  - `labor_id` -> `labors`.`id`

---
## Tabla: `crops`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **sown_area** | int NOT NULL |
| **seed_time** | date NOT NULL |
| **density** | int NOT NULL |
| **variety_id** | bigint unsigned NOT NULL |
| **finish_date** | date DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `variety_id` -> `varieties`.`id`

---
## Tabla: `data`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `departments`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **country_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `country_id` -> `countries`.`id`

---
## Tabla: `detail_movements`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **movement_id** | bigint unsigned NOT NULL |
| **inventorie_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **worth** | int NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `inventorie_id` -> `inventories`.`id`
  - `movement_id` -> `movements`.`id`

---
## Tabla: `dispensers`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(100) NOT NULL |
| **location_notes** | varchar(255) DEFAULT NULL |
| **home_angle_deg** | decimal(6,3) NOT NULL DEFAULT '0.000' |
| **max_slots** | tinyint unsigned NOT NULL DEFAULT '20' |
| **created_at** | timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP |
| **updated_at** | timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `e_p_s`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `electeds`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **candidate_id** | bigint unsigned NOT NULL |
| **election_id** | bigint unsigned NOT NULL |
| **status** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **votes** | int unsigned NOT NULL |
| **job** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **email** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **telephone** | int unsigned DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `candidate_id` -> `candidates`.`id`
  - `election_id` -> `elections`.`id`

---
## Tabla: `elections`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **start_date** | datetime NOT NULL |
| **end_date** | datetime NOT NULL |
| **status** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `elements`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **measurement_unit_id** | bigint unsigned NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **kind_of_purchase_id** | bigint unsigned NOT NULL |
| **category_id** | bigint unsigned NOT NULL |
| **price** | int DEFAULT NULL |
| **UNSPSC_code** | int unsigned DEFAULT NULL |
| **image** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **slug** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `category_id` -> `categories`.`id`
  - `kind_of_purchase_id` -> `kind_of_purchases`.`id`
  - `measurement_unit_id` -> `measurement_units`.`id`

---
## Tabla: `employee_types`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **price** | int DEFAULT '0' |
| **year** | int unsigned DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `employees`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **contract_number** | int NOT NULL |
| **contract_date** | date NOT NULL |
| **professional_card_number** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **professional_card_issue_date** | date NOT NULL |
| **employee_type_id** | bigint unsigned NOT NULL |
| **position_id** | bigint unsigned NOT NULL |
| **risk_type** | enum('I','II','III','IV','V') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **state** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `employee_type_id` -> `employee_types`.`id`
  - `person_id` -> `people`.`id`
  - `position_id` -> `positions`.`id`

---
## Tabla: `environment_instructor_programs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **instructor_program_id** | bigint unsigned NOT NULL |
| **environment_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `environment_id` -> `environments`.`id`
  - `instructor_program_id` -> `instructor_programs`.`id`

---
## Tabla: `environment_keys`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **environment_id** | bigint unsigned DEFAULT NULL |
| **key_id** | bigint DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `environment_id` -> `environments`.`id`
  - `key_id` -> `keys`.`id`

---
## Tabla: `environment_productive_units`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **environment_id** | bigint unsigned NOT NULL |
| **productive_unit_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `environment_id` -> `environments`.`id`
  - `productive_unit_id` -> `productive_units`.`id`

---
## Tabla: `environmental_aspect_labors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **environmental_aspect_id** | bigint unsigned NOT NULL |
| **labor_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **price** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `environmental_aspect_id` -> `environmental_aspects`.`id`
  - `labor_id` -> `labors`.`id`

---
## Tabla: `environmental_aspects`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **resource_id** | bigint unsigned NOT NULL |
| **measurement_unit_id** | bigint unsigned NOT NULL |
| **aspect_type** | enum('Consumo','Residuo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **conversion_factor** | double(8,3) NOT NULL |
| **personal** | tinyint(1) NOT NULL |
| **state** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `measurement_unit_id` -> `measurement_units`.`id`
  - `resource_id` -> `resources`.`id`

---
## Tabla: `environments`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **picture** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **description** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **length** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **latitude** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **farm_id** | bigint unsigned NOT NULL |
| **status** | enum('Disponible','No Disponible') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **type_environment** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **class_environment_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `class_environment_id` -> `class_environments`.`id`
  - `farm_id` -> `farms`.`id`

---
## Tabla: `equipments`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **labor_id** | bigint unsigned NOT NULL |
| **inventory_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **price** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `inventory_id` -> `inventories`.`id`
  - `labor_id` -> `labors`.`id`

---
## Tabla: `evaluative_judgments`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **course_id** | bigint unsigned NOT NULL |
| **learning_outcome_id** | bigint unsigned NOT NULL |
| **state** | enum('Aprobado','Pendiente','No Aprobado') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `course_id` -> `courses`.`id`
  - `learning_outcome_id` -> `learning_outcomes`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `event_attendances`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **event_id** | bigint unsigned NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **date** | date NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `event_id` -> `events`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `events`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **start_date** | datetime NOT NULL |
| **end_date** | datetime NOT NULL |
| **state** | enum('Disponible','No disponible') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `executors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **labor_id** | bigint unsigned NOT NULL |
| **employee_type_id** | bigint unsigned NOT NULL |
| **amount** | int unsigned NOT NULL DEFAULT '0' |
| **price** | int NOT NULL DEFAULT '0' |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `employee_type_id` -> `employee_types`.`id`
  - `labor_id` -> `labors`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `external_activities`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `failed_jobs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **uuid** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **connection** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **queue** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **payload** | longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **exception** | longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **failed_at** | timestamp NOT NULL DEFAULT CURRENT_TIMESTAMP |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `family_person_footprints`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **carbon_print** | decimal(8,2) NOT NULL |
| **mes** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **anio** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `person_id` -> `people`.`id`

---
## Tabla: `farms`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **area** | double(8,2) NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **municipality_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `municipality_id` -> `municipalities`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `file_senaempresas`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **postulate_id** | bigint unsigned NOT NULL |
| **vacancy_id** | bigint unsigned NOT NULL |
| **cv_score** | int unsigned DEFAULT NULL |
| **personalities_score** | int unsigned DEFAULT NULL |
| **interview_admin** | int unsigned DEFAULT NULL |
| **interview_psychologo** | int unsigned DEFAULT NULL |
| **proposal_score** | int unsigned DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `postulate_id` -> `postulates`.`id`
  - `vacancy_id` -> `vacancies`.`id`

---
## Tabla: `formulations`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **element_id** | bigint unsigned NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **productive_unit_id** | bigint unsigned NOT NULL |
| **proccess** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **amount** | int NOT NULL |
| **date** | date NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `element_id` -> `elements`.`id`
  - `person_id` -> `people`.`id`
  - `productive_unit_id` -> `productive_units`.`id`

---
## Tabla: `functions`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **grade** | enum('1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `holidays`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **date** | date NOT NULL |
| **issue** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `huellas`

### Columnas
| Campo | Definición |
|---|---|
| **id** | int NOT NULL AUTO_INCREMENT |
| **nombre** | varchar(255) COLLATE utf8mb3_spanish_ci NOT NULL |
| **huella** | longblob NOT NULL |
| **fecha_registro** | timestamp NULL DEFAULT CURRENT_TIMESTAMP |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `ingredients`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **element_id** | bigint unsigned NOT NULL |
| **formulation_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `element_id` -> `elements`.`id`
  - `formulation_id` -> `formulations`.`id`

---
## Tabla: `instructor_program_novelties`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **instructor_program_id** | bigint unsigned NOT NULL |
| **date** | date NOT NULL |
| **activity** | enum('Formación','Atención medios tecnológicos','Investigación','Permiso','Compromiso Institucional') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **observation** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `instructor_program_id` -> `instructor_programs`.`id`

---
## Tabla: `instructor_program_outcomes`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **instructor_program_id** | bigint unsigned NOT NULL |
| **learning_outcome_id** | bigint unsigned NOT NULL |
| **hour** | int NOT NULL |
| **state** | enum('Pendiente','Evaluado') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Pendiente' |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `instructor_program_id` -> `instructor_programs`.`id`
  - `learning_outcome_id` -> `learning_outcomes`.`id`

---
## Tabla: `instructor_program_people`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **instructor_program_id** | bigint unsigned NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `instructor_program_id` -> `instructor_programs`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `instructor_programs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **course_id** | bigint unsigned NOT NULL |
| **date** | date NOT NULL |
| **start_time** | time NOT NULL |
| **end_time** | time NOT NULL |
| **quarter_number** | enum('1','2','3','4','5','6','7') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **state** | enum('Programado','Cancelado','Pendiente') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **modality** | enum('Presencial','Medios Tecnologicos','Complementaria','Virtual') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **activity_name** | varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **activity_description** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `course_id` -> `courses`.`id`

---
## Tabla: `insurer_entities`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `inventories`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **productive_unit_warehouse_id** | bigint unsigned NOT NULL |
| **element_id** | bigint unsigned NOT NULL |
| **destination** | enum('Producción','Formación') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **price** | int NOT NULL |
| **amount** | int NOT NULL |
| **stock** | int NOT NULL |
| **production_date** | date DEFAULT NULL |
| **lot_number** | int DEFAULT NULL |
| **expiration_date** | date DEFAULT NULL |
| **state** | enum('Disponible','No disponible') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Disponible' |
| **mark** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **inventory_code** | int unsigned DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `element_id` -> `elements`.`id`
  - `person_id` -> `people`.`id`
  - `productive_unit_warehouse_id` -> `productive_unit_warehouses`.`id`

---
## Tabla: `job_batches`

### Columnas
| Campo | Definición |
|---|---|
| **id** | varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL |
| **name** | varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL |
| **total_jobs** | int NOT NULL |
| **pending_jobs** | int NOT NULL |
| **failed_jobs** | int NOT NULL |
| **failed_job_ids** | longtext COLLATE utf8mb4_unicode_ci NOT NULL |
| **options** | mediumtext COLLATE utf8mb4_unicode_ci |
| **cancelled_at** | int DEFAULT NULL |
| **created_at** | int NOT NULL |
| **finished_at** | int DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `jobs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **queue** | varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL |
| **payload** | longtext COLLATE utf8mb4_unicode_ci NOT NULL |
| **attempts** | tinyint unsigned NOT NULL |
| **reserved_at** | int unsigned DEFAULT NULL |
| **available_at** | int unsigned NOT NULL |
| **created_at** | int unsigned NOT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `juries`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **election_id** | bigint unsigned NOT NULL |
| **password** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `election_id` -> `elections`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `key_movements`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint NOT NULL AUTO_INCREMENT |
| **status** | enum('occupied','empty','blocked','SUCCESS') CHARACTER SET utf8mb3 COLLATE utf8mb3_spanish_ci NOT NULL |
| **action** | enum('DISPENSE','RETURN','RETURNFORCE_RETURN','BLOCK') CHARACTER SET utf8mb3 COLLATE utf8mb3_spanish_ci NOT NULL |
| **slot_id** | bigint unsigned DEFAULT NULL |
| **key_id** | bigint DEFAULT NULL |
| **environment_id** | bigint unsigned DEFAULT NULL |
| **instructor_programs_id** | bigint unsigned DEFAULT NULL |
| **person_id** | bigint unsigned DEFAULT NULL |
| **ts** | datetime DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `person_id` -> `people`.`id`
  - `environment_id` -> `environments`.`id`
  - `slot_id` -> `wheel_slots`.`id`
  - `instructor_programs_id` -> `instructor_programs`.`id`
  - `key_id` -> `keys`.`id`

---
## Tabla: `keys`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint NOT NULL AUTO_INCREMENT |
| **label** | varchar(100) CHARACTER SET utf8mb3 COLLATE utf8mb3_spanish_ci DEFAULT NULL |
| **tag_code** | varchar(300) COLLATE utf8mb3_spanish_ci DEFAULT NULL |
| **status** | enum('OK','available','reserved','dispensed','lost','maintenance','IN_USE') CHARACTER SET utf8mb3 COLLATE utf8mb3_spanish_ci NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `kind_of_purchases`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `kind_of_purchoses`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `knowledge_networks`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **network_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `network_id` -> `networks`.`id`

---
## Tabla: `labors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **activity_id** | bigint unsigned NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **planning_date** | datetime NOT NULL |
| **execution_date** | datetime NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **price** | int DEFAULT '0' |
| **status** | enum('Programado','Realizado','Cancelado','Aprobado') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **observations** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **destination** | enum('Producción','Formación') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `activity_id` -> `activities`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `learning_outcome_people`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **learning_outcome_id** | bigint unsigned NOT NULL |
| **priority** | int unsigned NOT NULL DEFAULT '1' |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `learning_outcome_id` -> `learning_outcomes`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `learning_outcomes`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **competencie_id** | bigint unsigned NOT NULL |
| **name** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **hour** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `competencie_id` -> `competencies`.`id`

---
## Tabla: `lines`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `loans`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **apprentice_id** | bigint unsigned NOT NULL |
| **inventory_id** | bigint unsigned NOT NULL |
| **start_datetime** | datetime NOT NULL |
| **end_datetime** | datetime DEFAULT NULL |
| **state** | enum('Prestado','Devuelto') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `apprentice_id` -> `apprentices`.`id`
  - `inventory_id` -> `inventories`.`id`

---
## Tabla: `measurement_units`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **abbreviation** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **minimum_unit_measure** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **conversion_factor** | double(8,2) NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `metadata`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **data_id** | bigint unsigned NOT NULL |
| **abbreviation** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **unit_measure** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `data_id` -> `data`.`id`

---
## Tabla: `migrations`

### Columnas
| Campo | Definición |
|---|---|
| **id** | int unsigned NOT NULL AUTO_INCREMENT |
| **migration** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **batch** | int NOT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `movement_details`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **movement_id** | bigint unsigned NOT NULL |
| **inventory_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **price** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `inventory_id` -> `inventories`.`id`
  - `movement_id` -> `movements`.`id`

---
## Tabla: `movement_responsibilities`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **movement_id** | bigint unsigned NOT NULL |
| **role** | enum('AUTORIZA','CLIENTE','CUENTADANTE','ENTREGA','RECIBE','REGISTRO','VENDEDOR','VIGILANTE ENTRADA','VIGILANTE SALIDA') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **date** | datetime NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `movement_id` -> `movements`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `movement_types`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **consecutive** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `movements`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **registration_date** | datetime NOT NULL |
| **return_date** | datetime DEFAULT NULL |
| **movement_type_id** | bigint unsigned NOT NULL |
| **voucher_number** | int NOT NULL |
| **price** | int NOT NULL |
| **observation** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **state** | enum('Anulado','Aprobado','Devuelto','Solicitado') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `movement_type_id` -> `movement_types`.`id`

---
## Tabla: `municipalities`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **department_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `department_id` -> `departments`.`id`

---
## Tabla: `municipality_events`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **municipality_id** | bigint unsigned NOT NULL |
| **event_type** | enum('Expedición de identificación','Nacimiento','Residencia') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `municipality_id` -> `municipalities`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `networks`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **line_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `line_id` -> `lines`.`id`

---
## Tabla: `pages`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **content** | mediumtext CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **environment_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `environment_id` -> `environments`.`id`

---
## Tabla: `password_resets`

### Columnas
| Campo | Definición |
|---|---|
| **email** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **token** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |

---
## Tabla: `pension_entities`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `people`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **document_type** | enum('Cédula de ciudadanía','Tarjeta de identidad','Cédula de extranjería','Pasaporte','Documento nacional de identidad','Registro civil') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **document_number** | bigint unsigned NOT NULL |
| **date_of_issue** | date DEFAULT NULL |
| **first_name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **first_last_name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **second_last_name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **date_of_birth** | date DEFAULT NULL |
| **blood_type** | enum('No registra','O+','O-','A+','A-','B+','B-','AB+','AB-') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **gender** | enum('No registra','Masculino','Femenino') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **eps_id** | bigint unsigned NOT NULL |
| **marital_status** | enum('No registra','Soltero(a)','Casado(a)','Separado(a)','Unión libre') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **military_card** | int unsigned DEFAULT NULL |
| **socioeconomical_status** | enum('No registra','1','2','3','4','5','6') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **sisben_level** | enum('A','B','C','D') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **address** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **telephone1** | bigint unsigned DEFAULT NULL |
| **telephone2** | bigint unsigned DEFAULT NULL |
| **telephone3** | bigint unsigned DEFAULT NULL |
| **personal_email** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **misena_email** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **sena_email** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **avatar** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **biometric_code** | blob |
| **population_group_id** | bigint unsigned NOT NULL |
| **pension_entity_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `eps_id` -> `e_p_s`.`id`
  - `pension_entity_id` -> `pension_entities`.`id`
  - `population_group_id` -> `population_groups`.`id`

---
## Tabla: `permission_role`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **permission_id** | bigint unsigned NOT NULL |
| **role_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `permission_id` -> `permissions`.`id`
  - `role_id` -> `roles`.`id`

---
## Tabla: `permissions`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **slug** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **description_english** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **app_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `app_id` -> `apps`.`id`

---
## Tabla: `person_environment_access`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **environment_id** | bigint unsigned NOT NULL |
| **valid_from** | datetime DEFAULT NULL |
| **valid_to** | datetime DEFAULT NULL |
| **access_level** | enum('normal','temporal','supervisor') COLLATE utf8mb3_spanish_ci NOT NULL DEFAULT 'normal' |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `environment_id` -> `environments`.`id`
  - `person_id` -> `people`.`id`

---
## Tabla: `person_environmental_aspects`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **environmental_aspect_id** | bigint unsigned NOT NULL |
| **family_person_footprint_id** | bigint unsigned NOT NULL |
| **consumption_value** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `environmental_aspect_id` -> `environmental_aspects`.`id`
  - `family_person_footprint_id` -> `family_person_footprints`.`id`

---
## Tabla: `person_pqrs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **date_time** | datetime NOT NULL |
| **type** | enum('Funcionario','Apoyo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **pqrs_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `person_id` -> `people`.`id`
  - `pqrs_id` -> `pqrs`.`id`

---
## Tabla: `person_professions`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **profession_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `person_id` -> `people`.`id`
  - `profession_id` -> `professions`.`id`

---
## Tabla: `personal_access_tokens`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **tokenable_type** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **tokenable_id** | bigint unsigned NOT NULL |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **token** | varchar(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **abilities** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **last_used_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `population_groups`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `position_companies`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **state** | enum('activo','inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `positions`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **professional_denomination** | enum('Asesor','Asistencial','Directivo','Instructor','Profesional','Técnico') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **grade** | enum('1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `postulates`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **apprentice_id** | bigint unsigned NOT NULL |
| **vacancy_id** | bigint unsigned NOT NULL |
| **state** | enum('Seleccionado','No Seleccionado','Inscrito') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **cv** | blob NOT NULL |
| **personalities** | blob NOT NULL |
| **proposal** | blob NOT NULL |
| **employment_certificate** | blob NOT NULL |
| **score_total** | int unsigned DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `apprentice_id` -> `apprentices`.`id`
  - `vacancy_id` -> `vacancies`.`id`

---
## Tabla: `pqrs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **type_pqrs_id** | bigint unsigned NOT NULL |
| **filing_number** | bigint unsigned NOT NULL |
| **filing_date** | date NOT NULL |
| **nis** | bigint unsigned NOT NULL |
| **end_date** | date NOT NULL |
| **issue** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **state** | enum('ARCHIVADO','EN PROCESO','PROXIMA A VENCER','RESPUESTA GENERADA','RESPUESTA PARCIAL') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'EN PROCESO' |
| **answer** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **filed_response** | bigint DEFAULT NULL |
| **response_date** | date DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `type_pqrs_id` -> `type_pqrs`.`id`

---
## Tabla: `producers`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `productions`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **labor_id** | bigint unsigned NOT NULL |
| **element_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **expiration_date** | date NOT NULL |
| **lot_number** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `element_id` -> `elements`.`id`
  - `labor_id` -> `labors`.`id`

---
## Tabla: `productive_unit_role`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **productive_unit_id** | bigint unsigned NOT NULL |
| **role_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `productive_unit_id` -> `productive_units`.`id`
  - `role_id` -> `roles`.`id`

---
## Tabla: `productive_unit_warehouses`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **productive_unit_id** | bigint unsigned NOT NULL |
| **warehouse_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `productive_unit_id` -> `productive_units`.`id`
  - `warehouse_id` -> `warehouses`.`id`

---
## Tabla: `productive_units`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **icon** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **sector_id** | bigint unsigned NOT NULL |
| **farm_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `farm_id` -> `farms`.`id`
  - `person_id` -> `people`.`id`
  - `sector_id` -> `sectors`.`id`

---
## Tabla: `professions`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **level** | enum('Técnico','Tecnólogo','Profesion','Especialidad','Maestria','Doctorado') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `program_request_dates`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **program_request_id** | bigint unsigned NOT NULL |
| **date** | date NOT NULL |
| **start_time** | time NOT NULL |
| **end_time** | time NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `program_request_id` -> `program_requests`.`id`

---
## Tabla: `program_request_documents`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **program_request_id** | bigint unsigned NOT NULL |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **path** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `program_request_id` -> `program_requests`.`id`

---
## Tabla: `program_requests`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **person_id** | bigint unsigned NOT NULL |
| **program_id** | bigint unsigned NOT NULL |
| **special_program_id** | bigint unsigned NOT NULL |
| **municipality_id** | bigint unsigned NOT NULL |
| **hours** | int NOT NULL |
| **start_date** | date NOT NULL |
| **end_date** | date DEFAULT NULL |
| **quotas** | int NOT NULL |
| **address** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **observation** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **empresa** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **applicant** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **email** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **telephone** | bigint DEFAULT NULL |
| **date_characterization** | date DEFAULT NULL |
| **code_empresa** | int DEFAULT NULL |
| **code_course** | int DEFAULT NULL |
| **date_inscription** | date DEFAULT NULL |
| **state** | enum('Confirmado','Pendiente','Cancelado','Modificado') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `municipality_id` -> `municipalities`.`id`
  - `person_id` -> `people`.`id`
  - `program_id` -> `programs`.`id`
  - `special_program_id` -> `special_programs`.`id`

---
## Tabla: `programs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **sofia_code** | int unsigned NOT NULL |
| **version** | tinyint DEFAULT NULL |
| **training_type** | enum('Sin especificar','Complementaria','Titulada') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT 'Sin especificar' |
| **name** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **quarter_number** | int DEFAULT '0' |
| **knowledge_network_id** | bigint unsigned DEFAULT '1' |
| **program_type** | enum('Auxiliar','Complementaria virtual','Curso especial','Especialización tecnologica','Operario','Profundización técnica','Técnico','Tecnólogo','Sin especificar') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **maximum_duration** | int NOT NULL DEFAULT '0' |
| **modality** | enum('Sin especificar','A Distancia','A Distancia/Presencial','Presencial','Virtual','Virtual/Presencial') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Sin especificar' |
| **priority_bets** | enum('Sin especificar','Apuesta del sector','CampeSENA','Economia popular','Fortalecimiento en programas TIC','Transición energetica') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'Sin especificar' |
| **fic** | enum('No','Si') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'No' |
| **months_lectiva** | int NOT NULL DEFAULT '0' |
| **months_productiva** | int NOT NULL DEFAULT '0' |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `knowledge_network_id` -> `knowledge_networks`.`id`

---
## Tabla: `quarterlies`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **training_project_id** | bigint unsigned NOT NULL |
| **learning_outcome_id** | bigint unsigned NOT NULL |
| **quarter_number** | int NOT NULL |
| **hour** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `learning_outcome_id` -> `learning_outcomes`.`id`
  - `training_project_id` -> `training_projects`.`id`

---
## Tabla: `quarters`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **start_date** | date NOT NULL |
| **end_date** | date NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `resources`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `responsibilities`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **activity_id** | bigint unsigned NOT NULL |
| **role_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `activity_id` -> `activities`.`id`
  - `role_id` -> `roles`.`id`

---
## Tabla: `responsibilities__movements`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **people_id** | bigint unsigned NOT NULL |
| **movement_id** | bigint unsigned NOT NULL |
| **rol** | enum('vendedor','comprador','saliente','entrega','recibe','autoriza','cuentadante','vigilanciaSalida','vigilanciaEntrada') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **date** | datetime NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `movement_id` -> `movements`.`id`
  - `people_id` -> `people`.`id`

---
## Tabla: `role_user`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **role_id** | bigint unsigned NOT NULL |
| **user_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `role_id` -> `roles`.`id`
  - `user_id` -> `users`.`id`

---
## Tabla: `roles`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **slug** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **description_english** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **full_access** | enum('Si','No') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'No' |
| **app_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `app_id` -> `apps`.`id`

---
## Tabla: `sectors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `senaempresas`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **quarter_id** | bigint unsigned NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `quarter_id` -> `quarters`.`id`

---
## Tabla: `sensors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **location** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **status** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `sessions`

### Columnas
| Campo | Definición |
|---|---|
| **id** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **user_id** | bigint unsigned DEFAULT NULL |
| **ip_address** | varchar(45) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **user_agent** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci |
| **payload** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **last_activity** | int NOT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `special_programs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `species`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **lifecycle** | enum('Transitorio','Permanente') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **productive_unit_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `productive_unit_id` -> `productive_units`.`id`

---
## Tabla: `staff_senaempresas`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **position_company_id** | bigint unsigned NOT NULL |
| **apprentice_id** | bigint unsigned NOT NULL |
| **senaempresa_id** | bigint unsigned NOT NULL |
| **image** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **duration_total** | time DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `apprentice_id` -> `apprentices`.`id`
  - `position_company_id` -> `position_companies`.`id`
  - `senaempresa_id` -> `senaempresas`.`id`

---
## Tabla: `studies`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **producer_id** | bigint unsigned NOT NULL |
| **monitoring** | year NOT NULL |
| **village_id** | bigint unsigned NOT NULL |
| **typology** | enum('Hibrido','Clon','Hibrido - Clon') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **altitud** | int NOT NULL |
| **pH** | double(7,3) DEFAULT NULL |
| **Ar** | double(7,3) DEFAULT NULL |
| **Arc** | double(7,3) DEFAULT NULL |
| **Lim** | double(7,3) DEFAULT NULL |
| **CE** | double(7,3) DEFAULT NULL |
| **COT** | double(7,3) DEFAULT NULL |
| **MO** | double(7,3) DEFAULT NULL |
| **N** | double(7,3) DEFAULT NULL |
| **P** | double(7,3) DEFAULT NULL |
| **Na** | double(7,3) DEFAULT NULL |
| **K** | double(7,3) DEFAULT NULL |
| **Ca** | double(7,3) DEFAULT NULL |
| **Mg** | double(7,3) DEFAULT NULL |
| **Mn** | double(7,3) DEFAULT NULL |
| **Fe** | double(7,3) DEFAULT NULL |
| **Zn** | double(7,3) DEFAULT NULL |
| **Cu** | double(7,3) DEFAULT NULL |
| **CIC** | double(7,3) DEFAULT NULL |
| **B** | double(7,3) DEFAULT NULL |
| **S** | double(7,3) DEFAULT NULL |
| **Cd** | double(7,3) DEFAULT NULL |
| **Het** | double(7,3) DEFAULT NULL |
| **Hon** | double(7,3) DEFAULT NULL |
| **Bac** | double(7,3) DEFAULT NULL |
| **For** | double(7,3) DEFAULT NULL |
| **Lum** | double(7,3) DEFAULT NULL |
| **Isop** | double(7,3) DEFAULT NULL |
| **Cole** | double(7,3) DEFAULT NULL |
| **Car** | double(7,3) DEFAULT NULL |
| **IPyE** | double(7,3) DEFAULT NULL |
| **IE** | double(7,3) DEFAULT NULL |
| **IP** | double(7,3) DEFAULT NULL |
| **PPC** | double(7,3) DEFAULT NULL |
| **PC** | double(7,3) DEFAULT NULL |
| **Pre** | double(7,3) DEFAULT NULL |
| **Tem** | double(7,3) DEFAULT NULL |
| **Rad** | double(7,3) DEFAULT NULL |
| **DPV** | double(7,3) DEFAULT NULL |
| **ET0** | double(7,3) DEFAULT NULL |
| **ETc** | double(7,3) DEFAULT NULL |
| **EPE** | double(7,3) DEFAULT NULL |
| **SHP** | double(7,3) DEFAULT NULL |
| **UC** | double(7,3) DEFAULT NULL |
| **CFT** | double(7,3) DEFAULT NULL |
| **EPL** | double(7,3) DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `producer_id` -> `producers`.`id`
  - `village_id` -> `villages`.`id`

---
## Tabla: `temp_appretices`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **tipo** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **documento** | int unsigned DEFAULT NULL |
| **nombre** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **apellidos** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **celular** | int unsigned DEFAULT NULL |
| **correo** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **estado** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **programa** | int NOT NULL |
| **ficha** | int NOT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `tools`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **labor_id** | bigint unsigned NOT NULL |
| **inventory_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **price** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `inventory_id` -> `inventories`.`id`
  - `labor_id` -> `labors`.`id`

---
## Tabla: `training_materials`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **training_project_id** | bigint unsigned NOT NULL |
| **element_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `element_id` -> `elements`.`id`
  - `training_project_id` -> `training_projects`.`id`

---
## Tabla: `training_projects`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **code** | int NOT NULL |
| **execution_time** | int NOT NULL |
| **objective** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `type_of_contractors`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `type_pqrs`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`

---
## Tabla: `users`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **nickname** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **person_id** | bigint unsigned NOT NULL |
| **email** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **email_verified_at** | timestamp NULL DEFAULT NULL |
| **password** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **remember_token** | varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `person_id` -> `people`.`id`

---
## Tabla: `utensils`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **element_id** | bigint unsigned NOT NULL |
| **formulation_id** | bigint unsigned NOT NULL |
| **amount** | int NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `element_id` -> `elements`.`id`
  - `formulation_id` -> `formulations`.`id`

---
## Tabla: `vacancies`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **image** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description_general** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **requirement** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **senaempresa_id** | bigint unsigned NOT NULL |
| **position_company_id** | bigint unsigned NOT NULL |
| **start_datetime** | datetime NOT NULL |
| **end_datetime** | datetime NOT NULL |
| **state** | enum('Disponible','No Disponible') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `position_company_id` -> `position_companies`.`id`
  - `senaempresa_id` -> `senaempresas`.`id`

---
## Tabla: `variables`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **sensor_id** | bigint unsigned NOT NULL |
| **variable** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **unit** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **status** | enum('Activo','Inactivo') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `sensor_id` -> `sensors`.`id`

---
## Tabla: `varieties`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **specie_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `specie_id` -> `species`.`id`

---
## Tabla: `villages`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **municipality_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `municipality_id` -> `municipalities`.`id`

---
## Tabla: `votes`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **candidate_id** | bigint unsigned NOT NULL |
| **election_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `candidate_id` -> `candidates`.`id`
  - `election_id` -> `elections`.`id`

---
## Tabla: `vw_current_instructor_environments`

### Columnas
| Campo | Definición |
|---|---|
| **person_id** | BIGINT(20) UNSIGNED NOT NULL |
| **first_name** | VARCHAR(255) NOT NULL COLLATE 'utf8mb4_unicode_ci' |
| **first_last_name** | VARCHAR(255) NOT NULL COLLATE 'utf8mb4_unicode_ci' |
| **instructor_program_id** | BIGINT(20) UNSIGNED NOT NULL |
| **date** | DATE NOT NULL |
| **start_time** | TIME NOT NULL |
| **end_time** | TIME NOT NULL |
| **environment_id** | BIGINT(20) UNSIGNED NOT NULL |
| **environment_name** | VARCHAR(255) NOT NULL COLLATE 'utf8mb4_unicode_ci' |

---
## Tabla: `warehouse_movements`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **productive_unit_warehouse_id** | bigint unsigned NOT NULL |
| **movement_id** | bigint unsigned NOT NULL |
| **role** | enum('Entrega','Recibe') CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `movement_id` -> `movements`.`id`
  - `productive_unit_warehouse_id` -> `productive_unit_warehouses`.`id`

---
## Tabla: `warehouses`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **name** | varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **description** | text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL |
| **app_id** | bigint unsigned NOT NULL |
| **deleted_at** | timestamp NULL DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `app_id` -> `apps`.`id`

---
## Tabla: `wheel_slots`

### Columnas
| Campo | Definición |
|---|---|
| **id** | bigint unsigned NOT NULL AUTO_INCREMENT |
| **dispenser_id** | bigint unsigned DEFAULT NULL |
| **slot_number** | int DEFAULT NULL |
| **status** | enum('free','ready','available','BUSY') CHARACTER SET utf8mb3 COLLATE utf8mb3_spanish_ci NOT NULL |
| **angle_deg** | decimal(6,2) NOT NULL |
| **current_key_id** | bigint DEFAULT NULL |
| **created_at** | timestamp NULL DEFAULT NULL |
| **updated_at** | timestamp NULL DEFAULT NULL |

### Restricciones
- **Primary Key**: `id`
- **Foreign Keys**:
  - `dispenser_id` -> `dispensers`.`id`
  - `current_key_id` -> `keys`.`id`

---
