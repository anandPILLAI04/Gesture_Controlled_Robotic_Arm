#include <WiFi.h>
#include <ESP32Servo.h>

// ========================== ACCESS POINT CONFIG ==========================
// ESP32 creates its own WiFi network - NO MORE AP ISOLATION ISSUES!
const char* ap_ssid = "RobotArm_Gesture";    // WiFi name ESP32 will create
const char* ap_password = "12345678";         // WiFi password (min 8 chars)
WiFiServer server(8080);

// ========================== SERVO CONFIG ==========================
Servo clawServo, elbowServo, shoulderServo, chassisServo;

int clawAngle = 90;
int elbowAngle = 90;
int shoulderAngle = 90;
int chassisAngle = 90;

// Servo limits
const int CLAW_MIN = 90, CLAW_MAX = 140;
const int ELBOW_MIN = 20, ELBOW_MAX = 150;
const int SHOULDER_MIN = 60, SHOULDER_MAX = 170;
const int CHASSIS_MIN = 0, CHASSIS_MAX = 180;

// Motion tuning
const int STEP = 3;           // step size in degrees
const int STEP_DELAY = 100;   // delay between steps in ms

// ========================== SETUP ==========================
void setup() {
  Serial.begin(115200);
  delay(1000);

  // Attach servos
  clawServo.attach(18);
  elbowServo.attach(17);
  shoulderServo.attach(16);
  chassisServo.attach(5);

  // Initialize all servos to neutral position
  clawServo.write(90);
  elbowServo.write(90);
  shoulderServo.write(90);
  chassisServo.write(90);

  Serial.println("\n========================================");
  Serial.println("    ROBOTIC ARM - AP MODE");
  Serial.println("========================================");
  
  // Create WiFi Access Point (like manufacturer's code)
  Serial.println("Creating WiFi Access Point...");
  WiFi.mode(WIFI_AP);
  WiFi.softAP(ap_ssid, ap_password);
  
  IPAddress IP = WiFi.softAPIP();
  Serial.println("\n✓ WiFi AP Created!");
  Serial.print("Network Name: ");
  Serial.println(ap_ssid);
  Serial.print("Password: ");
  Serial.println(ap_password);
  Serial.print("ESP32 IP Address: ");
  Serial.println(IP);
  Serial.println("\n→ Connect your Mac to this WiFi");
  Serial.println("→ Then update gesture_control.py with IP above");
  Serial.println("========================================\n");

  server.begin();
  Serial.println("TCP server started on port 8080.");
  Serial.println("Waiting for client...\n");
}

// ========================== MAIN LOOP ==========================
void loop() {
  WiFiClient client = server.available();

  if (client) {
    Serial.println("✓ Client connected!");

    while (client.connected()) {
      if (client.available()) {
        String command = client.readStringUntil('\n');
        command.trim();

        if (command.length() > 0) {
          Serial.print("Received: ");
          Serial.println(command);
          processCommand(command);
        }
      }

      delay(10);  // reduce CPU usage while waiting
    }

    Serial.println("Client disconnected.\n");
    client.stop();
  }
}

// ========================== COMMAND HANDLER ==========================
void processCommand(String cmd) {
  if (cmd == "CLAW_INC")          updateServo(clawServo, clawAngle, CLAW_MAX, STEP);
  else if (cmd == "CLAW_DEC")     updateServo(clawServo, clawAngle, CLAW_MIN, -STEP);
  else if (cmd == "ELBOW_INC")    updateServo(elbowServo, elbowAngle, ELBOW_MAX, STEP);
  else if (cmd == "ELBOW_DEC")    updateServo(elbowServo, elbowAngle, ELBOW_MIN, -STEP);
  else if (cmd == "SHOULDER_INC") updateServo(shoulderServo, shoulderAngle, SHOULDER_MAX, STEP);
  else if (cmd == "SHOULDER_DEC") updateServo(shoulderServo, shoulderAngle, SHOULDER_MIN, -STEP);
  else if (cmd == "CHASSIS_INC")  updateServo(chassisServo, chassisAngle, CHASSIS_MAX, STEP);
  else if (cmd == "CHASSIS_DEC")  updateServo(chassisServo, chassisAngle, CHASSIS_MIN, -STEP);
  else Serial.println("Unknown command: " + cmd);
}

// ========================== SERVO UPDATE ==========================
void updateServo(Servo &servo, int &angle, int limit, int delta) {
  angle += delta;

  if (delta > 0 && angle > limit) angle = limit;
  if (delta < 0 && angle < limit) angle = limit;

  servo.write(angle);
  Serial.printf(" → New angle: %d\n", angle);
  delay(STEP_DELAY);  // <-- slow motion rate
}
