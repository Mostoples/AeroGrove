#pragma once
#include <Arduino.h>

// Sensor arus baterai ACS712 (keluaran analog). Hanya monitoring, tidak mematikan beban apa pun.
void  batteryBegin();
void  batteryUpdate();          // non-blocking, panggil tiap loop()
float batteryCurrent();         // arus baterai (A), NAN bila sensor belum/tidak terbaca
float batterySensorVolt();      // tegangan keluaran ACS (V, sebelum pembagi) untuk menyetel ACS_ZERO_V
