#include "sensors.h"
#include "config.h"
#include <Wire.h>
#include <Adafruit_SHT31.h>

static Adafruit_SHT31 s_in, s_out;
static bool     s_inOk = false, s_outOk = false;
static float    s_tIn = NAN, s_rhIn = NAN, s_tOut = NAN, s_rhOut = NAN;
static uint32_t s_inAt = 0, s_outAt = 0, s_last = 0;

static bool     s_dry    = false;   // status setelah debounce
static uint32_t s_since  = 0;       // kapan pembacaan mentah mulai berbeda dari s_dry
static bool     s_simDry = false;

#if SIMULATE_CLIMATE
static float s_sim[4] = { 33.f, 55.f, 29.f, 75.f };
#endif

void sensorsBegin() {
  pinMode(FLOAT_PIN, INPUT_PULLUP);
#if !SIMULATE_CLIMATE
  s_inOk  = s_in.begin(SHT31_INLET_ADDR);
  s_outOk = s_out.begin(SHT31_OUTLET_ADDR);
#endif
  // Pembacaan float awal: bila sudah HIGH saat boot, langsung dianggap kering (aman).
  s_dry = floatRawHigh();
}

static bool readOne(Adafruit_SHT31 &s, bool &ok, uint8_t addr, float &t, float &rh) {
  if (!ok) ok = s.begin(addr);       // coba hubungkan ulang bila sebelumnya gagal
  if (!ok) return false;
  float tt = s.readTemperature();
  float hh = s.readHumidity();
  if (isnan(tt) || isnan(hh)) { ok = false; return false; }
  t = tt; rh = hh;
  return true;
}

static void updateFloats() {
  uint32_t now = millis();
  bool raw = floatRawHigh();
  if (raw == s_dry) { s_since = 0; return; }
  if (s_since == 0) s_since = now ? now : 1;
  uint32_t need = raw ? DRY_TRIP_MS : DRY_CLEAR_MS;      // kering: cepat; basah lagi: lambat
  if (now - s_since >= need) { s_dry = raw; s_since = 0; }
}

void sensorsUpdate() {
  updateFloats();
  uint32_t now = millis();
  if (s_last != 0 && now - s_last < 2000UL) return;
  s_last = now ? now : 1;

#if SIMULATE_CLIMATE
  s_tIn = s_sim[0]; s_rhIn = s_sim[1]; s_tOut = s_sim[2]; s_rhOut = s_sim[3];
  s_inAt = s_outAt = now;
#else
  if (readOne(s_in,  s_inOk,  SHT31_INLET_ADDR,  s_tIn,  s_rhIn))  s_inAt  = now ? now : 1;
  if (readOne(s_out, s_outOk, SHT31_OUTLET_ADDR, s_tOut, s_rhOut)) s_outAt = now ? now : 1;
#endif
}

static bool fresh(uint32_t at) { return at != 0 && (millis() - at) < SENSOR_STALE_MS; }

float sensTIn()   { return fresh(s_inAt)  ? s_tIn  : NAN; }
float sensRhIn()  { return fresh(s_inAt)  ? s_rhIn : NAN; }
float sensTOut()  { return fresh(s_outAt) ? s_tOut : NAN; }
float sensRhOut() { return fresh(s_outAt) ? s_rhOut : NAN; }
float sensDeltaT() {
  float a = sensTIn(), b = sensTOut();
  return (isnan(a) || isnan(b)) ? NAN : a - b;
}

bool floatRawHigh() {
#if SIMULATE_CLIMATE
  return s_simDry;
#else
  return digitalRead(FLOAT_PIN) == HIGH;         // kabel float putus/lepas -> HIGH -> dianggap kering (fail-safe)
#endif
}
bool waterDry() { return s_dry; }

void sensSimClimate(float tIn, float rhIn, float tOut, float rhOut) {
#if SIMULATE_CLIMATE
  s_sim[0] = tIn; s_sim[1] = rhIn; s_sim[2] = tOut; s_sim[3] = rhOut; s_last = 0;
#endif
}
void sensSimDry(bool dry) { s_simDry = dry; }
