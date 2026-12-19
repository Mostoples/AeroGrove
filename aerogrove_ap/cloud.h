#pragma once
#include <Arduino.h>

// Sinkronisasi Firebase Realtime Database (REST/HTTPS) di task FreeRTOS terpisah,
// sehingga internet lambat/putus tidak menahan kendali, pengaman, LED, maupun web lokal.
bool cloudEnabled();                          // email & password Firebase sudah diisi di config.h
void cloudBegin();                            // panggil setelah WiFi.mode(WIFI_AP_STA); mengurus WiFi internet + Firebase
String netSsid();                             // WiFi internet tersimpan ("" = tidak ada)
void netSetWifi(const String &ssid, const String &pass);   // simpan ke flash & sambungkan ulang ("" = lupakan)
void netHoldForScan();                        // tunda percobaan sambung agar pemindaian WiFi bisa jalan
void cloudPublish(const String &json);        // simpan telemetri terbaru untuk dikirim (objek JSON)
bool cloudTakeCommand(String &json);          // true bila ada perintah baru dari <root>/cmd
