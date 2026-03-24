# Casos de Prueba (Test Cases) - SICEFA Escritorio

**Proyecto:** SICEFA - Módulo Escritorio  
**Versión del Documento:** 1.0  
**Fecha:** 15 de Febrero de 2026  
**Autor:** Equipo de QA

---

| ID Caso | Descripción | Precondiciones | Pasos de Ejecución | Datos de Entrada | Resultado Esperado | Prioridad | Req. |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-001** | **Registro de Huella Nuevo Usuario** | Arduino conectado, Usuario creado en BD sin huella. | 1. Ir a pestaña "Registro".<br>2. Seleccionar usuario de la lista.<br>3. Clic en "Capturar Huella".<br>4. Colocar dedo en sensor 2 veces. | ID Usuario: 12345 | El sistema muestra "Huella registrada exitosamente" y actualiza el estado en la tabla. | Alta | REQ-001 |
| **TC-002** | **Dispensación de Llave (Happy Path)** | Usuario con huella, Llave disponible en Slot 1. | 1. En pestaña "Dispensar", escanear huella válida.<br>2. Seleccionar llave "Aula 101".<br>3. Confirmar acción. | Huella Válida | El motor del Slot 1 gira, libera la llave y el sistema registra "Entregada" en BD. | Crítica | REQ-005 |
| **TC-003** | **Intento de Login Huella No Registrada** | Arduino conectado. | 1. En pantalla principal, colocar dedo no registrado en el sensor. | Huella Desconocida | El sistema muestra alerta "Usuario no encontrado" y NO permite el acceso. | Alta | REQ-002 |
| **TC-004** | **Devolución de Llave** | Llave "Aula 101" prestada al usuario actual. | 1. Autenticar usuario.<br>2. Seleccionar llave prestada.<br>3. Clic en "Devolver". | N/A | El motor gira en sentido inverso (o abre compuerta), llave detectada por sensor, estado cambia a "Disponible". | Alta | REQ-006 |
| **TC-005** | **Prueba de Conexión Serial Fallida** | Arduino DESCONECTADO del puerto USB. | 1. Iniciar aplicación SICEFA Escritorio. | N/A | La aplicación muestra error "Arduino no detectado" y deshabilita controles de hardware. | Media | REQ-010 |
| **TC-006** | **Sincronización de Datos (Descarga)** | API Backend disponible. | 1. Clic en botón "Sincronizar".<br>2. Esperar proceso. | Conexión Internet | Se actualizan las tablas locales (Usuarios, Horarios) con datos nuevos del servidor. | Media | REQ-012 |
| **TC-007** | **Validación de Horario de Préstamo** | Usuario fuera de su horario asignado. | 1. Autenticar usuario.<br>2. Intentar dispensar llave de su área. | Hora actual: 23:00 | El sistema bloquea la dispensación: "Fuera de horario permitido". | Baja | REQ-008 |
| **TC-008** | **Manejo de Error Motor Atascado** | Simular fallo de sensor de fin de carrera. | 1. Iniciar dispensación.<br>2. Forzar timeout de sensor (mueble no abre). | N/A | El sistema reintenta 3 veces y luego marca error "Fallo mecánico" en log. | Media | REQ-015 |
