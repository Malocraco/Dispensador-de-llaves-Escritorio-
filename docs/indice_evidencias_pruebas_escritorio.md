# Índice de Evidencias de Pruebas - SICEFA Escritorio

**Proyecto:** SICEFA - Módulo Escritorio  
**Versión del Documento:** 1.0  
**Fecha:** 15 de Febrero de 2026  
**Autor:** Equipo de QA

---

## 1. Introducción
Este documento sirve como índice maestro para localizar las evidencias de ejecución de las pruebas (capturas de pantalla, logs y reportes) correspondientes al ciclo de pruebas **CP-2026-02-15**.

## 2. Estructura de Directorios
Las evidencias se encuentran organizadas en la carpeta de red/repositorio bajo la siguiente estructura:

```
/Evidencias_Pruebas_SICEFA_Escritorio/
│
├── /TC-001_Registro_Huella/
│   ├── TC-001_Paso3_PantallaRegistro.png
│   ├── TC-001_Paso4_CapturaExitosa.png
│   └── TC-001_Log_Consola.txt
│
├── /TC-003_Dispensacion_Llave/
│   ├── TC-003_Paso1_LoginCorrecto.png
│   ├── TC-003_Paso3_Confirmacion.png
│   └── TC-003_Video_MotorGiro.mp4
│
└── /Reportes_Automatizados/
    ├── Reporte_PyTest_20260215.html
    └── Reporte_Cobertura.xml
```

## 3. Matriz de Rastreo de Evidencias

A continuación se listan las pruebas ejecutadas y la ubicación de sus evidencias.

| ID Caso | Descripción | Estado | Capturas Clave (Screenshots) | Logs / Archivos | Fecha Ejecución | Tester |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-001** | Registro de Huella Nuevo Usuario | **PASSED** | `TC-001_Paso4_CapturaExitosa.png` | `fprint_driver.log` | 15/02/2026 10:00 | Juan Perez |
| **TC-002** | Login con Huella No Registrada | **PASSED** | `TC-002_Paso1_AlertaAccesoDenegado.png` | `auth_security.log` | 15/02/2026 10:15 | Juan Perez |
| **TC-003** | Dispensación de Llave (Happy Path) | **PASSED** | `TC-003_Paso3_Confirmacion.png` | `arduino_serial.log` | 15/02/2026 10:30 | Ana Gomez |
| **TC-004** | Devolución de Llave | **PASSED** | `TC-004_Paso3_MensajeDevolucion.png` | `arduino_serial.log` | 15/02/2026 10:45 | Ana Gomez |
| **TC-005** | Arduino Desconectado | **PASSED** | `TC-005_Paso1_ErrorConexion.png` | `system_error.log` | 15/02/2026 11:00 | Juan Perez |
| **TC-006** | Sincronización de Datos | **PASSED** | `TC-006_Paso2_BarraProgreso.png` | `api_client_sync.log` | 15/02/2026 11:15 | Juan Perez |
| **TC-007** | Validación de Horario | **FAILED** | `TC-007_Error_PermitidoFueraHorario.png` | `policy_check.log` | 15/02/2026 11:30 | Ana Gomez |

## 4. Notas Adicionales
*   **TC-007 (Fallo)**: El sistema permitió dispensar la llave a las 23:00 hrs, cuando debería haber bloqueado. Se ha abierto el ticket **BUG-104** en Jira.
*   Los logs completos del sistema se adjuntan en el archivo `Full_System_Log_20260215.zip`.

---
**Firma de Revisión:** __________________________ (Líder QA)
