"""Kalibrasi model AeroGrove dari dataset Kaggle.

Output: calibration/calibration.json dan js/calibration.js (dipakai dashboard).
Jalankan dari root proyek:  python calibration/calibrate.py
"""
import json
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, 'data')
out = {"sources": {}}

# 1) Klimatologi Surakarta: interpolasi stasiun BMKG Semarang (96835/96839) & Yogyakarta (96851/96859)
#    Surakarta (-7.57, 110.82) — bobot jarak terbalik.
cl = pd.read_csv(f'{D}/indonesia-climate/climate_data.csv')
st = pd.read_csv(f'{D}/indonesia-climate/station_detail.csv')
ids = [96835, 96839, 96851, 96859]
cl = cl[cl.station_id.isin(ids)].copy()
cl['date'] = pd.to_datetime(cl.date, format='%d-%m-%Y', errors='coerce')
cl['month'] = cl.date.dt.month
for c in ['Tn', 'Tx', 'Tavg', 'RH_avg', 'ff_avg']:
    cl[c] = pd.to_numeric(cl[c], errors='coerce')
    cl.loc[cl[c] >= 8888, c] = np.nan  # kode BMKG data kosong
s = st.set_index('station_id').loc[ids]
dist = np.hypot(s.latitude + 7.5755, s.longitude - 110.8243)
w = (1 / dist ** 2) / (1 / dist ** 2).sum()
monthly = []
for m in range(1, 13):
    row = {}
    for c in ['Tn', 'Tx', 'Tavg', 'RH_avg', 'ff_avg']:
        per = cl[cl.month == m].groupby('station_id')[c].mean().reindex(ids)
        ok = per.notna()
        row[c] = round(float((per[ok] * w[ok]).sum() / w[ok].sum()), 2)
    monthly.append(row)
# Surakarta berada di dataran rendah (~95 m) dan jauh dari laut: Tx sedikit lebih tinggi dari Semarang/Yogya.
out['climate'] = {"site": "Surakarta (interpolasi IDW stasiun BMKG Semarang & Yogyakarta)", "monthly": monthly,
                  "n_days": int(cl.date.notna().sum()),
                  "years": [int(cl.date.dt.year.min()), int(cl.date.dt.year.max())]}
out['sources']['climate'] = 'kaggle: greegtitan/indonesia-climate (BMKG daily)'

# 2) Radiasi matahari harian Jakarta (Open-Meteo) → energi panel surya halte
aw = pd.read_csv(f'{D}/asia-daily-weather-and-air-quality-2023-2026/asia_daily_weather_air_quality_2023_2026.csv')
jk = aw[aw.city_name == 'Jakarta'].copy()
jk['date'] = pd.to_datetime(jk.date)
jk['month'] = jk.date.dt.month
rad = jk.groupby('month')['shortwave_radiation_sum_mj_m2'].mean()  # MJ/m²/hari
psh = (rad / 3.6).round(2)  # peak sun hours (kWh/m²/hari)
app = jk.groupby('month')['apparent_temperature_max_c'].mean().round(1)
out['solar_resource'] = {"site": "Jakarta (proksi Jawa)", "peak_sun_hours_by_month": psh.tolist(),
                         "apparent_tmax_by_month": app.tolist(), "n_days": int(len(jk))}
out['sources']['solar_resource'] = 'kaggle: houjihao/asia-daily-weather-and-air-quality-2023-2026'

# 3) Kinerja PV: hubungan iradiasi → daya DC, suhu modul → derating (data inverter nyata)
g = pd.read_csv(f'{D}/solar-power-generation-data/Plant_1_Generation_Data.csv')
ws = pd.read_csv(f'{D}/solar-power-generation-data/Plant_1_Weather_Sensor_Data.csv')
g['DATE_TIME'] = pd.to_datetime(g.DATE_TIME, format='%d-%m-%Y %H:%M')
ws['DATE_TIME'] = pd.to_datetime(ws.DATE_TIME)
gp = g.groupby('DATE_TIME').AC_POWER.sum().reset_index()
m = gp.merge(ws, on='DATE_TIME')
m = m[m.IRRADIATION > 0.05]
cap = m.AC_POWER.quantile(0.99) / m.IRRADIATION.quantile(0.99)
m['pr'] = m.AC_POWER / (m.IRRADIATION * cap)
# derating per °C suhu modul (regresi pr ~ suhu modul)
k_temp, b_temp = np.polyfit(m.MODULE_TEMPERATURE, m.pr, 1)
# suhu modul ~ ambient + c × iradiasi
c_mod = float(np.polyfit(m.IRRADIATION, m.MODULE_TEMPERATURE - m.AMBIENT_TEMPERATURE, 1)[0])
out['pv'] = {"temp_coeff_per_C": round(float(k_temp / b_temp), 4), "module_heating_C_per_kWm2": round(c_mod, 1),
             "n_samples": int(len(m))}
out['sources']['pv'] = 'kaggle: anikannal/solar-power-generation-data (Plant 1, India)'

# 4) Kenyamanan termal tropis: regresi Thermal Sensation Vote (−3..+3)
#    TSV = a + b·Ta + c·RH + d·ln(1+v)  — subset iklim Köppen A (Af/Am/Aw)
th = pd.read_csv(f'{D}/ashrae-global-thermal-comfort-database-ii/ashrae_db2.01.csv', low_memory=False,
                 usecols=['Koppen climate classification', 'Thermal sensation', 'Air temperature (C)',
                          'Relative humidity (%)', 'Air velocity (m/s)'])
th = th[th['Koppen climate classification'].isin(['Af', 'Am', 'Aw'])].dropna()
th = th[(th['Air velocity (m/s)'] < 5) & th['Relative humidity (%)'].between(5, 100)]
X = np.column_stack([np.ones(len(th)), th['Air temperature (C)'], th['Relative humidity (%)'],
                     np.log1p(th['Air velocity (m/s)'])])
y = th['Thermal sensation'].values
coef, *_ = np.linalg.lstsq(X, y, rcond=None)
pred = X @ coef
r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
neutral = float((0 - coef[0] - coef[2] * 60 - coef[3] * np.log1p(0.1)) / coef[1])
out['comfort'] = {"model": "TSV = a + b*Ta + c*RH + d*ln(1+v)",
                  "a": round(float(coef[0]), 4), "b": round(float(coef[1]), 4),
                  "c": round(float(coef[2]), 5), "d": round(float(coef[3]), 4),
                  "r2": round(float(r2), 3), "n": int(len(th)),
                  "neutral_temp_RH60_still_air": round(neutral, 1)}
out['sources']['comfort'] = 'kaggle: claytonmiller/ashrae-global-thermal-comfort-database-ii (Köppen A)'

with open(os.path.join(ROOT, 'calibration', 'calibration.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
with open(os.path.join(ROOT, 'js', 'calibration.js'), 'w', encoding='utf-8') as f:
    f.write('// Dihasilkan otomatis oleh calibration/calibrate.py — jangan edit manual.\n')
    f.write('window.AG_CAL = ' + json.dumps(out, ensure_ascii=False) + ';\n')

print(json.dumps({k: v for k, v in out.items() if k != 'sources'}, indent=1)[:2500])
