# Guía Técnica Arquitectónica Avanzada para la Defensa del Proyecto

Este documento constituye el Anexo Técnico Oficial del Sistema. Contiene la argumentación de diseño de software (Design Rationale), la sustentación de la arquitectura y la terminología de ingeniería avanzada necesaria para sustentar frente a un tribunal técnico y demostrar maestría absoluta sobre el código desarrollado.

---

## 1. Arquitectura de Software y Patrones de Diseño

El sistema no es un simple script monolítico; está construido sobre pilares de Ingeniería de Software Empresarial.

### 1.1 Diseño Orientado al Dominio (DDD - Domain-Driven Design)
La estructura del proyecto respeta los principios del DDD, evidenciado claramente en el directorio `src/domain/`.
*   **Separación de Conceptos (Separation of Concerns):** El núcleo de las reglas de negocio, como se vislumbra en `src/domain/models.py` (entidades como `Person`, `FingerprintTemplate`) y `src/domain/services.py` (`FingerprintAuthService`), **no tienen ninguna dependencia** de la interfaz gráfica (UI) ni de la base de datos (SQL). Esto significa que la lógica pura del negocio (las reglas de autenticación y enrolamiento biométrico) está aislada y es testeable de forma unitaria.
*   **Significado para el jurado:** El sistema puede migrar de PyQt5 a una interfaz web (Django/FastAPI) el día de mañana, y toda la carpeta `domain` funcionaría idéntica sin reescribir una sola línea de lógica de validación.

### 1.2 Patrón Arquitectónico de Interfaz: MVC / MVVM
Aunque nativamente PyQt5 impulsa el paradigma de Modelo-Vista-Controlador (MVC), la implementación de este proyecto escala hacia un patrón que coquetea fuertemente con **Model-View-ViewModel (MVVM)** e inyección de dependencias a nivel de GUI.
*   **Componentes:** 
    *   **Vistas:** Reposan en `src/app/gui/` y `src/interfaces/` (ej. `instructor_interface.py`, `security_interface.py`).
    *   **Controladores/ViewModels:** Se instancian administradores globales como el `ArduinoController` (ubicado en `src/core/`) que emite **Signals y Slots (Event-Driven Programming)**. En lugar de que la vista mueva el motor directamente bloqueando el hilo, la vista emite un evento al controlador, y éste, asíncronamente, ordena al hardware.
*   **Significado para el jurado:** Se evita el anti-patrón "Fat UI" o "Spaghetti Code". La interfaz gráfica es estúpida (su único trabajo es renderizar); la inteligencia delegada reside en los controladores de la capa `core/`.

---

## 2. Paradigma Funcional y Modalidades Críticas

### 2.1 Modalidad de Alta Seguridad: "Modo Kiosco" (Kiosk Mode Operation)
El sistema arranca e invoca un evento forzado de captura total de pantalla (`win.showFullScreen()` en `main_window.py`). Este no es un requerimiento estético, es un patrón de ciberseguridad para Sistemas de Punto de Servicio (POS Embedded Systems).
*   **Blindaje de Superficie de Ataque:** Al inicializarse en Modo Kiosco, el Event Loop de PyQt captura el foco ininterrumpidamente. Se previene lo que en seguridad se denomina un **"OS Breakout"** o "Sandbox Escape".
*   **Significado para el jurado:** El docente o cualquier persona malintencionada no puede minimizar el dispensador para acceder a la terminal de Windows o manipular la base de datos subyacente. El dispensador es la única ventana al universo operativo del hardware.

### 2.2 Sincronización y Resiliencia: "El Mecanismo de Bypass"
Para cumplir con arquitecturas de **Alta Disponibilidad (High Availability - HA)**, el sistema emplea una heurística de sincronización asíncrona "Local-First". 
*   **El proceso:** Cuando la capa de infraestructura (`src/infra/api/repositories.py`) detecta que el backend principal no responde (Network Ping Timeout o API Error 500), no lanza una excepción fatal ("crash"). 
*   **Fallo Tolerante (Graceful Degradation):** Automáticamente enruta el flujo hacia la **Ruta de Bypass**. Lee la base de datos integrada SQLite que funciona como caché (caché evict policy / réplica local), valida las huellas (Minutiae Templates) con los instructores ya sincronizados, y despacha las llaves si el horario local y la persona concuerdan.
*   **Significado para el jurado:** Transforma un dispositivo IoT frágil dependiente de internet en un Nodo Edge Resiliente. El dispensador opera sin latencia local, y cuando el internet vuelve, despacha una cola de consolidación de eventos al servidor.

---

## 3. Resolviendo Dependencias Cíclicas Complejas (Bootstrapping Machine)

### 3.1 El clásico problema de "El Huevo y la Gallina"
Este dilema clásico de las ciencias computacionales se manifestó en dos áreas críticas de la integración del Hardware/Software y fue resuelto magistralmente:

1.  **Dilema Biométrico (Onboarding Lifecycle):** Para que un usuario se guarde en la BD necesita su huella validada, pero para que el lector biométrico valide, necesita saber de quién es la huella.
    *   **Solución (Decoupled Pre-Enrollment):** Se implementó una separación por Fases de Identidad. El backend crea un **Esqueleto de Entidad (Shadow User)** con un `biometric_id`. El hardware no empuja el dato de la nada, sino que *consume* este ID, enrola las plantillas biométricas (Minucias), y dispara un POST hacia la API principal vinculando finalmente al esqueleto.
2.  **Dilema Cinemático del Motor (Homing de Lazo Abierto):** El motor a pasos requiere saber su posición actual para iterar coordenadas. Pero, si se desconectó repentinamente la luz y se vuelve a encender (Disaster Recovery), el motor aparece en una coordenada arbitraria sin saber *dónde* está (Hoyo Negro Cinemático).
    *   **Solución (Zero-point Machine Homing):** Al energizarse, el sistema invoca una inicialización *ciega*. Dispara órdenes al controlador del motor para moverse en reversa lentamente hasta presionar un switch de Fin de Carrera (Limit Switch). Ese instante interrumpe físicamente el circuito eléctrico y envía una señal al ArduinoController para re-establecer `angle = 0` absoluto antes de que la GUI siquiera diga "Bienvenido".

---

## 4. Vocabulario Adicional "Killer Concepts" para usar en respuesta a preguntas:

*   **Si preguntan por qué el programa no se congela cuando el motor se mueve lento:**
    *   **Respuesta:** *"Porque implementé **Multithreading Asíncrono**. Utilizo la clase `QThread` de PyQt y el módulo nativo `threading` de Python. El bucle de eventos principal (el Main Thread) solo procesa gráficos (clicks), mientras que un **Worker Thread** secundario se bloquea esperando la comunicación Serial con Arduino. Esto mantiene los FPS (Frames Per Second) de la interfaz estables y responsivos bajo carga IO (Input/Output Bound)."*
*   **Si preguntan sobre la base de datos de huellas:**
    *   **Respuesta:** *"Es crucial entender que el hardware NO almacena imágenes JPG o PNG de las huellas dactilares. Guarda **Vectores Unidimensionales (Minutiae Data)** de las crestas papilares. Por ende, la base de datos de huellas usa encriptación matemática unidireccional y cumple completamente con el reglamento de protección de datos personales ya que es imposible regenerar la imagen visual de una persona a partir de dicho array de matriz biométrica."*
