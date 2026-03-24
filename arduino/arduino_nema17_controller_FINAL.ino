/*
 * SICEFA Dispenser Firmware v2.0 + RFID + Servo
 * Integración: Protocolo SICEFA + Motor NEMA 17 + Servo Puerta + RFID RC522
 * 
 * Reglas de Negocio:
 * 1. Protocolo Serial: Comandos "STATUS", "OPEN <grados>", "HOME".
 * 2. Flujo de Entrega: Ir a Grados -> Abrir Servo -> Avisar PC -> Esperar 5s -> Cerrar Servo -> Volver a 0.
 * 3. RFID: Lectura constante y envío de "TAG:XX:XX..."
 * 
 * Conexiones:
 * RC522: SDA(SS): 53, SCK: 52, MOSI: 51, MISO: 50, RST: 7
 * Servo SG90: Pin 5
 */

#include <SPI.h>
#include <MFRC522.h>
#include <Servo.h>

const int stepPin = 2; 
const int dirPin = 3;
const int endstopPin = 9;
const int servoPin = 31;

// --- CONFIGURACIÓN RFID ---
#define SS_PIN 53
#define RST_PIN 7
MFRC522 mfrc522(SS_PIN, RST_PIN);

// --- CONFIGURACIÓN SERVO ---
Servo puertaServo;

// --- CONFIGURACIÓN DEL MOTOR ---
const int stepsPerRev = 200;  // Pasos por vuelta (NEMA 17 estándar)
const int microsteps = 1;     // Configuración de microsteps
// Factor de conversión: Pasos por grado
const float stepsPerDegree = (stepsPerRev * microsteps) / 360.0;

// Variables de estado
String inputString = "";
boolean stringComplete = false;

void setup() {
  Serial.begin(9600); // 9600 como en tu código original
  pinMode(stepPin, OUTPUT);
  pinMode(dirPin, OUTPUT);
  pinMode(endstopPin, INPUT_PULLUP); // Configurar pin 9 como endstop
  
  // Posición inicial (asumimos 0 al encender)
  digitalWrite(dirPin, LOW); 
  
  // Reserva memoria serial
  inputString.reserve(200);

  // --- INICIO SERVO ---
  puertaServo.attach(servoPin);
  puertaServo.write(0); // Asegurar puerta cerrada al inicio
  delay(500); // Darle tiempo al servo para llegar a 0

  // --- INICIO RFID ---
  SPI.begin();
  mfrc522.PCD_Init();
  Serial.println("ARDUINO_READY_RFID");

  // --- CALIBRACIÓN INICIAL ---
  // Apenas enciende, buscar el home girando positivamente
  calibrarHome();
}

void loop() {
  // 1. Procesar Comandos Seriales
  if (stringComplete) {
    processCommand(inputString);
    inputString = "";
    stringComplete = false;
  }

  // 2. Chequear RFID (Si no estamos en medio de una maniobra bloqueante)
  checkRFID();
}

/*
 * Lógica RFID
 */
void checkRFID() {
  // Revisar si hay nuevas tarjetas
  if (!mfrc522.PICC_IsNewCardPresent()) return;
  if (!mfrc522.PICC_ReadCardSerial()) return;
  
  // Construir UID String
  String tagID = "";
  for (byte i = 0; i < mfrc522.uid.size; i++) {
    if (mfrc522.uid.uidByte[i] < 0x10) tagID += "0";
    tagID += String(mfrc522.uid.uidByte[i], HEX);
    if (i < mfrc522.uid.size - 1) tagID += ":";
  }
  tagID.toUpperCase();
  
  // Enviar al PC
  Serial.print("TAG:");
  Serial.println(tagID);
  
  // Detener lectura de la tarjeta actual
  mfrc522.PICC_HaltA();
  mfrc522.PCD_StopCrypto1();
  
  delay(500); // Pequeña pausa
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

  // 2. Comando HOME manual desde PC
  if (command.equalsIgnoreCase("HOME")) {
    calibrarHome();
    return;
  }

  // 2.5 Comando interactivo de PC para finalizar entrega y cerrar
  if (command.equalsIgnoreCase("CLOSE_AND_HOME")) {
    // Cierra la compuerta de vuelta a 0 grados
    puertaServo.write(0);  
    delay(500);            

    // Homing
    calibrarHome();
    
    Serial.println("STATUS: Calibracion Cero Exitosa. Posado en Home.");
    return;
  }
  
  // 3. OPEN (Maniobra de entrega interactiva)
  // Formato: "OPEN 40.2"
  if (command.startsWith("OPEN ")) {
    int firstSpace = command.indexOf(' ');
    if (firstSpace > 0) {
      String params = command.substring(firstSpace + 1);
      float targetAngle = params.toFloat();
      
      if (targetAngle != 0) {
        // Ejecutar la maniobra de ida (Abre puerta y espera al PC)
        ejecutarManiobraEntrega(targetAngle);
      }
    }
    return;
  }

  // 4. OPEN_AUTO (Maniobra de devolución automática de 5s)
  // Formato: "OPEN_AUTO 40.2"
  if (command.startsWith("OPEN_AUTO ")) {
    int firstSpace = command.indexOf(' ');
    if (firstSpace > 0) {
      String params = command.substring(firstSpace + 1);
      float targetAngle = params.toFloat();
      
      if (targetAngle != 0) {
        // Ejecutar la maniobra de devolución (abre, 5s y cierra automático)
        ejecutarManiobraDevolucion(targetAngle);
      }
    }
    return;
  }
}

void ejecutarManiobraEntrega(float grados) {
  // 1. Calcular pasos necesarios totales (siempre gira al mismo lado)
  long pasos = abs(grados) * stepsPerDegree;

  // --- FASE 1: IR AL GRADO ASIGNADO ---
  digitalWrite(dirPin, HIGH); 
  
  // Mover los grados exactos para despachar la llave
  realizarPasos(pasos);

  // --- FASE 2: ABRIR PUERTA (SERVO) ---
  puertaServo.write(90);  // Abre la compuerta 90 grados
  delay(500);             // Pequeña pausa para que el servo termine el movimiento mecánico

  // --- CONFIRMACIÓN A PC (CRÍTICO) ---
  // Enviamos esto AHORA para que la app muestre el SweetAlert de confirmación
  Serial.println("Movimiento completado");
  
  // El Arduino ahora se queda quieto aquí con la puerta abierta.
  // Será responsabilidad de Python mandarle "CLOSE_AND_HOME" tras la alerta.
}

void ejecutarManiobraDevolucion(float grados) {
  // 1. Calcular pasos necesarios totales (siempre gira al mismo lado)
  long pasos = abs(grados) * stepsPerDegree;

  // --- FASE 1: IR AL GRADO ASIGNADO ---
  digitalWrite(dirPin, HIGH); 
  realizarPasos(pasos);

  // --- FASE 2: ABRIR PUERTA (SERVO) ---
  puertaServo.write(90);
  delay(500);

  // --- CONFIRMACIÓN TEMPRANA A PC MIENTRAS ESPERAMOS ---
  Serial.println("Movimiento completado");

  // --- FASE 3: ESPERA DE 5 SEGUNDOS (Devolución automática) ---
  delay(5000); 
  
  // --- FASE 4: CERRAR PUERTA (SERVO) ---
  puertaServo.write(0);  
  delay(500);            

  // --- FASE 5: VUELTA A CERO (HOMING) ---
  calibrarHome();
  
  Serial.println("STATUS: Calibracion Cero Exitosa. Posado en Home.");
}

/*
 * Generador de pulsos de movimiento
 */
void realizarPasos(long cantidad) {
  for (long i = 0; i < cantidad; i++) {
    digitalWrite(stepPin, HIGH);
    // 15 milisegundos reales de espera. Una vuelta de 200 pasos tomará 6 segundos completos.
    delay(15); 
    digitalWrite(stepPin, LOW);
    delay(15);

    // Damos un margen de 200 pasos (~18 grados) al arrancar para salir del endstop
    // Si después de 200 pasos choca de nuevo con el endstop, se detiene por seguridad
    if (i > 200) {
      if (digitalRead(endstopPin) == LOW) { // Cambia LOW por HIGH si tu modulo funciona al reves
        Serial.println("STATUS: Paro de Emergencia en movimiento regular");
        break;
      }
    }
  }
}

/*
 * Calibración de Cero Absoluto
 * Gira continuamente hasta tocar el sensor
 */
void calibrarHome() {
  Serial.println("STATUS: Calibrando origen...");
  
  digitalWrite(dirPin, HIGH); 
  
  // ESTADO DEFINITIVO: El pin 9 es INPUT_PULLUP, por lo que siempre lee HIGH si el cable está suelto.
  // Gira siempre hasta que el sensor conecte físicamente el pin 9 con GND (LOW).
  while (digitalRead(endstopPin) == HIGH) {
    digitalWrite(stepPin, HIGH);
    delay(15); // Modo ultra lento y de alta fuerza para la calibración
    digitalWrite(stepPin, LOW);
    delay(15);

    serialEvent();
    if (stringComplete) {
      inputString.trim();
      if (inputString.equalsIgnoreCase("STATUS")) {
        Serial.println("OK");
      }
      inputString = "";
      stringComplete = false;
    }
  }
  
  // Pequeño paso extra para quedar firmemente posado en el cero
  for(int j=0; j<10; j++){
    digitalWrite(stepPin, HIGH); delayMicroseconds(1000);
    digitalWrite(stepPin, LOW); delayMicroseconds(1000);
  }
  
  Serial.println("STATUS: Calibracion Cero Exitosa. Posado en Home.");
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
