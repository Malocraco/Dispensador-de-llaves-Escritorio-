# Plan de Pruebas de Software (Test Plan) - SICEFA Escritorio

**Proyecto:** Sistema de Control de Acceso y Dispensación de Llaves (SICEFA) - Módulo Escritorio  
**Versión del Documento:** 1.0  
**Fecha:** 15 de Febrero de 2026  
**Autor:** Equipo de QA / Desarrollo

---

## 1. Introducción

### 1.1 Propósito
El propósito de este Plan de Pruebas es definir la estrategia, alcance, recursos y cronograma para las actividades de prueba del módulo de escritorio de SICEFA. Este documento servirá como guía para asegurar que el software cumpla con los requisitos funcionales de control de acceso biométrico, comunicación con hardware (Arduino/Nema17) y sincronización con el backend central.

### 1.2 Objetivos de las Pruebas
*   Verificar la correcta autenticación de usuarios mediante huella dactilar.
*   Validar la comunicación serial fiable entre la aplicación de escritorio y el controlador Arduino.
*   Asegurar la integridad de datos entre la base de datos local y la API remota.
*   Confirmar la usabilidad y estabilidad de la interfaz gráfica (GUI).
*   Identificar y reportar defectos para su corrección antes del despliegue en producción.

### 1.3 Referencias
*   Documento de Requisitos de Software (SRS) de SICEFA.
*   Especificación de Diseño Técnico (Diagramas de Clases, Diagramas de Secuencia).
*   Diccionario de Datos (Diccionario_Datos_Escritorio.md).
*   Manual de Usuario SICEFA Escritorio.

---

## 2. Alcance (Scope)

### 2.1 Elementos a Probar (In Scope)
Se probarán los siguientes módulos y funcionalidades del sistema de escritorio ubicado en `c:\laragon\www\sicefa\Modules\ESCRITORIO`:

1.  **Módulo de Autenticación Biométrica**:
    *   Registro de huellas (interfaz `fingerprint_registration_interface.py`).
    *   Login/Verificación de usuarios.
    *   Manejo de errores de lectura del sensor.

2.  **Módulo de Control de Hardware (Arduino)**:
    *   Comunicación Serial (envío de comandos de movimiento).
    *   Control de Motores Nema 17 (dispensación y devolución).
    *   Lectura de sensores/finales de carrera (confirmación de entrega).

3.  **Módulo de Sincronización y Datos**:
    *   Consumo de API REST (Client API `src\infra\api\client.py`).
    *   Persistencia en Base de Datos Local (SQLite/MySQL local).
    *   Sincronización offline/online.

4.  **Interfaz de Usuario (GUI)**:
    *   Navegación entre ventanas (`main_window.py`).
    *   Visualización de tablas y estados.
    *   Alertas y notificaciones al usuario.

### 2.2 Elementos que NO se Probarán (Out of Scope)
*   **Pruebas de carga (Stress Testing)** masivas del servidor backend (fuera del alcance del cliente de escritorio, salvo respuesta a latencia).
*   **Seguridad profunda del servidor API** (responsabilidad del equipo backend Web).
*   **Hardware físico defectuoso**: Se asume que los componentes electrónicos (motores, sensores) funcionan correctamente; las pruebas se centran en el *software* que los controla.

---

## 3. Enfoque de Pruebas (Strategy)

### 3.1 Tipos de Pruebas
1.  **Pruebas Unitarias (Unit Testing)**:
    *   Verificación de lógica de negocio aislada (ej. cálculos de fechas, parsers de respuestas de API).
    *   Herramienta: `pytest` o `unittest`.

2.  **Pruebas de Integración (Integration Testing)**:
    *   **Software-Hardware**: Verificar que el envío de un comando "Girar" desde Python realmente envíe la cadena correcta por el puerto Serial.
    *   **Frontend-Backend**: Verificar que los datos ingresados en la GUI se guarden correctamente en la DB local.

3.  **Pruebas de Sistema (System Testing)**:
    *   Flujos completos de extremo a extremo (E2E): Login -> Seleccionar Llave -> Dispensar -> Confirmar Retiro.

4.  **Pruebas de Regresión**:
    *   Re-ejecución de pruebas críticas tras cada corrección de bugs o nueva funcionalidad.

### 3.2 Niveles de Prueba
*   **Nivel Unitario**: Desarrolladores.
*   **Nivel de Sistema**: QA / Testers.
*   **Nivel de Aceptación (UAT)**: Usuario Final / Cliente en entorno controlado.

### 3.3 Técnicas
*   **Caja Negra (Black Box)**: Pruebas funcionales sobre la GUI sin mirar el código.
*   **Caja Blanca (White Box)**: Pruebas de rutas críticas en el código Python y Arduino (ej. manejo de excepciones en `try-except` blocks).

---

## 4. Criterios de Entrada y Salida

### 4.1 Criterios de Entrada (Start Criteria)
*   El código fuente está versionado y disponible en el entorno de pruebas.
*   La base de datos de pruebas está inicializada con datos semilla (usuarios, roles, llaves).
*   El hardware de prueba (Arduino + Mockup de Dispensador) está conectado y configurado.
*   Documento de Casos de Prueba aprobado.

### 4.2 Criterios de Salida (Exit Criteria)
*   100% de los Casos de Prueba Críticos ejecutados y aprobados.
*   95% de los Casos de Prueba Totales aprobados.
*   0 Defectos de Severidad "Crítica" o "Alta" abiertos.
*   Informe de Pruebas final firmado por el responsable de QA.

### 4.3 Criterios de Suspensión y Reanudación
*   **Suspensión**: Si se detecta un fallo bloqueante (ej. la aplicación no inicia o el login falla sistemáticamente), se detienen las pruebas hasta que desarrollo entregue un *hotfix*.
*   **Reanudación**: Una vez corregido el fallo bloqueante y verificada la corrección (Smoke Test).

---

## 5. Recursos

### 5.1 Equipo de Pruebas (Roles)
| Rol | Responsabilidad |
| :--- | :--- |
| **Gerente de QA** | Definir estrategia, aprobar plan y recursos. Monitorizar avance. |
| **Ingeniero de Pruebas (Tester)** | Diseñar casos de prueba, ejecutar pruebas manuales, reportar bugs en JIRA/Trello. |
| **Ing. de Automatización** | Crear scripts para pruebas de API y unitarias (`tests/`). |
| **Desarrollador** | Soporte técnico para configuración de hardware y resolución de bugs. |

### 5.2 Herramientas
*   **Gestión de Pruebas y Defectos**: JIRA / Trello / GitHub Issues.
*   **Automatización/Unitarias**: Python `unittest`, `pytest`.
*   **Simulación de Hardware**: Monitor Serie (Arduino IDE), Scripts Python de mock serial.
*   **Pruebas de API**: Postman o Insomnia.
*   **Control de Versiones**: Git.

### 5.3 Entornos
*   **Entorno de Desarrollo**: Máquina local del desarrollador con simuladores.
*   **Entorno de QA (Staging)**: Réplica del puesto de trabajo real con hardware conectado (SICEFA Module físico) y base de datos de prueba.
*   **Entorno de Producción**: Entorno final donde se desplegará.

---

## 6. Cronograma (Tentativo)

| Fase | Actividad | Fecha Inicio | Fecha Fin | Responsable |
| :--- | :--- | :--- | :--- | :--- |
| **Planificación** | Diseño del Plan de Pruebas (este documento) | 15/02/2026 | 16/02/2026 | QA Lead |
| **Diseño** | Creación de Casos de Prueba y Datos de Prueba | 16/02/2026 | 18/02/2026 | Tester |
| **Configuración** | Preparación de entorno Hardware/Software | 18/02/2026 | 19/02/2026 | Dev + Tester |
| **Ejecución #1** | Ejecución de ciclo de pruebas funcionales | 20/02/2026 | 25/02/2026 | Tester |
| **Corrección** | Resolución de defectos encontrados | 25/02/2026 | 28/02/2026 | Dev Team |
| **Ejecución #2** | Re-testing y Regresión | 01/03/2026 | 03/03/2026 | Tester |
| **Cierre** | Informe Final y Aprobación | 04/03/2026 | 05/03/2026 | QA Lead |

---

## 7. Riesgos y Mitigaciones

| Riesgo / Problema Potencial | Probabilidad | Impacto | Estrategia de Mitigación |
| :--- | :--- | :--- | :--- |
| Retraso en la entrega de componentes de Hardware (Arduino/Motores) | Media | Alto | Utilizar simuladores de puerto serie por software para avanzar en pruebas lógicas. |
| Inestabilidad de la conexión a Internet para pruebas de API | Alta | Medio | Enfocar pruebas en el modo "Offline" y sincronización posterior. |
| Fallos en el lector biométrico (driver/hardware) | Media | Alto | Tener un lector de respaldo y validar drivers en Windows previamente. |
| Cambios en los requisitos de negocio a última hora | Media | Medio | Congelar requisitos al inicio de la fase de ejecución. Gestionar cambios vía Control de Cambios. |

---

## 8. Entregables

1.  **Plan de Pruebas (Actual)**: Estrategia general.
2.  **Especificación de Casos de Prueba**: Documento detallado con pasos a reproducir, datos de entrada y resultados esperados (Excel o herramienta de gestión).
3.  **Scripts de Prueba Automatizados**: Código fuente de los tests unitarios y de integración.
4.  **Reportes de Defectos (Bug Reports)**: Tickets individuales por cada fallo encontrado.
5.  **Informe de Resumen de Pruebas**: Documento final con métricas (tasa de éxito, defectos por severidad) y recomendación de lanzamiento (Go/No-Go).

---

## 9. Aprobaciones

Este documento ha sido revisado y aprobado por:

| Nombre | Rol | Firma / Fecha |
| :--- | :--- | :--- |
| ______________________ | Gestor de Proyecto | __________________ |
| ______________________ | Líder de Desarrollo| __________________ |
| ______________________ | Líder de QA / Pruebas | __________________ |
