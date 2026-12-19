#include "relay.h"
#include "config.h"

static const uint8_t PINS[RELAY_COUNT] = { RELAY_MIST1_PIN, RELAY_MIST2_PIN };
static bool s_on[RELAY_COUNT] = { false, false };

static inline uint8_t levelFor(bool on) { return (on != RELAY_ACTIVE_LOW) ? HIGH : LOW; }

void relayBegin() {
  for (uint8_t i = 0; i < RELAY_COUNT; i++) {
    digitalWrite(PINS[i], levelFor(false));   // set level OFF dulu, baru jadikan output (tanpa glitch)
    pinMode(PINS[i], OUTPUT);
    digitalWrite(PINS[i], levelFor(false));
    s_on[i] = false;
  }
}

void relaySet(uint8_t ch, bool on) {
  if (ch >= RELAY_COUNT || s_on[ch] == on) return;
  digitalWrite(PINS[ch], levelFor(on));
  s_on[ch] = on;
}

bool relayGet(uint8_t ch) { return ch < RELAY_COUNT && s_on[ch]; }

void relayAllOff() { for (uint8_t i = 0; i < RELAY_COUNT; i++) relaySet(i, false); }
