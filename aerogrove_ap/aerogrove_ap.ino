// AeroGrove - dinding pendingin evaporatif (ESP NodeMCU-32S 40-pin)
// 1 modul: 4 kipas (MOSFET #1), 2 pompa peristaltik (MOSFET #2), 2 mist maker (relay), 1 bak air, LED strip.
// WiFi Access Point "AEROGROVE" + dashboard web lokal (captive portal).
// Pin, ambang suhu, kalibrasi pompa, baterai: lihat config.h. Semua non-blocking (millis).
//
// Library (Library Manager): Adafruit SHT31 (+BusIO), Adafruit NeoPixel.
// WebServer, DNSServer, ESPmDNS, WiFi, Preferences bawaan core ESP32 (3.x). Board: "ESP32 Dev Module".

#include <WiFi.h>
#include <WebServer.h>
#include <DNSServer.h>
#include <ESPmDNS.h>
#include <Wire.h>
#include <cJSON.h>
#include "config.h"
#include "cloud.h"
#include "relay.h"
#include "battery.h"
#include "loads.h"
#include "sensors.h"
#include "leds.h"
#include "webui.h" 
static WebServer server(80);
static DNSServer dns;

// ---------------------------------------------------------------- status kendali
enum Mode : uint8_t { MODE_AUTO = 0, MODE_MANUAL = 1 };
static Mode mode = MODE_AUTO;

// perintah manual (dari web / Serial)
static int      manFan      = 0;                 // % untuk keempat kipas
static float    manPump     = 0;                 // duty PWM mentah %, untuk kedua pompa peristaltik
static bool     manRelay[RELAY_COUNT] = { false, false };   // mist 1, mist 2
static uint8_t  manRGB[3]   = { 255, 160, 60 };
static bool     manLedOn    = true;
static uint8_t  manFx       = FX_SOLID;          // efek LED (mode manual)
static bool     dryLedOn    = true;              // indikator LED merah berkedip saat air habis (bisa dimatikan dari web)

// keadaan otomatis
static bool     hot = false, mistOn = false, mistBlock = false;
static uint32_t primeUntil = 0;
static bool     pumpWasOn = false;

// keluaran final (setelah semua pengaman)
static int      outFan      = 0;
static float    outPump     = 0;
static bool     outRelay[RELAY_COUNT] = { false, false };
static uint8_t  outLedRGB[3] = { 0, 0, 0 };
static const char *outLedPat = "off";
static bool     dryNow = false;
static char     calMsg[96] = "";
static float    simC[4] = { 33.f, 55.f, 29.f, 75.f };

static inline bool timeLeft(uint32_t until, uint32_t now) { return (int32_t)(until - now) > 0; }

static void snapshotToManual() {
  manFan = outFan;
  manPump = outPump;
  for (uint8_t c = 0; c < RELAY_COUNT; c++) manRelay[c] = outRelay[c];
}

static void setMode(Mode m) {
  if (m == mode) return;
  if (m == MODE_MANUAL) snapshotToManual();    // peralihan mulus: mulai dari keluaran saat ini
  mode = m;
  Serial.printf("[mode] %s\n", m == MODE_AUTO ? "AUTO" : "MANUAL");
}

// ---------------------------------------------------------------- inti kendali
static void controlStep() {
  uint32_t now = millis();
  dryNow = waterDry();
  const bool wetOk = !dryNow;                    // mist boleh jalan (pompa tidak bergantung sensor air)

  // pompa: SELALU manual (on/off dari web/Serial), di mode AUTO maupun MANUAL
  int fan = 0; float pump = manPump; bool rl[RELAY_COUNT] = { false, false };

  const float tIn = sensTIn(), rhIn = sensRhIn(), rhOut = sensRhOut();
  const bool climOk = !isnan(tIn);

  if (mode == MODE_AUTO) {
    if (climOk) {
      if (!hot && tIn > T_HOT_C) hot = true;
      else if (hot && tIn < T_COOL_C) hot = false;     // histeresis 27-30 C: pertahankan mode terakhir
    } else hot = false;

    if (hot) {
      float span = T_FAN_FULL_C - T_HOT_C;
      int f = FAN_HOT_MIN_PCT + (int)((tIn - T_HOT_C) * (100 - FAN_HOT_MIN_PCT) / span + 0.5f);
      fan = constrain(f, FAN_HOT_MIN_PCT, 100);
      if (!isnan(rhOut)) {
        if (rhOut > MIST_OFF_RH_OUT) mistBlock = true;
        else if (rhOut <= MIST_RESUME_RH_OUT) mistBlock = false;
      } else mistBlock = false;
      if (!isnan(rhIn)) {
        if (rhIn < MIST_ON_RH_IN) mistOn = true;
        else if (rhIn >= MIST_ON_RH_IN + 5.0f) mistOn = false;
      } else mistOn = false;
      rl[RL_MIST1] = rl[RL_MIST2] = (mistOn && !mistBlock);
    } else {
      mistOn = false; mistBlock = false;
      fan = climOk ? FAN_STANDBY_PCT : AUTO_FALLBACK_FAN;               // sejuk/malam: kipas pelan
    }
  } else {
    fan = manFan;
    for (uint8_t c = 0; c < RELAY_COUNT; c++) rl[c] = manRelay[c];
  }

  // ---- kalibrasi pompa: mengambil alih duty pompa
  if (calActive()) pump = calTestDuty();

  // ---- mist maker TIDAK bergantung float switch: bisa nyala kapan saja
  // (pengaman dry-run dimatikan; float switch hanya untuk indikator LED merah & telemetri "dry")
  (void)wetOk;

  outFan = constrain(fan, 0, 100); fanSet(outFan);
  outPump = pump; pumpSet(pump);
  pumpWasOn = pump > 0.f;
  for (uint8_t c = 0; c < RELAY_COUNT; c++) { outRelay[c] = rl[c]; relaySet(c, rl[c]); }

  // ---- LED. Prioritas: dry-run (merah kedip) > manual > mode otomatis
  bool blinkOn = ((now / DRY_BLINK_MS) & 1) == 0;
  uint8_t r = 0, g = 0, b = 0; const char *pat = "off";
  if (dryNow && dryLedOn) { pat = "dry-blink"; if (blinkOn) r = 255; }
  else if (mode == MODE_MANUAL) { pat = "manual"; if (manLedOn) { r = manRGB[0]; g = manRGB[1]; b = manRGB[2]; } else pat = "off"; }
  else if (hot)         { pat = "cooling"; g = 170; b = 110; }
  else                  { pat = "warm-white"; r = 255; g = 160; b = 60; }
  outLedRGB[0] = r; outLedRGB[1] = g; outLedRGB[2] = b; outLedPat = pat;
  ledsSetColor(r, g, b);
  ledsSetEffect((mode == MODE_MANUAL && manLedOn && !(dryNow && dryLedOn)) ? manFx : FX_SOLID);
}

// ---------------------------------------------------------------- telemetri JSON
static String jn(float v, int dec) { return (isnan(v) || isinf(v)) ? String("null") : String(v, dec); }
static const char *tf(bool b) { return b ? "true" : "false"; }

static float estFlow() {
  float cd = pumpCalDuty();
  if (outPump <= 0.f || cd <= 0.f) return 0.f;
  return pumpTargetMlMin() * outPump / cd;         // perkiraan linear dari kalibrasi (total 2 pompa), bukan hasil ukur
}
static void relayJson(String &s, const bool *v) {
  s += "{\"mist1\":"; s += tf(v[RL_MIST1]); s += ",\"mist2\":"; s += tf(v[RL_MIST2]); s += '}';
}

static String telemetryJson() {
  String s; s.reserve(1400);
  s += "{\"up\":"; s += millis() / 1000;
  s += ",\"mode\":\""; s += mode == MODE_AUTO ? "auto" : "manual"; s += "\"";
  s += ",\"hot\":"; s += tf(hot);
  s += ",\"tIn\":"; s += jn(sensTIn(), 1);
  s += ",\"tOut\":"; s += jn(sensTOut(), 1);
  s += ",\"dT\":"; s += jn(sensDeltaT(), 1);
  s += ",\"rhIn\":"; s += jn(sensRhIn(), 0);
  s += ",\"rhOut\":"; s += jn(sensRhOut(), 0);
  s += ",\"dry\":"; s += tf(dryNow);
  s += ",\"iBat\":"; s += jn(batteryCurrent(), 2);
  s += ",\"fan\":"; s += outFan;
  s += ",\"pump\":"; s += jn(outPump, 1);
  s += ",\"flow\":"; s += jn(estFlow(), 1);
  s += ",\"priming\":"; s += tf(pumpWasOn && timeLeft(primeUntil, millis()) && mode == MODE_AUTO && !calActive());
  s += ",\"relay\":"; relayJson(s, outRelay);
  s += ",\"mistBlock\":"; s += tf(mistBlock);
  s += ",\"led\":{\"pat\":\""; s += outLedPat; s += "\",\"rgb\":["; s += outLedRGB[0]; s += ','; s += outLedRGB[1]; s += ','; s += outLedRGB[2]; s += "]}";
  s += ",\"cmd\":{\"fan\":"; s += manFan;
  s += ",\"pump\":"; s += String(manPump, 0);
  s += ",\"relay\":"; relayJson(s, manRelay);
  char hex[8]; snprintf(hex, sizeof(hex), "%02x%02x%02x", manRGB[0], manRGB[1], manRGB[2]);
  s += ",\"led\":\""; s += hex; s += "\",\"ledOn\":"; s += tf(manLedOn); s += ",\"ledFx\":"; s += manFx; s += ",\"dryLed\":"; s += tf(dryLedOn); s += '}';
  s += ",\"clients\":"; s += WiFi.softAPgetStationNum();
  s += '}';
  return s;
}

// ---------------------------------------------------------------- HTTP
static void sendJson(int code, const String &body) {
  server.sendHeader("Cache-Control", "no-store");
  server.sendHeader("Access-Control-Allow-Origin", "*");     // web app lain boleh mengambil telemetri
  server.send(code, "application/json", body);
}
static void handleStatus() { sendJson(200, telemetryJson()); }

static void handleRoot() {
  server.sendHeader("Cache-Control", "no-store");
  server.send(200, "text/html; charset=utf-8", INDEX_HTML);
}
static void redirectToRoot() {
  server.sendHeader("Location", String("http://") + WiFi.softAPIP().toString() + "/", true);
  server.send(302, "text/plain", "");
}

static void handleCfg() {
  String s; s.reserve(600);
  s += "{\"tHot\":"; s += String(T_HOT_C, 1);
  s += ",\"tCool\":"; s += String(T_COOL_C, 1);
  s += ",\"tFull\":"; s += String(T_FAN_FULL_C, 1);
  s += ",\"fanMin\":"; s += FAN_HOT_MIN_PCT;
  s += ",\"fanStandby\":"; s += FAN_STANDBY_PCT;
  s += ",\"prime\":"; s += PRIMING_S;
  s += ",\"mistOn\":"; s += String(MIST_ON_RH_IN, 0);
  s += ",\"mistOff\":"; s += String(MIST_OFF_RH_OUT, 0);
  s += ",\"flowTarget\":"; s += String(pumpTargetMlMin(), 1);
  s += ",\"calSeconds\":"; s += CAL_RUN_SECONDS;
  s += ",\"leds\":"; s += LED_COUNT;
  s += '}';
  sendJson(200, s);
}

static bool parseHex(const String &h, uint8_t rgb[3]) {
  if (h.length() != 6) return false;
  for (uint8_t i = 0; i < 6; i++) if (!isxdigit(h[i])) return false;
  long v = strtol(h.c_str(), nullptr, 16);
  rgb[0] = (v >> 16) & 255; rgb[1] = (v >> 8) & 255; rgb[2] = v & 255;
  return true;
}

// /api/cmd?mode=auto|manual &fan=0-100 &pump=0-100 &mist1= &mist2=0|1&led=RRGGBB &ledon=0|1
static void handleCmd() {
  static const char *RL_KEYS[RELAY_COUNT] = { "mist1", "mist2" };
  if (server.hasArg("mode")) setMode(server.arg("mode") == "manual" ? MODE_MANUAL : MODE_AUTO);
  if (server.hasArg("fan"))  manFan  = constrain(server.arg("fan").toInt(), 0, 100);
  if (server.hasArg("pump")) manPump = constrain(server.arg("pump").toFloat(), 0.f, 100.f);
  for (uint8_t c = 0; c < RELAY_COUNT; c++) if (server.hasArg(RL_KEYS[c])) manRelay[c] = server.arg(RL_KEYS[c]).toInt() != 0;
  if (server.hasArg("led")) { uint8_t rgb[3]; if (parseHex(server.arg("led"), rgb)) { manRGB[0] = rgb[0]; manRGB[1] = rgb[1]; manRGB[2] = rgb[2]; } }
  if (server.hasArg("ledon")) manLedOn = server.arg("ledon").toInt() != 0;
  if (server.hasArg("ledfx")) manFx = constrain(server.arg("ledfx").toInt(), 0, FX_COUNT - 1);
  if (server.hasArg("dryled")) dryLedOn = server.arg("dryled").toInt() != 0;
  controlStep();
  handleStatus();
}

// Perintah dari Firebase <root>/cmd, kunci sama dengan /api/cmd. Contoh:
// {"mode":"manual","fan":60,"pump":35,"mist1":true,"led":"00ff88","ledon":1}
static void applyCloudCommand(const String &json) {
  cJSON *j = cJSON_Parse(json.c_str());
  if (!cJSON_IsObject(j)) { cJSON_Delete(j); return; }
  auto num = [&](const char *key, float &out) {          // terima angka, true/false, atau teks angka
    const cJSON *v = cJSON_GetObjectItem(j, key);
    if (cJSON_IsNumber(v)) out = v->valuedouble;
    else if (cJSON_IsBool(v)) out = cJSON_IsTrue(v) ? 1 : 0;
    else if (cJSON_IsString(v)) out = atof(v->valuestring);
    else return false;
    return true;
  };
  const cJSON *m = cJSON_GetObjectItem(j, "mode");
  if (cJSON_IsString(m)) {
    if (!strcmp(m->valuestring, "manual")) setMode(MODE_MANUAL);
    else if (!strcmp(m->valuestring, "auto")) setMode(MODE_AUTO);
  }
  float x;
  if (num("fan", x))    manFan  = constrain((int)x, 0, 100);
  if (num("pump", x))   manPump = constrain(x, 0.f, 100.f);
  if (num("mist1", x))  manRelay[RL_MIST1] = x != 0;
  if (num("mist2", x))  manRelay[RL_MIST2] = x != 0;
  if (num("ledon", x))  manLedOn = x != 0;
  if (num("ledfx", x))  manFx = constrain((int)x, 0, FX_COUNT - 1);
  if (num("dryled", x)) dryLedOn = x != 0;
  const cJSON *led = cJSON_GetObjectItem(j, "led");
  uint8_t rgb[3];
  if (cJSON_IsString(led) && parseHex(led->valuestring, rgb)) { manRGB[0] = rgb[0]; manRGB[1] = rgb[1]; manRGB[2] = rgb[2]; }
  cJSON_Delete(j);
  Serial.printf("[cloud] perintah: %s\n", json.c_str());
  controlStep();
}

static void handleReset() {
  loadsAllOff(); relayAllOff();
  sendJson(200, "{\"ok\":true}");
  delay(300);
  ESP.restart();
}

// ---------------------------------------------------------------- pengaturan WiFi internet (dari web)
static String jsonStr(const String &v) {
  String o = "\"";
  for (size_t i = 0; i < v.length(); i++) {
    const char c = v[i];
    if (c == '"' || c == '\\') { o += '\\'; o += c; }
    else if ((uint8_t)c >= 0x20) o += c;
  }
  return o + "\"";
}

// Mengubah WiFi hanya boleh dari perangkat yang tersambung ke AP AEROGROVE, bukan dari jaringan rumah.
static bool fromAp() {
  if (server.client().localIP() == WiFi.softAPIP()) return true;
  sendJson(403, "{\"error\":\"Sambungkan ke WiFi AEROGROVE untuk mengubah pengaturan.\"}");
  return false;
}

static void handleWifiStatus() {
  const bool up = WiFi.status() == WL_CONNECTED;
  String s = "{\"ssid\":" + jsonStr(netSsid());
  s += ",\"connected\":"; s += tf(up);
  s += ",\"ip\":\""; if (up) s += WiFi.localIP().toString(); s += "\"";
  s += ",\"cloud\":"; s += tf(cloudEnabled());
  s += '}';
  sendJson(200, s);
}

// /api/wifi/scan : mulai bila belum ada hasil, lalu dipanggil ulang sampai "busy" false
static void handleWifiScan() {
  if (!fromAp()) return;
  netHoldForScan();
  const int n = WiFi.scanComplete();
  if (n == WIFI_SCAN_RUNNING) { sendJson(200, "{\"busy\":true}"); return; }
  if (n < 0) {
    if (WiFi.status() != WL_CONNECTED) WiFi.disconnect();   // scan gagal bila STA sedang mencoba sambung
    WiFi.scanNetworks(true);
    sendJson(200, "{\"busy\":true}");
    return;
  }
  String s = "{\"busy\":false,\"list\":[";
  bool first = true;
  for (int i = 0; i < n; i++) {
    const String name = WiFi.SSID(i);
    bool dup = !name.length();
    for (int k = 0; k < i && !dup; k++) dup = WiFi.SSID(k) == name;
    if (dup) continue;
    if (!first) s += ',';
    first = false;
    s += "{\"ssid\":" + jsonStr(name) + ",\"rssi\":" + WiFi.RSSI(i) + ",\"open\":" + tf(WiFi.encryptionType(i) == WIFI_AUTH_OPEN) + "}";
  }
  s += "]}";
  WiFi.scanDelete();
  sendJson(200, s);
}

static void handleWifiSave() {
  if (!fromAp()) return;
  const String ssid = server.arg("ssid"), pass = server.arg("pass");
  if (ssid.length() > 32 || (pass.length() && (pass.length() < 8 || pass.length() > 63))) {
    sendJson(400, "{\"error\":\"Nama maksimal 32 karakter; password 8-63 karakter.\"}");
    return;
  }
  netSetWifi(ssid, pass);
  sendJson(200, "{\"ok\":true}");
}

// ---------------------------------------------------------------- Serial: menu kalibrasi & uji
static void printHelp() {
  Serial.println(F(
    "\n=== AeroGrove Serial ===\n"
    " help | json | status\n"
    " mode auto|manual\n"
    " fan <0-100>  (4 kipas)     pump <duty 0-100>  (2 pompa)     mist <1|2> <0|1>     led <r> <g> <b>     fx <0-5>\n"
    " cal show                   tampilkan duty kalibrasi\n"
    " cal run <duty>             jalankan pompa 60 dtk pada duty uji, tampung air dari kedua pompa\n"
    " cal ml <mL>                masukkan volume terukur -> duty baru (target 25 mL/mnt total) disimpan\n"
    " cal duty <duty>            set duty kalibrasi manual    cal reset    cal abort\n"
    " Simulasi: tin <C> | rhin <%> | tout <C> | rhout <%> | dry <0|1>\n"
    " Perintah fan/pump/relay/led otomatis memindah ke mode MANUAL (mist tidak mengikuti float switch)."));
}

static void processLine(char *l) {
  char *sp; char *cmd = strtok_r(l, " \t", &sp);
  if (!cmd) return;
  char *a1 = strtok_r(nullptr, " \t", &sp), *a2 = strtok_r(nullptr, " \t", &sp), *a3 = strtok_r(nullptr, " \t", &sp);
  auto eq = [&](const char *s) { return !strcasecmp(cmd, s); };

  if (eq("help") || eq("?")) printHelp();
  else if (eq("json")) Serial.println(telemetryJson());
  else if (eq("status")) {
    Serial.printf("mode=%s hot=%d Tin=%.1f Tout=%.1f dT=%.1f RHin=%.0f RHout=%.0f dry=%d Ibat=%.2fA Vacs=%.3fV fan=%d pump=%.0f mist=[%d,%d] cal=%.1f\n",
      mode == MODE_AUTO ? "AUTO" : "MANUAL", hot, sensTIn(), sensTOut(), sensDeltaT(), sensRhIn(), sensRhOut(), dryNow,
      batteryCurrent(), batterySensorVolt(), outFan, outPump,
      outRelay[RL_MIST1], outRelay[RL_MIST2], pumpCalDuty());
  }
  else if (eq("mode") && a1) setMode(!strcasecmp(a1, "manual") ? MODE_MANUAL : MODE_AUTO);
  else if (eq("fan") && a1)  { setMode(MODE_MANUAL); manFan  = constrain(atoi(a1), 0, 100); }
  else if (eq("pump") && a1) { setMode(MODE_MANUAL); manPump = constrain(atof(a1), 0.f, 100.f); }
  else if (eq("mist") && a1 && a2) { int k = atoi(a1); if (k == 1 || k == 2) { setMode(MODE_MANUAL); manRelay[k == 1 ? RL_MIST1 : RL_MIST2] = atoi(a2) != 0; } }
  else if (eq("led") && a1 && a2 && a3) { setMode(MODE_MANUAL); manRGB[0] = atoi(a1); manRGB[1] = atoi(a2); manRGB[2] = atoi(a3); manLedOn = true; }
  else if (eq("fx") && a1) { setMode(MODE_MANUAL); manFx = constrain(atoi(a1), 0, FX_COUNT - 1); manLedOn = true; }
  else if (eq("cal")) {
    if (a1 && !strcasecmp(a1, "show")) {
      Serial.printf("[cal] target %.1f mL/mnt (2 pompa) | duty kalibrasi = %.1f%%\n", pumpTargetMlMin(), pumpCalDuty());
    } else if (a1 && !strcasecmp(a1, "abort")) { calAbort(); Serial.println("[cal] dihentikan"); }
    else if (a1 && !strcasecmp(a1, "run")) {
      if (calStart(a2 ? atof(a2) : pumpCalDuty())) Serial.printf("[cal] pompa jalan %d dtk pada duty %.0f%%. Tampung air, lalu: cal ml <mL>\n", CAL_RUN_SECONDS, calTestDuty());
      else Serial.println("[cal] gagal mulai (sedang berjalan)");
    } else if (a1 && a2 && !strcasecmp(a1, "ml")) {
      float d = calApplyMeasured(atof(a2));
      if (d < 0) Serial.println("[cal] volume tidak valid / belum ada run"); else Serial.printf("[cal] duty %.1f%% = %.1f mL/mnt (tersimpan di flash)\n", d, pumpTargetMlMin());
    } else if (a1 && a2 && !strcasecmp(a1, "duty")) {
      pumpCalSetDuty(atof(a2)); Serial.printf("[cal] duty pompa = %.1f%%\n", pumpCalDuty());
    } else if (a1 && !strcasecmp(a1, "reset")) {
      pumpCalReset(); Serial.println("[cal] direset");
    } else printHelp();
  }
#if SIMULATE_CLIMATE
  else if (eq("tin") && a1)   { simC[0] = atof(a1); sensSimClimate(simC[0], simC[1], simC[2], simC[3]); }
  else if (eq("rhin") && a1)  { simC[1] = atof(a1); sensSimClimate(simC[0], simC[1], simC[2], simC[3]); }
  else if (eq("tout") && a1)  { simC[2] = atof(a1); sensSimClimate(simC[0], simC[1], simC[2], simC[3]); }
  else if (eq("rhout") && a1) { simC[3] = atof(a1); sensSimClimate(simC[0], simC[1], simC[2], simC[3]); }
  else if (eq("dry") && a1)   { sensSimDry(atoi(a1) != 0); }
#endif
  else Serial.println("Perintah tidak dikenal. Ketik: help");
}

static void handleSerial() {
  static char line[64]; static uint8_t n = 0;
  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\n' || c == '\r') { if (n) { line[n] = 0; processLine(line); n = 0; } }
    else if (n < sizeof(line) - 1) line[n++] = c;
  }
}

// ---------------------------------------------------------------- setup / loop
void setup() {
  relayBegin();                     // 1) semua relay OFF paling awal
  loadsBegin();                     // 2) PWM 0 + muat kalibrasi
  Serial.begin(115200);
  Serial.printf("\n[AeroGrove] boot | 1 modul: 4 kipas, 2 pompa, 2 mist | simClimate=%d\n", SIMULATE_CLIMATE);
  Wire.begin(I2C_SDA_PIN, I2C_SCL_PIN);
  Wire.setTimeOut(50);
  batteryBegin();
  sensorsBegin();
  ledsBegin();

  WiFi.mode(WIFI_AP_STA);           // AP untuk web lokal + STA untuk internet (diatur dari web)
  WiFi.softAPConfig(IPAddress(192, 168, 4, 1), IPAddress(192, 168, 4, 1), IPAddress(255, 255, 255, 0));
  const bool open = strlen(AP_PASS) == 0;
  bool ok;
  if (!open && strlen(AP_PASS) < 8) {
    Serial.println("[wifi] AP_PASS < 8 karakter ditolak WPA2: AP dibuat TERBUKA. Perbaiki di config.h.");
    ok = WiFi.softAP(AP_SSID, nullptr, AP_CHANNEL, 0, AP_MAX_CLIENTS);
  } else ok = WiFi.softAP(AP_SSID, open ? nullptr : AP_PASS, AP_CHANNEL, 0, AP_MAX_CLIENTS);
  Serial.printf("[wifi] AP '%s' %s, IP %s\n", AP_SSID, ok ? "AKTIF" : "GAGAL", WiFi.softAPIP().toString().c_str());

  dns.start(53, "*", WiFi.softAPIP());          // captive portal
  if (MDNS.begin(MDNS_NAME)) MDNS.addService("http", "tcp", 80);

  server.on("/", handleRoot);
  server.on("/api/status", handleStatus);
  server.on("/api/cfg", handleCfg);
  server.on("/api/cmd", handleCmd);
  server.on("/api/reset", handleReset);
  server.on("/api/wifi", handleWifiStatus);
  server.on("/api/wifi/scan", handleWifiScan);
  server.on("/api/wifi/save", HTTP_POST, handleWifiSave);
  server.onNotFound(redirectToRoot);
  server.begin();
  cloudBegin();
  if (!cloudEnabled()) Serial.println("[cloud] nonaktif: isi FB_EMAIL dan FB_PASSWORD di config.h");
  if (!netSsid().length()) Serial.println("[wifi] WiFi internet belum diatur: buka dashboard, bagian WiFi internet");
  Serial.println("[web] http://192.168.4.1  atau  http://" MDNS_NAME ".local   | Serial: ketik 'help'");
}

void loop() {
  static uint32_t tCtl = 0, tLog = 0;
  static bool calWasOn = false;
  dns.processNextRequest();
  server.handleClient();
  handleSerial();
  batteryUpdate();
  sensorsUpdate();
  loadsUpdate();

  uint32_t now = millis();
  if (now - tCtl >= 50UL) { tCtl = now; controlStep(); }
  ledsUpdate();

  static uint32_t tCloud = 0;
  String cloudCmd;
  if (cloudTakeCommand(cloudCmd)) applyCloudCommand(cloudCmd);
  if (cloudEnabled() && now - tCloud >= CLOUD_STATUS_MS) { tCloud = now; cloudPublish(telemetryJson()); }

  bool on = calActive();
  if (calWasOn && !on && calHasResult()) {
    snprintf(calMsg, sizeof(calMsg), "Selesai. Ukur air yang tertampung, lalu isi volumenya (mL).");
    Serial.println("[cal] pompa berhenti. Ketik: cal ml <mL>");
  }
  calWasOn = on;

  if (now - tLog >= 5000UL) {
    tLog = now;
    Serial.printf("[%s] Tin=%.1f Tout=%.1f dT=%.1f RHin=%.0f RHout=%.0f dry=%d Ibat=%.2fA | fan=%d%% pump=%.0f%% mist=[%d,%d] clients=%d\n",
      mode == MODE_AUTO ? (hot ? "AUTO-PANAS" : "AUTO-SEJUK") : "MANUAL",
      sensTIn(), sensTOut(), sensDeltaT(), sensRhIn(), sensRhOut(), dryNow,
      batteryCurrent(), outFan, outPump,
      outRelay[RL_MIST1], outRelay[RL_MIST2], WiFi.softAPgetStationNum());
  }
}
