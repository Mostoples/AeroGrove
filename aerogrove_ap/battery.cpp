#include "battery.h"
#include "config.h"
#include <math.h>

static float    s_volt = NAN;     // tegangan keluaran ACS, sudah dirata-rata
static uint32_t s_last = 0;

void batteryBegin() {
  analogSetPinAttenuation(ACS_PIN, ADC_11db);   // rentang baca sampai ~3,1 V
}

void batteryUpdate() {
  uint32_t now = millis();
  if (now - s_last < ACS_SAMPLE_MS) return;
  s_last = now;

  uint32_t sum = 0;
  for (uint8_t i = 0; i < ACS_SAMPLES; i++) sum += analogReadMilliVolts(ACS_PIN);
  float v = (sum / (float)ACS_SAMPLES) / 1000.f / ACS_DIVIDER;

  s_volt = isnan(s_volt) ? v : s_volt + 0.2f * (v - s_volt);   // haluskan derau
}

float batterySensorVolt() { return s_volt; }

float batteryCurrent() {
  // keluaran mendekati 0 V = kabel putus / sensor tidak diberi daya
  if (isnan(s_volt) || s_volt < ACS_MIN_VALID_V) return NAN;
  return ACS_SIGN * (s_volt - ACS_ZERO_V) / ACS_V_PER_A;
}
