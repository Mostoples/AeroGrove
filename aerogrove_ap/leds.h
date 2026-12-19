#pragma once
#include <Arduino.h>

// LED strip WS2812B: LED_COUNT LED, satu warna dasar + efek animasi.
enum { FX_SOLID = 0, FX_RUNNING, FX_COMET, FX_RAINBOW, FX_BREATHE, FX_WIPE, FX_COUNT };

void ledsBegin();
void ledsSetColor(uint8_t r, uint8_t g, uint8_t b);   // atur warna (belum ditampilkan)
void ledsSetEffect(uint8_t fx);                       // FX_xxx (pelangi mengabaikan warna)
void ledsUpdate();                                    // gambar warna/efek (non-blocking)
