#include "loads.h"
#include "config.h"
#include <Preferences.h>

static const int      PWM_BITS = 10;
static const uint32_t PWM_MAX = (1u << PWM_BITS) - 1;

static Preferences prefs;
static int   s_fan = 0;
static float s_pump = 0;
static float s_calDuty = PUMP_DEFAULT_DUTY;

// state kalibrasi
static bool     s_calOn = false, s_calResult = false;
static float    s_calTestDuty = 0;
static uint32_t s_calT0 = 0;

static inline void pwmWrite(uint8_t pin, float pct) {
  pct = constrain(pct, 0.f, 100.f);
  ledcWrite(pin, (uint32_t)(pct * PWM_MAX / 100.f + 0.5f));
}

void loadsBegin() {
  digitalWrite(FAN_PWM_PIN, LOW);  pinMode(FAN_PWM_PIN, OUTPUT);
  digitalWrite(PUMP_PWM_PIN, LOW); pinMode(PUMP_PWM_PIN, OUTPUT);
  ledcAttach(FAN_PWM_PIN,  FAN_PWM_FREQ_HZ,  PWM_BITS); ledcWrite(FAN_PWM_PIN, 0);
  ledcAttach(PUMP_PWM_PIN, PUMP_PWM_FREQ_HZ, PWM_BITS); ledcWrite(PUMP_PWM_PIN, 0);  prefs.begin("aerogrove", false);
  // "pd0" = kalibrasi lama pompa 1 (pin yang sama), dipakai bila belum pernah kalibrasi ulang
  s_calDuty = constrain(prefs.getFloat("pdAll", prefs.getFloat("pd0", PUMP_DEFAULT_DUTY)), PUMP_MIN_DUTY, 100.f);
}

void fanSet(int pct) { s_fan = constrain(pct, 0, 100); pwmWrite(FAN_PWM_PIN, s_fan); }
int  fanGet() { return s_fan; }

void  pumpSet(float d) { s_pump = constrain(d, 0.f, 100.f); pwmWrite(PUMP_PWM_PIN, s_pump); }
float pumpGet() { return s_pump; }

void loadsAllOff() { fanSet(0); pumpSet(0); s_calOn = false; }

float pumpTargetMlMin() { return FLOW_TARGET_ML_MIN; }
float pumpCalDuty() { return s_calDuty; }

void pumpCalSetDuty(float d) {
  s_calDuty = constrain(d, PUMP_MIN_DUTY, 100.f);
  prefs.putFloat("pdAll", s_calDuty);
}
void pumpCalReset() { pumpCalSetDuty(PUMP_DEFAULT_DUTY); }

bool calStart(float testDuty) {
  if (s_calOn) return false;
  s_calTestDuty = constrain(testDuty, PUMP_MIN_DUTY, 100.f);
  s_calT0 = millis(); s_calOn = true; s_calResult = false;
  return true;
}
void  calAbort() { s_calOn = false; s_calResult = false; }
bool  calActive() { return s_calOn; }
float calTestDuty() { return s_calTestDuty; }
int calRemainingS() {
  if (!s_calOn) return 0;
  uint32_t el = millis() - s_calT0;
  return el >= CAL_RUN_SECONDS * 1000UL ? 0 : (int)(CAL_RUN_SECONDS - el / 1000UL);
}
bool calHasResult() { return s_calResult; }

float calApplyMeasured(float measuredMl) {
  if (measuredMl <= 0.f || !(s_calTestDuty > 0.f)) return -1.f;
  float flow = measuredMl * 60.f / CAL_RUN_SECONDS;                 // mL/menit pada duty uji
  pumpCalSetDuty(s_calTestDuty * pumpTargetMlMin() / flow);         // model linear: debit ~ duty
  s_calResult = false;
  return s_calDuty;
}

// Duty selama run kalibrasi dibaca lewat calActive() oleh pengendali; di sini hanya akhiri run-nya.
void loadsUpdate() {
  if (s_calOn && millis() - s_calT0 >= CAL_RUN_SECONDS * 1000UL) { s_calOn = false; s_calResult = true; }
}
