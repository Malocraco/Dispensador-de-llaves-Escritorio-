# Plan de Aseguramiento de Calidad (SQA) - SICEFA Escritorio

**Proyecto:** SICEFA - Módulo Escritorio (Control Biométrico y Hardware)  
**Versión:** 1.0  
**Fecha:** 15 de Febrero de 2026  

---

## 1. Introducción
El propósito de este Plan de Aseguramiento de Calidad de Software (SQA) es establecer los objetivos, procesos y estándares necesarios para garantizar que el módulo de escritorio de SICEFA cumpla con los requisitos funcionales, de fiabilidad y de seguridad esperados.

### Objetivos de Calidad
1.  **Cero Defectos Críticos** en producción: Ningún fallo que impida la dispensación de llaves o comprometa la seguridad biométrica.
2.  **Estabilidad de Hardware**: 99.9% de éxito en la comunicación con Arduino/Sensores.
3.  **Experiencia de Usuario**: Tiempo de respuesta < 2 segundos en validación biométrica.

## 2. Estándares y Procesos

### Metodología
Se sigue un enfoque **Agile / Scrum** con iteraciones de 2 semanas, integrando actividades de QA en cada sprint.

### Estándares de Código
*   **PEP 8** para todo el código Python.
*   Documentación obligatoria (docstrings) en funciones públicas.
*   Manejo de excepciones robusto para operaciones de I/O (Hardware/Red).

### Revisiones
*   **Code Reviews:** Todo Pull Request (PR) requiere aprobación de al menos 1 desarrollador senior.
*   **Análisis Estático:** Uso de herramientas automáticas (Linters) antes del commit.

## 3. Roles y Responsabilidades

| Rol | Responsabilidad SQA |
| :--- | :--- |
| **QA Manager** | Define estrategia, aprueba plan, audita cumplimiento. |
| **QA Tester** | Ejecuta pruebas manuales y automatizadas, reporta defectos. |
| **Desarrollador** | Realiza pruebas unitarias, corrige defectos, sigue estándares. |
| **Product Owner** | Valida criterios de aceptación y prioriza correcciones. |

## 4. Métricas de Calidad (KPIs)

| Métrica | Meta | Herramienta |
| :--- | :--- | :--- |
| **Densidad de Defectos** | < 0.5 defectos por KLOC | Jira / GitHub Issues |
| **Cobertura de Código** | > 80% en lógica de negocio (Core) | `coverage.py` |
| **Tasa de Reapertura** | < 10% de defectos reabiertos | Jira |
| **Eficacia de Pruebas** | > 95% defectos detectados en Staging | Dashboard QA |

## 5. Herramientas y Recursos

*   **Gestión de Defectos:** GitHub Issues / Jira.
*   **Automatización de Pruebas:** `unittest`, `PySide6.QtTest`.
*   **Análisis de Código:** `flake8`, `pylint`.
*   **Hardware de Pruebas:** Kit Arduino Nema 17, Sensor Óptico ZFM-60.

## 6. Auditorías y Revisiones
Se realizarán auditorías de calidad en los siguientes hitos:
1.  **Fin de Sprint:** Revisión de "Definition of Done" para historias de usuario.
2.  **Pre-Release:** Auditoría de configuración y seguridad antes de despliegue a Staging.
3.  **Post-Mortem:** Análisis de causa raíz para defectos críticos escapados a producción.

## 7. Gestión de Riesgos de Calidad

| Riesgo | Impacto | Mitigación |
| :--- | :--- | :--- |
| **Fallo de Sensor en Prod** | Alto (Bloqueo) | Implementar modo de "Bypass Manual" con contraseña maestra. |
| **Desincronización API** | Medio | Cache local robusta y logs de transacciones pendientes. |
| **Obsolescencia HW** | Bajo | Diseño modular para reemplazar drivers de sensores fácilmente. |

## 8. Aprobación

__________________________  
**Gerente de Proyecto**

__________________________  
**Líder de Calidad**
