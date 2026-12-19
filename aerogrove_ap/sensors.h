#pragma once
#include <Arduino.h>

void  sensorsBegin();
void  sensorsUpdate();          // non-blocking: SHT31 tiap 2 dtk, float switch tiap loop (debounce)

// Mikroklimat. NAN bila sensor tidak terbaca / data basi.
float sensTIn();                // SHT31 #1 (inlet, 0x44)
float sensRhIn();
float sensTOut();               // SHT31 #2 (outlet, 0x45)
float sensRhOut();
float sensDeltaT();             // T_in - T_out, NAN bila salah satu tidak valid

// Float switch bak air: HIGH = air habis. waterDry() sudah di-debounce (trip cepat, clear lambat).
bool  floatRawHigh();
bool  waterDry();

// Simulasi (hanya SIMULATE_CLIMATE = 1): nilai iklim & float dari Serial / web
void  sensSimClimate(float tIn, float rhIn, float tOut, float rhOut);
void  sensSimDry(bool dry);
