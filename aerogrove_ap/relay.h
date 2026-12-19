#pragma once
#include <Arduino.h>

// Modul relay 2 channel: 0 = mist maker 1 (CH1), 1 = mist maker 2 (CH2)
#define RELAY_COUNT 2
enum { RL_MIST1 = 0, RL_MIST2 = 1 };
void relayBegin();                  // panggil paling awal: semua relay OFF
void relaySet(uint8_t ch, bool on);
bool relayGet(uint8_t ch);
void relayAllOff();
