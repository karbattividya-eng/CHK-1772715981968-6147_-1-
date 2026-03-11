#include "WiFi.h"
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <HTTPClient.h>

// WiFi
const char* ssid = "Omkars device";
const char* password = "omkar@123";

// Server API
String serverName = "http://10.185.19.219:8000/api/alert/";

// Pulse Sensor
const int pulsePin = 32;
int threshold = 1885;
int sensorValue = 0;
volatile int beatCount = 0;  // use volatile for FreeRTOS
volatile bool beatDetected = false;
int pulseValue = 0; // BPM
unsigned long lastBeatTime = 0;

// MPU6050
Adafruit_MPU6050 mpu;
float ax, ay, az;
float movement;
float thresholdMove = 12.0;
bool highMovement = false;

// SOS Button
const int buttonPin = 25;
bool buttonPressed = false;

// LED
const int ledPin = 2;
bool ledState = false;

// Location
float latitude = 22.5726;
float longitude = 88.3639;

// ---------- Pulse Sensor Task ----------
void TaskPulseSensor(void * parameter) {
  unsigned long lastBPMTime = millis();
  int localBeatCount = 0;

  while (true) {
    sensorValue = analogRead(pulsePin);

    // Detect heartbeat
    if (sensorValue > threshold && !beatDetected && (millis() - lastBeatTime) > 300) {
      beatDetected = true;
      localBeatCount++;
      lastBeatTime = millis();
    }
    if (sensorValue < threshold) {
      beatDetected = false;
    }

    // Every 5 seconds calculate BPM
    if (millis() - lastBPMTime >= 5000) {
      int BPM = localBeatCount * 12; // 5 sec × 12 = 60 sec
      if (BPM < 60) BPM = 60;
      if (BPM > 130) BPM = 130;
      pulseValue = BPM;
      localBeatCount = 0;
      lastBPMTime = millis();
    }

    vTaskDelay(10 / portTICK_PERIOD_MS); // 10 ms delay
  }
}

// ---------- MPU + Button + LED Task ----------
void TaskMPUButtonLED(void * parameter) {
  unsigned long lastLEDTime = millis();

  while (true) {
    // Read MPU6050
    sensors_event_t a, g, temp;
    mpu.getEvent(&a, &g, &temp);

    ax = a.acceleration.x;
    ay = a.acceleration.y;
    az = a.acceleration.z;

    movement = sqrt(ax*ax + ay*ay + az*az);
    highMovement = movement > thresholdMove;

    // Read button
    buttonPressed = digitalRead(buttonPin) == LOW;

    // Blink LED every 200ms
    if (millis() - lastLEDTime >= 200) {
      ledState = !ledState;
      digitalWrite(ledPin, ledState);
      lastLEDTime = millis();
    }

    vTaskDelay(50 / portTICK_PERIOD_MS); // 50 ms delay
  }
}

// ---------- Server Upload Task ----------
void TaskServer(void * parameter) {
  while (true) {
    if (WiFi.status() == WL_CONNECTED) {
      HTTPClient http;
      http.begin(serverName);
      http.addHeader("Content-Type", "application/json");

      String jsonData = "{";
      jsonData += "\"device_id\":\"ESP32_03\",";
      jsonData += "\"bpm\":" + String(pulseValue) + ",";
      jsonData += "\"fall\":" + String(highMovement ? "true" : "false") + ",";
      jsonData += "\"sos\":" + String(buttonPressed ? "true" : "false") + ",";
      jsonData += "\"latitude\":" + String(latitude) + ",";
      jsonData += "\"longitude\":" + String(longitude);
      jsonData += "}";

      int httpResponseCode = http.POST(jsonData);
      
      // Print BPM and server response
      Serial.print("BPM: "); Serial.print(pulseValue);
      Serial.print(" | Server Response Code: "); Serial.println(httpResponseCode);
      Serial.println(highMovement);

      http.end();
    }

    vTaskDelay(5000 / portTICK_PERIOD_MS); // Upload every 5 seconds
  }
}
c:\Users\omkar\OneDrive\Desktop
void setup() {
  Serial.begin(115200);

  pinMode(ledPin, OUTPUT);
  pinMode(buttonPin, INPUT_PULLUP);

  Wire.begin(21, 22);

  if (!mpu.begin()) {
    Serial.println("MPU6050 connection failed!");
  } else {
    Serial.println("MPU6050 connected");
  }

  // Connect to WiFi
  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.println("Connecting to WiFi...");
  }
  Serial.println("WiFi connected");

  // Create tasks
  xTaskCreatePinnedToCore(TaskPulseSensor, "PulseTask", 2048, NULL, 2, NULL, 0);
  xTaskCreatePinnedToCore(TaskMPUButtonLED, "MPUTask", 4096, NULL, 1, NULL, 1);
  xTaskCreatePinnedToCore(TaskServer, "ServerTask", 4096, NULL, 1, NULL, 1);
}

void loop() {
  // All handled by tasks
}