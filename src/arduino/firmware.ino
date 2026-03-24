/*
 * SICEFA Dispenser Firmware v2.0
 * Integración: Protocolo SICEFA + Lógica de Motor Validada por Usuario
 * 
 * Reglas de Negocio:
 * 1. Protocolo Serial: Comandos "STATUS", "OPEN <grados>", "HOME".
 * 2. Flujo de Entrega: Ir a Grados -> Avisar PC -> Esperar 5s -> Volver a 0.
 */

const int stepPin = 2; 
const int dirPin = 3;

// --- CONFIGURACIÓN DEL MOTOR (Del código funcional del usuario) ---
const int stepsPerRev = 200;  // Pasos por vuelta (NEMA 17 estándar)
const int microsteps = 1;     // Configuración de microsteps
// Factor de conversión: Pasos por grado
const float stepsPerDegree = (stepsPerRev * microsteps) / 360.0;

// Variables de estado
String inputString = "";
boolean stringComplete = false;

void setup() {
  Serial.begin(9600);
  pinMode(stepPin, OUTPUT);
  pinMode(dirPin, OUTPUT);
  
  // Posición inicial (asumimos 0 al encender)
  digitalWrite(dirPin, LOW); 
  
  // Reserva memoria serial
  inputString.reserve(200);
}

void loop() {
  if (stringComplete) {
    processCommand(inputString);
    inputString = "";
    stringComplete = false;
  }
}

/*
 * Procesa los comandos que vienen de Python
 */
void processCommand(String command) {
  command.trim(); 

  // 1. STATUS (Handshake)
  if (command.equalsIgnoreCase("STATUS")) {
    Serial.println("OK"); 
    return;
  }
  
  // 2. OPEN (Maniobra de entrega)
  // Formato: "OPEN 40.2"
  if (command.startsWith("OPEN")) {
    int firstSpace = command.indexOf(' ');
    if (firstSpace > 0) {
      String params = command.substring(firstSpace + 1);
      float targetAngle = params.toFloat();
      
      if (targetAngle != 0) {
        // Ejecutar la maniobra completa (Ida - Espera - Vuelta)
        ejecutarManiobraEntrega(targetAngle);
      }
    }
    return;
  }
}

/*
 * Lógica Core del Motor (Basada en tu código de prueba exitoso)
 */
void ejecutarManiobraEntrega(float grados) {
  // 1. Calcular pasos necesarios totales
  long pasos = abs(grados) * stepsPerDegree;

  // --- FASE 1: IR AL GRADO ASIGNADO ---
  // Definir dirección (asumiendo positivos = HIGH, ajustar si gira al revés)
  digitalWrite(dirPin, (grados > 0) ? HIGH : LOW);
  
  // Mover
  realizarPasos(pasos);

  // --- CONFIRMACIÓN A PC (CRÍTICO) ---
  // Enviamos esto AHORA para que la app muestre "Retire su llave"
  Serial.println("Movimiento completado");

  // --- PAUSA EN EL DESTINO (Regla de negocio: 5 segundos) ---
  delay(5000); 

  // --- FASE 2: VOLVER AL PUNTO CERO ---
  // Invertir dirección
  digitalWrite(dirPin, (grados > 0) ? LOW : HIGH);
  
  // Mover de regreso la misma cantidad de pasos
  realizarPasos(pasos);
}

/*
 * Generador de pulsos (Del código funcional del usuario)
 */
void realizarPasos(long cantidad) {
  for (long i = 0; i < cantidad; i++) {
    digitalWrite(stepPin, HIGH);
    // Usamos 1000us como en tu prueba exitosa
    delayMicroseconds(1000); 
    digitalWrite(stepPin, LOW);
    delayMicroseconds(1000);
  }
}

/*
 * Lectura del Puerto Serial
 */
void serialEvent() {
  while (Serial.available()) {
    char inChar = (char)Serial.read();
    inputString += inChar;
    if (inChar == '\n') {
      stringComplete = true;
    }
  }
}
