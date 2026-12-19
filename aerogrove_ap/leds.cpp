#include "leds.h"
#include "config.h"
#include <Adafruit_NeoPixel.h>

#if LED_COLOR_ORDER_GRB
  #define LED_ORDER NEO_GRB
#else
  #define LED_ORDER NEO_RGB
#endif

static Adafruit_NeoPixel strip(LED_COUNT, LED_PIN, LED_ORDER + NEO_KHZ800);
static uint32_t s_col = 0;
static uint8_t  s_fx = FX_SOLID;
static bool     s_dirty = true;
static uint32_t s_lastShow = 0;

void ledsBegin() {
  strip.begin();
  strip.setBrightness(LED_BRIGHTNESS);
  strip.clear();
  strip.show();
}

void ledsSetColor(uint8_t r, uint8_t g, uint8_t b) {
  uint32_t c = Adafruit_NeoPixel::Color(r, g, b);
  if (c == s_col) return;
  s_col = c; s_dirty = true;
}

void ledsSetEffect(uint8_t fx) {
  if (fx >= FX_COUNT || fx == s_fx) return;
  s_fx = fx; s_dirty = true;
}

// warna dasar diredupkan: level 0 (mati) - 255 (penuh)
static uint32_t dim(uint32_t c, uint16_t level) {
  uint8_t r = ((c >> 16) & 255) * level / 255;
  uint8_t g = ((c >> 8) & 255) * level / 255;
  uint8_t b = (c & 255) * level / 255;
  return Adafruit_NeoPixel::Color(r, g, b);
}

// Kedua strip diperlakukan sebagai satu deretan LED panjang (0..LED_COUNT-1).
static void drawFrame(uint32_t step) {
  switch (s_fx) {
    case FX_RUNNING:                       // potongan 5 menyala, 5 mati, bergeser
      for (int i = 0; i < LED_COUNT; i++)
        strip.setPixelColor(i, ((i + 10 - (int)(step / 2 % 10)) % 10) < 5 ? s_col : 0);
      break;
    case FX_COMET: {                       // satu titik terang dengan ekor memudar
      const int TAIL = 20;
      int head = step % (LED_COUNT + TAIL);
      for (int i = 0; i < LED_COUNT; i++) {
        int d = head - i;
        strip.setPixelColor(i, (d >= 0 && d < TAIL) ? dim(s_col, 255 * (TAIL - d) / TAIL) : 0);
      }
      break;
    }
    case FX_RAINBOW:
      for (int i = 0; i < LED_COUNT; i++) {
        uint16_t hue = (uint16_t)(i * 65536L / LED_COUNT + step * 400);
        strip.setPixelColor(i, strip.gamma32(strip.ColorHSV(hue)));
      }
      break;
    case FX_BREATHE:                       // terang-redup pelan (sekitar 4 detik per napas)
      strip.fill(dim(s_col, 20 + Adafruit_NeoPixel::sine8((uint8_t)(step * 2)) * 235 / 255));
      break;
    case FX_WIPE: {                        // terisi dari awal, lalu kosong dari awal
      int pos = step % (2 * LED_COUNT);
      for (int i = 0; i < LED_COUNT; i++) {
        bool on = pos < LED_COUNT ? i <= pos : i > pos - LED_COUNT;
        strip.setPixelColor(i, on ? s_col : 0);
      }
      break;
    }
    default:
      strip.fill(s_col);
  }
}

void ledsUpdate() {
  uint32_t now = millis();
  if (now - s_lastShow < 30UL) return;
  if (s_fx == FX_SOLID && !s_dirty) return;      // warna tetap: kirim hanya bila berubah
  drawFrame(now / 30UL);
  strip.show();
  s_dirty = false; s_lastShow = now;
}
