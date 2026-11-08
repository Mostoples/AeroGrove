"""Gambar ilmiah untuk paper AeroGrove (dihitung dari data & model; tanpa angka karangan).
  python paper/figures.py  →  paper/fig/*.png  + paper/fig/numbers.json (angka yang dikutip di teks)
"""
import json, math, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG = os.path.join(ROOT, 'paper', 'fig'); os.makedirs(FIG, exist_ok=True)
CAL = json.load(open(os.path.join(ROOT, 'calibration', 'calibration.json'), encoding='utf-8'))
plt.rcParams.update({'font.family': 'Arial', 'font.size': 9, 'axes.titlesize': 9.5, 'axes.labelsize': 9, 'legend.fontsize': 7.5,
                     'axes.spines.top': False, 'axes.spines.right': False, 'figure.dpi': 200, 'savefig.dpi': 300})
G = dict(g9='#0b3d2a', g7='#17694a', g5='#2fa873', g3='#94dcb7', terra='#c4693a', sun='#f2b632', water='#3fa9d9', grey='#7d8c85', red='#d9483b')
N = {}


# ---------------------------------------------------------------- model (identik dengan paper Bab 3)
def esat(T): return 0.6108 * np.exp(17.27 * T / (T + 237.3))                      # kPa (Tetens/Magnus)
def wetbulb(T, RH):                                                               # Stull 2011
    return (T * np.arctan(0.151977 * np.sqrt(RH + 8.313659)) + np.arctan(T + RH) - np.arctan(RH - 1.676331)
            + 0.00391838 * RH ** 1.5 * np.arctan(0.023101 * RH) - 4.686035)
def eff(fan, plants=5, eps0=0.80, k=0.25, kp=0.008):                              # efektivitas lapisan basah
    return np.minimum(eps0 - k * fan / 100 + kp * plants, 0.85)
def outlet(T, RH, fan=60):
    Tw = wetbulb(T, RH); e = eff(fan); To = T - e * (T - Tw)
    eo = RH / 100 * esat(T) + 0.066 * (T - To)
    return To, np.minimum(100, eo / esat(To) * 100), Tw
def tsv(T, RH, v):
    c = CAL['comfort']; return c['a'] + c['b'] * T + c['c'] * RH + c['d'] * np.log1p(v)
def airflow(fan): return 0.10 + 0.50 * fan / 100                                  # m³/s per kaset (estimasi kurva kipas-hambatan)
def airspeed(fan): return 0.2 + 1.3 * fan / 100


# ---------------------------------------------------------------- Fig A: klimatologi Surakarta (BMKG)
m = pd.DataFrame(CAL['climate']['monthly']); mon = ['J', 'F', 'M', 'A', 'M', 'J', 'J', 'A', 'S', 'O', 'N', 'D']
fig, ax = plt.subplots(figsize=(5.4, 2.2))
x = np.arange(12)
ax.fill_between(x, m.Tn, m.Tx, color=G['terra'], alpha=.18, label='Daily range (Tn–Tx)')
ax.plot(x, m.Tx, 'o-', color=G['terra'], ms=3, lw=1.6, label='Tmax'); ax.plot(x, m.Tavg, 's-', color=G['g7'], ms=3, lw=1.4, label='Tmean'); ax.plot(x, m.Tn, '^-', color=G['grey'], ms=3, lw=1.2, label='Tmin')
ax.set_xticks(x, mon); ax.set_ylabel('Air temperature (°C)'); ax.set_ylim(20, 36)
ax2 = ax.twinx(); ax2.bar(x, m.RH_avg, color=G['water'], alpha=.22, width=.6, label='RH'); ax2.set_ylim(40, 100); ax2.set_ylabel('Relative humidity (%)'); ax2.spines['top'].set_visible(False)
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, ncol=5, loc='upper center', bbox_to_anchor=(.5, 1.18), frameon=False)
ax.set_zorder(ax2.get_zorder() + 1); ax.patch.set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_climate.png')); plt.close(fig)
N['clim_Tx_min'], N['clim_Tx_max'] = float(m.Tx.min()), float(m.Tx.max()); N['clim_RH_min'], N['clim_RH_max'] = float(m.RH_avg.min()), float(m.RH_avg.max())
N['clim_days'] = CAL['climate']['n_days']; N['clim_years'] = CAL['climate']['years']

# ---------------------------------------------------------------- Fig B: peta kinerja ΔT(T, RH)
T = np.linspace(26, 40, 141); RH = np.linspace(30, 95, 131); TT, RR = np.meshgrid(T, RH)
To, RHo, Tw = outlet(TT, RR, 60); dT = TT - To
fig, axs = plt.subplots(1, 2, figsize=(6.0, 2.5))
c0 = axs[0].contourf(TT, RR, dT, levels=np.arange(0, 11, 1), cmap='YlGnBu'); fig.colorbar(c0, ax=axs[0], label='ΔT = Tin − Tout (°C)')
cs = axs[0].contour(TT, RR, dT, levels=[2, 4, 6, 8], colors='k', linewidths=.5); axs[0].clabel(cs, fmt='%d °C', fontsize=6.5)
# kondisi Surakarta per bulan (siang: Tmax, RH sore ≈ dari tekanan uap tetap)
for i, r in m.iterrows():
    e = r.RH_avg / 100 * esat(r.Tavg); rh_aft = e / esat(r.Tx) * 100
    axs[0].plot(r.Tx, rh_aft, 'o', color=G['terra'], ms=3)
axs[0].set_xlabel('Intake air temperature (°C)'); axs[0].set_ylabel('Intake RH (%)'); axs[0].set_title('(a) Cooling potential, fan 60 %')
tsv_in = tsv(TT, RR, 0.1); tsv_out = tsv(To, RHo, airspeed(60))
c1 = axs[1].contourf(TT, RR, tsv_in - tsv_out, levels=np.linspace(0, 2.4, 13), cmap='Greens'); fig.colorbar(c1, ax=axs[1], label='ΔTSV (improvement)')
axs[1].set_xlabel('Intake air temperature (°C)'); axs[1].set_title('(b) Thermal-sensation improvement')
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_performance_map.png')); plt.close(fig)
To33, RHo33, Tw33 = outlet(33.0, 60.0, 60)
N['ref_case'] = dict(T=33.0, RH=60.0, Tw=round(float(Tw33), 2), Tout=round(float(To33), 2), dT=round(33 - float(To33), 2), RHout=round(float(RHo33), 1), eps=round(float(eff(60)), 3))

# ---------------------------------------------------------------- Fig C: simulasi diurnal (April, halte, kebijakan AI)
mo = 3; c = CAL['climate']['monthly'][mo]; psh = CAL['solar_resource']['peak_sun_hours_by_month'][mo]
hrs = np.arange(0, 24, 0.25); Ta, RHa, Gs = [], [], []
for h in hrs:
    ph = (1 - math.cos(math.pi * (h - 6) / 8)) / 2 if 6 <= h <= 14 else (1 + math.cos(math.pi * ((h - 14 + 24) % 24) / 16)) / 2
    t = c['Tn'] + (c['Tx'] - c['Tn']) * ph + 1.2 * ph                              # +1,2 °C pemanasan aspal halte
    e = c['RH_avg'] / 100 * esat(c['Tavg']); Ta.append(t); RHa.append(min(97, e / esat(t) * 100))
    Gs.append(psh * math.pi / 24 * math.sin(math.pi * (h - 6) / 12) if 6 < h < 18 else 0)
Ta, RHa, Gs = map(np.array, (Ta, RHa, Gs))
fan = np.zeros_like(Ta); pump = np.zeros_like(Ta, bool)
for i in range(len(hrs)):
    if Ta[i] > 26.5 or tsv(Ta[i], RHa[i], .1) > .3:
        pump[i] = True
        for f in range(20, 101, 10):
            To_, RHo_, _ = outlet(Ta[i], RHa[i], f)
            if tsv(To_, RHo_, airspeed(f)) <= 0.5: fan[i] = f; break
        else: fan[i] = 100
    else: fan[i] = 20 if (hrs[i] < 6 or hrs[i] >= 18) else 30
Tout = np.where(pump, outlet(Ta, RHa, fan)[0], Ta - 0.1)
RHout = np.where(pump, outlet(Ta, RHa, fan)[1], RHa)
tsv_without = tsv(Ta, RHa, .1); tsv_with = tsv(Tout, RHout, airspeed(fan))
PV_WP, beta, kmod = 660, CAL['pv']['temp_coeff_per_C'], CAL['pv']['module_heating_C_per_kWm2']
Ppv = PV_WP * Gs * (1 + beta * (Ta + kmod * Gs - 25)) * 0.86                      # rugi sistem 14 %
FAN_W, NMOD = 40.0, 12
Pload = NMOD * FAN_W * (fan / 100) ** 3 + pump * 18 + ((hrs >= 18) | (hrs < 6)) * 24 + 3
fig, axs = plt.subplots(2, 1, figsize=(5.6, 3.6), sharex=True, gridspec_kw={'height_ratios': [1.3, 1]})
axs[0].plot(hrs, Ta, color=G['terra'], lw=1.8, label='Ambient (bus stop)'); axs[0].plot(hrs, Tout, color=G['g5'], lw=2, label='AeroGrove outlet')
axs[0].fill_between(hrs, Tout, Ta, where=Ta > Tout, color=G['g3'], alpha=.35, label='Cooling ΔT')
axs[0].set_ylabel('Temperature (°C)')
a2 = axs[0].twinx(); a2.plot(hrs, tsv_without, '--', color=G['red'], lw=1, label='TSV without'); a2.plot(hrs, tsv_with, '--', color=G['g9'], lw=1, label='TSV with')
a2.set_ylabel('TSV (–)'); a2.spines['top'].set_visible(False); a2.axhline(.5, color=G['grey'], lw=.5, ls=':')
h1, l1 = axs[0].get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels(); axs[0].legend(h1 + h2, l1 + l2, ncol=3, loc='upper left', frameon=False, fontsize=6.5)
axs[1].fill_between(hrs, 0, Ppv, color=G['sun'], alpha=.45, label='PV output'); axs[1].plot(hrs, Pload, color=G['g7'], lw=1.6, label='System load')
axs[1].bar(hrs, fan, width=.22, color=G['g3'], alpha=.0)
a3 = axs[1].twinx(); a3.step(hrs, fan, where='mid', color=G['water'], lw=1, label='Fan command (%)'); a3.set_ylim(0, 110); a3.set_ylabel('Fan (%)'); a3.spines['top'].set_visible(False)
axs[1].set_ylabel('Power (W)'); axs[1].set_xlabel('Local time (h)'); axs[1].set_xticks(range(0, 25, 3))
h1, l1 = axs[1].get_legend_handles_labels(); h2, l2 = a3.get_legend_handles_labels(); axs[1].legend(h1 + h2, l1 + l2, ncol=3, loc='upper left', frameon=False, fontsize=6.5)
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_diurnal.png')); plt.close(fig)
dt = 0.25
day = (hrs >= 7) & (hrs <= 17)
E_pv, E_load = float(np.sum(Ppv) * dt / 1000), float(np.sum(Pload) * dt / 1000)
mw = 1.2 * airflow(fan) * NMOD * 1005 * np.maximum(Ta - Tout, 0) / 2.45e6 * 3600   # kg/h (= L/h)
N['diurnal'] = dict(month='April', Tmax=round(float(Ta.max()), 1), dT_peak=round(float((Ta - Tout).max()), 2), dT_mean_day=round(float((Ta - Tout)[day].mean()), 2),
                    tsv_without_peak=round(float(tsv_without.max()), 2), tsv_with_peak=round(float(tsv_with.max()), 2),
                    E_pv_kWh=round(E_pv, 2), E_load_kWh=round(E_load, 2), water_L_day=round(float(np.sum(mw) * dt), 0), water_peak_Lh=round(float(mw.max()), 1),
                    Q_peak_kW=round(float((1.2 * airflow(fan) * NMOD * 1005 * (Ta - Tout)).max() / 1000), 2), fan_mean_day=round(float(fan[day].mean()), 0))

# ---------------------------------------------------------------- Fig D: regresi kenyamanan ASHRAE (tropis)
th = pd.read_csv(os.path.join(ROOT, 'data', 'ashrae-global-thermal-comfort-database-ii', 'ashrae_db2.01.csv'), low_memory=False,
                 usecols=['Koppen climate classification', 'Thermal sensation', 'Air temperature (C)', 'Relative humidity (%)', 'Air velocity (m/s)'])
th = th[th['Koppen climate classification'].isin(['Af', 'Am', 'Aw'])].dropna()
th = th[(th['Air velocity (m/s)'] < 5) & th['Relative humidity (%)'].between(5, 100)]
bins = np.arange(20, 36, 1); th['bin'] = pd.cut(th['Air temperature (C)'], bins)
th['vb'] = np.where(th['Air velocity (m/s)'] < 0.3, 'v < 0.3 m/s', 'v ≥ 0.3 m/s')
fig, ax = plt.subplots(figsize=(4.6, 2.5))
for vb, col in (('v < 0.3 m/s', G['terra']), ('v ≥ 0.3 m/s', G['g5'])):
    g = th[th.vb == vb].groupby('bin', observed=True)['Thermal sensation'].agg(['mean', 'sem', 'count'])
    g = g[g['count'] >= 30]; xc = [b.mid for b in g.index]
    ax.errorbar(xc, g['mean'], yerr=1.96 * g['sem'], fmt='o', ms=3.5, color=col, capsize=2, lw=.8, label=f'Observed mean ±95% CI ({vb})')
tt = np.linspace(20, 35, 50)
ax.plot(tt, tsv(tt, 70, 0.1), color=G['terra'], lw=1.4, label='Model, v = 0.1 m/s'); ax.plot(tt, tsv(tt, 70, 1.0), color=G['g7'], lw=1.4, label='Model, v = 1.0 m/s')
ax.axhspan(-0.5, 0.5, color=G['g3'], alpha=.2, lw=0); ax.text(20.3, 0.05, 'neutral band', fontsize=6.5, color=G['g7'])
ax.set_xlabel('Air temperature (°C)'); ax.set_ylabel('Thermal sensation vote'); ax.legend(frameon=False, fontsize=6.3, loc='upper left')
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_comfort.png')); plt.close(fig)
N['comfort'] = CAL['comfort']; N['comfort']['n_used'] = int(len(th))
N['comfort']['dTSV_per_ms_at_1'] = round(float(tsv(30, 70, 0.1) - tsv(30, 70, 1.0)), 3)

# ---------------------------------------------------------------- Fig E: sensitivitas kipas & jumlah modul
fans = np.arange(10, 101, 5)
fig, axs = plt.subplots(1, 2, figsize=(6.0, 2.3))
for (Tc, Rc, col) in ((33, 60, G['terra']), (35, 50, G['red']), (31, 75, G['water'])):
    To_, _, _ = outlet(Tc, Rc, fans); axs[0].plot(fans, Tc - To_, color=col, lw=1.6, label=f'{Tc} °C / {Rc} %RH')
ax0b = axs[0].twinx(); ax0b.plot(fans, airflow(fans), ':', color=G['g9'], lw=1.2, label='Airflow per cassette'); ax0b.set_ylabel('Airflow (m³/s)'); ax0b.spines['top'].set_visible(False)
axs[0].set_xlabel('Fan command (%)'); axs[0].set_ylabel('ΔT (°C)'); axs[0].set_title('(a) Effectiveness–airflow trade-off')
h1, l1 = axs[0].get_legend_handles_labels(); h2, l2 = ax0b.get_legend_handles_labels(); axs[0].legend(h1 + h2, l1 + l2, frameon=False, fontsize=6, loc='upper center', bbox_to_anchor=(.5, -.28), ncol=2)
mods = np.arange(1, 31)
To_, _, _ = outlet(33, 60, 60)
Q = 1.2 * airflow(60) * mods * 1005 * (33 - To_) / 1000
W = mods * FAN_W * .6 ** 3 + 18
axs[1].plot(mods, Q, color=G['g5'], lw=1.8, label='Sensible cooling (kW)')
ax1b = axs[1].twinx(); ax1b.plot(mods, Q * 1000 / W, '--', color=G['terra'], lw=1.4, label='COP_fan = Q / P_el'); ax1b.set_ylabel('COP (–)'); ax1b.spines['top'].set_visible(False)
axs[1].set_xlabel('Number of 1 × 1 m cassettes'); axs[1].set_ylabel('Q (kW)'); axs[1].set_title('(b) Modular scaling at 33 °C / 60 %')
axs[1].axvline(12, color=G['grey'], lw=.6, ls=':'); axs[1].text(12.5, Q.max() * .05, 'bus stop (6×2)', fontsize=6.3, color=G['grey'])
h1, l1 = axs[1].get_legend_handles_labels(); h2, l2 = ax1b.get_legend_handles_labels(); axs[1].legend(h1 + h2, l1 + l2, frameon=False, fontsize=6.3, loc='center right')
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_sensitivity.png')); plt.close(fig)
N['scale12'] = dict(Q_kW=round(float(Q[11]), 2), P_el_W=round(float(W[11]), 1), COP=round(float(Q[11] * 1000 / W[11]), 1), airflow_m3s=round(float(airflow(60) * 12), 2))

# ---------------------------------------------------------------- Fig F: RLS + deteksi anomali (uji sintetis)
rng = np.random.default_rng(7); n = 300; x_dep = 6 + 1.5 * np.sin(np.arange(n) / 25) + rng.normal(0, .2, n)
eps_true = np.where(np.arange(n) < 180, 0.66, 0.30); y = eps_true * x_dep + rng.normal(0, .15, n)
lam, P, e = 0.96, 1.0, 0.6; est = []; base = None; flag_at = None
for k in range(n):
    Kk = P * x_dep[k] / (lam + x_dep[k] * P * x_dep[k]); e += Kk * (y[k] - e * x_dep[k]); P = (P - Kk * x_dep[k] * P) / lam; est.append(e)
    if k == 24: base = float(np.mean(est[:25]))
    if base and flag_at is None and e < 0.6 * base: flag_at = k
fig, ax = plt.subplots(figsize=(4.8, 2.1))
ax.plot(eps_true, color=G['grey'], lw=1, ls='--', label='True ε (fault injected at k = 180)'); ax.plot(est, color=G['g7'], lw=1.6, label=r'RLS estimate $\hat{arepsilon}$ (λ = 0.96)')
ax.axhline(0.6 * base, color=G['red'], lw=.8, ls=':', label=r'Anomaly threshold $0.6\,\hat{arepsilon}_0$'); ax.axvline(flag_at, color=G['red'], lw=.8)
ax.text(flag_at + 4, .72, f'alarm at k = {flag_at}\n(Δk = {flag_at - 180} samples)', fontsize=6.5, color=G['red'])
ax.set_xlabel('Telemetry sample k (10 s interval)'); ax.set_ylabel('Effectiveness ε'); ax.set_ylim(0, .95); ax.legend(frameon=False, fontsize=6.3, loc='lower left')
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_rls.png')); plt.close(fig)
N['rls'] = dict(base=round(base, 3), detect_k=int(flag_at), delay_samples=int(flag_at - 180), delay_s=int((flag_at - 180) * 10))


# ---------------------------------------------------------------- Fig G & H: diagram alir penelitian dan arsitektur AIoT
def box(ax, x, y, w, h, txt, fc, ec='none', fs=7, col='white', bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.012,rounding_size=0.025', fc=fc, ec=ec, lw=.8))
    ax.text(x + w / 2, y + h / 2, txt, ha='center', va='center', fontsize=fs, color=col, fontweight='bold' if bold else 'normal', wrap=True)
def arrow(ax, p1, p2, col=G['g9']):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle='-|>', mutation_scale=9, color=col, lw=1))

fig, ax = plt.subplots(figsize=(6.2, 2.6)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
stages = [('1. Problem &\nliterature', G['g9']), ('2. Concept &\nCAD design', G['g7']), ('3. Material\n(clay–coir, bamboo)', G['terra']),
          ('4. Data & model\ncalibration', G['g5']), ('5. AIoT system\n& digital twin', G['water']), ('6. Evaluation\n& case studies', G['sun'])]
for i, (t, c) in enumerate(stages):
    x = 0.01 + i * 0.165; box(ax, x, 0.58, 0.15, 0.3, t, c, fs=6.6, bold=True, col='white' if c != G['sun'] else G['g9'])
    if i < 5: arrow(ax, (x + 0.15, 0.73), (x + 0.165, 0.73))
outs = ['UHI at tropical\nbus stops', 'LibreCAD drawings\n1×1 m cassette', 'Porous tube spec\n(25–35 % porosity)', 'BMKG · Open-Meteo\nASHRAE DB II', 'ESP32 · Firebase\nRLS · anomaly AI', 'ΔT, ΔTSV, energy,\nwater, scaling']
for i, t in enumerate(outs):
    x = 0.01 + i * 0.165; box(ax, x, 0.1, 0.15, 0.32, t, '#eef7f1', ec=G['g3'], fs=6.2, col=G['g9'])
    arrow(ax, (x + 0.075, 0.58), (x + 0.075, 0.42), G['g5'])
fig.savefig(os.path.join(FIG, 'fig_framework.png'), bbox_inches='tight'); plt.close(fig)

fig, ax = plt.subplots(figsize=(6.2, 2.7)); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis('off')
box(ax, 0.01, 0.55, 0.2, 0.38, 'Sensing layer\nSHT31 intake/outlet\nultrasonic tank level\nINA219 PV power\nfan tachometer', G['g7'], fs=6.4)
box(ax, 0.01, 0.07, 0.2, 0.38, 'Actuation layer\nPWM DC fans (25 kHz)\npump relay\n3000 K LED driver', G['terra'], fs=6.4)
box(ax, 0.29, 0.3, 0.17, 0.4, 'ESP32 edge node\nlocal fallback policy\n10 s telemetry\nNTP time', G['g9'], fs=6.4)
box(ax, 0.54, 0.3, 0.18, 0.4, 'Firebase RTDB\nlatest / history / cmd\nuser-scoped rules\nAuth (email, Google)', G['water'], fs=6.4)
box(ax, 0.8, 0.6, 0.19, 0.33, 'AI services\nRLS ε learning\nEWMA anomaly\ncomfort-optimal policy', G['g5'], fs=6.4)
box(ax, 0.8, 0.08, 0.19, 0.4, 'AIoT Console\n3D digital twin (glTF)\nfleet map · alerts\n24 h schedule', G['sun'], fs=6.4, col=G['g9'])
for p1, p2 in (((0.21, 0.74), (0.29, 0.6)), ((0.29, 0.42), (0.21, 0.26)), ((0.46, 0.55), (0.54, 0.55)), ((0.54, 0.45), (0.46, 0.45)),
               ((0.72, 0.6), (0.8, 0.72)), ((0.8, 0.66), (0.72, 0.55)), ((0.72, 0.4), (0.8, 0.3)), ((0.8, 0.22), (0.72, 0.36))):
    arrow(ax, p1, p2)
ax.text(0.5, 0.78, 'Wi-Fi / HTTPS', fontsize=6.5, ha='center', color=G['g9']); ax.text(0.5, 0.18, 'telemetry ↑   commands ↓', fontsize=6.5, ha='center', color=G['g9'])
fig.savefig(os.path.join(FIG, 'fig_aiot.png'), bbox_inches='tight'); plt.close(fig)

# ---------------------------------------------------------------- Fig I: NTU — mengapa perlu matras sabut
def eps_ntu(delta_m, fan, a=400.0, area=0.84):
    V = airflow(fan); u = V / area; h = 20.0 * (u / 0.48) ** 0.6                  # W/m²K, korelasi ~u^0.6
    NTU = h * a * delta_m * area / (1.2 * V * 1005)
    return 1 - np.exp(-NTU), NTU
d = np.linspace(0, 0.2, 81)
Ai = 9 * math.pi * 0.234 * 0.30                                                   # luas basah dinding dalam 9 tabung
fig, ax = plt.subplots(figsize=(4.6, 2.2))
for f, col in ((30, G['g5']), (60, G['g7']), (100, G['terra'])):
    ax.plot(d * 1000, eps_ntu(d, f)[0], color=col, lw=1.7, label=f'Fan {f} %')
ntu_tube = 15 * Ai / (1.2 * airflow(60) * 1005); eps_tube = 1 - math.exp(-ntu_tube)
ax.axvline(100, color=G['grey'], ls=':', lw=.8); ax.text(103, .08, 'design δ = 100 mm', fontsize=6.5, color=G['grey'])
ax.scatter([0], [eps_tube], color=G['red'], s=16, zorder=5); ax.text(5, eps_tube + .03, f'open tubes only: ε ≈ {eps_tube:.2f}', fontsize=6.5, color=G['red'])
ax.set_xlabel('Wetted coir mat thickness δ (mm)'); ax.set_ylabel('Effectiveness ε (–)'); ax.set_ylim(0, 1); ax.legend(frameon=False, fontsize=6.5, loc='lower right')
fig.tight_layout(); fig.savefig(os.path.join(FIG, 'fig_ntu.png')); plt.close(fig)
N['ntu'] = dict(eps_tube=round(eps_tube, 3), ntu_tube=round(ntu_tube, 3), eps_100_60=round(float(eps_ntu(.1, 60)[0]), 3), ntu_100_60=round(float(eps_ntu(.1, 60)[1]), 2),
                eps_100_30=round(float(eps_ntu(.1, 30)[0]), 3), eps_40_60=round(float(eps_ntu(.04, 60)[0]), 3), model_eps_60=round(float(eff(60)), 3), model_eps_30=round(float(eff(30)), 3))

# curah hujan BMKG → potensi panen hujan atap
cl = pd.read_csv(os.path.join(ROOT, 'data', 'indonesia-climate', 'climate_data.csv'))
cl = cl[cl.station_id.isin([96835, 96839, 96851, 96859])].copy(); cl['RR'] = pd.to_numeric(cl.RR, errors='coerce'); cl.loc[cl.RR >= 8888, 'RR'] = np.nan
rr_mm_day = float(cl.groupby('station_id').RR.mean().mean())
N['rain'] = dict(mm_day=round(rr_mm_day, 2), mm_year=round(rr_mm_day * 365), roof_L_day=round(rr_mm_day * 7.6 * 3.0 * 0.8))

json.dump(N, open(os.path.join(FIG, 'numbers.json'), 'w'), indent=1)
print(json.dumps(N, indent=1))
