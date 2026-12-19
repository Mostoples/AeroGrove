#pragma once
#include <Arduino.h>

// Beban PWM lewat MOSFET (1 modul):
//   MOSFET #1 (GPIO25): kipas 1-4 paralel, satu kecepatan
//   MOSFET #2 (GPIO19): pompa peristaltik 1 & 2 paralel, satu duty
void  loadsBegin();                       // pasang PWM (semua 0) + muat kalibrasi dari flash (NVS)
void  loadsAllOff();

void  fanSet(int pct);                    // 0..100 %
int   fanGet();
void  pumpSet(float dutyPct);             // pompa 1 (GPIO19), duty PWM mentah 0..100 %
float pumpGet();
// Kalibrasi debit pompa: target FLOW_TARGET_ML_MIN (total kedua pompa)
float pumpTargetMlMin();
float pumpCalDuty();                      // duty (%) hasil kalibrasi yang menghasilkan debit target
void  pumpCalSetDuty(float d);            // simpan manual
void  pumpCalReset();

// Prosedur kalibrasi: calStart -> pompa jalan CAL_RUN_SECONDS pada duty uji -> tampung & ukur air -> calApplyMeasured(mL)
bool  calStart(float testDuty);
void  calAbort();
bool  calActive();                        // pompa sedang jalan untuk kalibrasi
float calTestDuty();                      // duty uji run yang sedang/terakhir berjalan
int   calRemainingS();
bool  calHasResult();                     // run selesai, menunggu hasil ukur (mL)
float calApplyMeasured(float measuredMl); // hitung duty baru, simpan, kembalikan duty baru (<0 bila tak valid)
void  loadsUpdate();                      // non-blocking: akhiri run kalibrasi
