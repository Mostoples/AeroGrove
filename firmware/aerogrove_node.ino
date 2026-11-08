/*
  AeroGrove AIoT Sensor Node — ESP32
  ------------------------------------------------------------
  Mengukur  : suhu & RH intake (SHT31 @0x44) dan outlet (SHT31 @0x45),
              level air tangki (sensor ultrasonik JSN-SR04T), daya surya (INA219),
              putaran kipas (tachometer), state of charge baterai (tegangan).
  Mengendali: kipas DC (PWM 25 kHz), pompa tirai air (relay), lampu warm LED (MOSFET).
  Cloud     : Firebase Realtime Database
                fleet/<uid>/latest/<DEVICE_ID>          ← telemetri terbaru (tiap 10 s)
                fleet/<uid>/history/<DEVICE_ID>/<push>  ← riwayat (tiap 60 s)
                fleet/<uid>/cmd/<DEVICE_ID>             → perintah dari AIoT Console
  Library   : Firebase ESP Client (mobizt), Adafruit SHT31, Adafruit INA219
  Board     : ESP32 Dev Module (Arduino core 3.x)
*/
#include <WiFi.h>
#include <Wire.h>
#include <Firebase_ESP_Client.h>
#include <Adafruit_SHT31.h>
#include <Adafruit_INA219.h>
#include <time.h>

// ======================= KONFIGURASI =======================
#define WIFI_SSID      "NAMA_WIFI"
#define WIFI_PASSWORD  "SANDI_WIFI"
#define API_KEY        "AIzaSyCyiNCpirJDvxl9tO_4PKyZGy0IUn3P9IA"            // web API key proyek aero-grove (publik)
#define DATABASE_URL   "https://aero-grove-default-rtdb.firebaseio.com"
#define USER_EMAIL     "email-akun-aerogrove@contoh.com"                   // akun yang sama dengan login AIoT Console
#define USER_PASSWORD  "kata-sandi-akun"
#define DEVICE_ID      "ag-halte-01"                                        // harus sama dengan ID di konsol
#define N_MODULES      12

// ======================= PIN =======================
const int PIN_FAN_PWM = 25, PIN_FAN_TACH = 34, PIN_PUMP = 26, PIN_LIGHT = 27;
const int PIN_US_TRIG = 32, PIN_US_ECHO = 33, PIN_VBAT = 35;
const float TANK_DEPTH_CM = 60.0, TANK_EMPTY_CM = 55.0, TANK_FULL_CM = 8.0;

Adafruit_SHT31 shtIn = Adafruit_SHT31(), shtOut = Adafruit_SHT31();
Adafruit_INA219 ina;
FirebaseData fbdo, stream; FirebaseAuth fauth; FirebaseConfig fcfg;
String basePath;
volatile uint32_t tachPulses = 0;
void IRAM_ATTR onTach() { tachPulses++; }

struct Cmd { String mode = "ai"; int fan = 60; bool pump = true, light = false; } cmd;

float readWaterPct() {
  digitalWrite(PIN_US_TRIG, LOW); delayMicroseconds(2);
  digitalWrite(PIN_US_TRIG, HIGH); delayMicroseconds(10); digitalWrite(PIN_US_TRIG, LOW);
  long us = pulseIn(PIN_US_ECHO, HIGH, 30000);
  float cm = us * 0.0343f / 2.0f;
  float pct = (TANK_EMPTY_CM - cm) / (TANK_EMPTY_CM - TANK_FULL_CM) * 100.0f;
  return constrain(pct, 0, 100);
}
float readSoc() {                       // baterai LiFePO4 12,8 V lewat pembagi 1:5
  float v = analogReadMilliVolts(PIN_VBAT) / 1000.0f * 5.0f;
  return constrain((v - 12.0f) / (13.4f - 12.0f) * 100.0f, 0, 100);
}
float wetBulb(float T, float RH) {      // Stull (2011)
  return T * atanf(0.151977f * sqrtf(RH + 8.313659f)) + atanf(T + RH) - atanf(RH - 1.676331f)
         + 0.00391838f * powf(RH, 1.5f) * atanf(0.023101f * RH) - 4.686035f;
}

// Kebijakan lokal (cadangan saat offline): kipas proporsional terhadap depresi bola basah
void localPolicy(float tIn, float rhIn, float soc, float water, int &fan, bool &pump, bool &light) {
  float dep = tIn - wetBulb(tIn, rhIn);
  fan = constrain((int)(20 + dep * 9), 20, 100);
  if (soc < 30) fan = min(fan, 40);
  pump = water > 8 && tIn > 26.5;
  int h = 0; struct tm t; if (getLocalTime(&t, 10)) h = t.tm_hour;
  light = (h >= 18 || h < 6) && soc > 25;
}

void applyOutputs(int fan, bool pump, bool light) {
  ledcWrite(PIN_FAN_PWM, map(fan, 0, 100, 0, 1023));
  digitalWrite(PIN_PUMP, pump ? HIGH : LOW);
  digitalWrite(PIN_LIGHT, light ? HIGH : LOW);
}

void onCmd(FirebaseStream data) {
  FirebaseJson *j = data.jsonObjectPtr(); FirebaseJsonData r;
  if (j->get(r, "mode")) cmd.mode = r.stringValue;
  if (j->get(r, "fan")) cmd.fan = r.intValue;
  if (j->get(r, "pump")) cmd.pump = r.boolValue;
  if (j->get(r, "light")) cmd.light = r.boolValue;
}
void onTimeout(bool) {}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  shtIn.begin(0x44); shtOut.begin(0x45); ina.begin();
  pinMode(PIN_PUMP, OUTPUT); pinMode(PIN_LIGHT, OUTPUT); pinMode(PIN_US_TRIG, OUTPUT); pinMode(PIN_US_ECHO, INPUT);
  pinMode(PIN_FAN_TACH, INPUT_PULLUP); attachInterrupt(PIN_FAN_TACH, onTach, FALLING);
  ledcAttach(PIN_FAN_PWM, 25000, 10);

  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) { delay(400); Serial.print('.'); }
  configTime(7 * 3600, 0, "pool.ntp.org");

  fcfg.api_key = API_KEY; fcfg.database_url = DATABASE_URL;
  fauth.user.email = USER_EMAIL; fauth.user.password = USER_PASSWORD;
  Firebase.begin(&fcfg, &fauth); Firebase.reconnectWiFi(true);
  while (fauth.token.uid == "") delay(200);
  basePath = "fleet/" + String(fauth.token.uid.c_str());
  Firebase.RTDB.beginStream(&stream, basePath + "/cmd/" + DEVICE_ID);
  Firebase.RTDB.setStreamCallback(&stream, onCmd, onTimeout);
}

uint32_t tLatest = 0, tHist = 0;
void loop() {
  if (millis() - tLatest < 10000) return;
  float dt = (millis() - tLatest) / 1000.0f; tLatest = millis();
  float tIn = shtIn.readTemperature(), rhIn = shtIn.readHumidity();
  float tOut = shtOut.readTemperature(), rhOut = shtOut.readHumidity();
  float water = readWaterPct(), soc = readSoc();
  float solarW = ina.getPower_mW() / 1000.0f;
  uint32_t pulses = tachPulses; tachPulses = 0;
  int rpm = (int)(pulses / 2.0f / dt * 60.0f);            // 2 pulsa per putaran

  int fan = cmd.fan; bool pump = cmd.pump, light = cmd.light;
  if (cmd.mode == "ai" || !Firebase.ready()) localPolicy(tIn, rhIn, soc, water, fan, pump, light);
  if (cmd.mode == "eco") fan = min(fan, 35);
  applyOutputs(fan, pump, light);
  float loadW = N_MODULES * 8.0f * powf(fan / 100.0f, 2) + (pump ? 18 : 0) + (light ? 24 : 0) + 3;

  FirebaseJson j;
  j.set("ts/.sv", "timestamp"); j.set("src", "device");
  j.set("tIn", tIn); j.set("rhIn", rhIn); j.set("tOut", tOut); j.set("rhOut", rhOut);
  j.set("fanPct", fan); j.set("rpm", rpm); j.set("pump", pump); j.set("light", light);
  j.set("water", water); j.set("solarW", solarW); j.set("loadW", loadW); j.set("soc", soc); j.set("mode", cmd.mode);
  if (Firebase.ready()) {
    Firebase.RTDB.setJSON(&fbdo, basePath + "/latest/" + DEVICE_ID, &j);
    if (millis() - tHist > 60000) { tHist = millis(); Firebase.RTDB.pushJSON(&fbdo, basePath + "/history/" + DEVICE_ID, &j); }
  }
  Serial.printf("in %.1fC %.0f%% | out %.1fC %.0f%% | fan %d%% %drpm | water %.0f%% | soc %.0f%%\n", tIn, rhIn, tOut, rhOut, fan, rpm, water, soc);
}
