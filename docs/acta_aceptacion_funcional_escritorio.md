# Acta de Aceptación Funcional - SICEFA Escritorio

**ID Acta:** ACT-2026-001  
**Fecha:** 15 de Febrero de 2026  
**Hora:** 18:00 - 19:00  
**Ubicación:** Sala de Juntas Virtual (Google Meet)  

---

## 1. Asistentes

| Nombre | Rol | Firma |
| :--- | :--- | :--- |
| **Ing. Juan Pérez** | Líder de Proyecto (PM) | *[Presente]* |
| **Lic. Ana Gómez** | Cliente (SICEFA Admin) | *[Presente]* |
| **Ing. Carlos Ruiz** | Líder de QA / Tester | *[Presente]* |
| **Ing. David López** | Tech Lead / Desarrollador | *[Presente]* |

## 2. Agenda
1.  Revisión del Reporte de Resultados de Pruebas (CP-2026-02-15).
2.  Demostración en vivo de funcionalidades críticas (Biometría y Arduino).
3.  Discusión de defectos abiertos (BUG-104).
4.  Decisión de Aceptación y Próximos Pasos.

## 3. Resultados Discutidos
El equipo revisó los resultados del ciclo de pruebas, destacando:
*   **Biometría y Login:** Funcionamiento correcto (100% éxito) tanto en validación positiva como negativa.
*   **Control de Hardware:** El dispensador de llaves responde correctamente a los comandos.
*   **Integración:** Se detectó un problema en la validación de horarios cuando el servidor no está disponible (**BUG-104**), lo cual representa un riesgo de seguridad medio-alto.

## 4. Decisiones
Considerando los resultados presentados y la demostración realizada:

> **DECISIÓN FINAL:** **ACEPTACIÓN CONDICIONAL**

El software cumple con el 95% de los criterios de aceptación funcionales. Se aprueba su instalación en el entorno de **Staging (Pre-Producción)** para pruebas piloto controladas con usuarios seleccionados.

**Condiciones para Pase a Producción:**
1.  Resolución verificada del defecto **BUG-104**.
2.  Validación final de sincronización de datos tras la corrección.

## 5. Acciones Pendientes

| ID | Acción | Responsable | Fecha Límite |
| :--- | :--- | :--- | :--- |
| **AP-01** | Implementar Hotfix para BUG-104 (Validación Horaria Local) | Dev Backend | 16-Feb-2026 |
| **AP-02** | Re-ejecutar caso de prueba TC-007 y actualizar evidencias | QA Team | 16-Feb-2026 |
| **AP-03** | Configurar entorno de Staging en PC de Recepción | Infraestructura | 17-Feb-2026 |

---

**Aprobación Digital:**

__________________________  
**Ing. Juan Pérez**  
Líder de Proyecto

__________________________  
**Lic. Ana Gómez**  
Cliente Aceptante
