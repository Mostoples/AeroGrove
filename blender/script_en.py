"""Naskah video AeroGrove dalam Bahasa Inggris (dipakai edit.py)."""
import os
from edit import (seg_shot, seg_card, lower_third, card_title, card_case, card_layers, card_team, card_credits,
                  card_app, card_logo, assemble, bg, wrap, F, TMP, OUT, HERE, W, H, G100, G300, G500, G700, G900,
                  SANS, SANS_B, SERIF, TITLE_EN, ImageDraw)

MODULAR = [
    ('One standard 1 x 1 m cassette', 'Each module holds 3 x 3 terracotta-coir tubes in a bamboo frame, with its own drip line and DC fan.'),
    ('Even, repeatable greenery', 'The same planting pattern in every cassette: 5 planted tubes and 4 open tubes for airflow.'),
    ('Quick-lock assembly', 'Corner bolts join cassettes in any W x H grid. A bus stop is 6 x 2 = 12 modules.'),
    ('Plug-in utilities', 'A shared water manifold on top and a 12 V DC bus from the solar roof and battery.'),
    ('Easy maintenance', 'Swap a single module for cleaning or replanting without dismantling the wall.'),
    ('Scales to any site', 'Bus stops, parks, school yards, markets: add modules wherever people wait and gather.'),
]
UHI = [
    ('Evaporative cooling', 'Water evaporating from porous terracotta absorbs heat (about 2.45 MJ per kg), cooling the air that passes through.'),
    ('Shade', 'The solar roof blocks direct sun on people and pavement, so hard surfaces store less heat.'),
    ('Evapotranspiration & greening', 'Living plants add transpiration cooling and cover hard, heat-absorbing surfaces.'),
    ('No waste heat', 'Solar DC fans instead of air conditioners: no compressor heat is dumped into the street.'),
    ('Low-carbon materials', 'Local terracotta, coconut coir and bamboo replace concrete and metal panels.'),
    ('A network of cool spots', 'Repeated along bus corridors, parks and schools, the modules form distributed cool islands.'),
]


def card_points(name, kicker, title, items, dark=False, foot=None):
    im = bg(dark); d = ImageDraw.Draw(im)
    fg, fg2, acc = ('white', G100, G300) if dark else (G900, (70, 100, 88), G700)
    d.text((140, 110), kicker.upper(), font=F(SANS_B, 28), fill=acc)
    d.text((140, 155), title, font=F(SERIF, 62), fill=fg)
    cols = 2; cw = (W - 280 - 60) // cols
    for i, (head, body) in enumerate(items):
        x = 140 + (i % cols) * (cw + 60); y = 290 + (i // cols) * 220
        d.rounded_rectangle((x, y, x + 64, y + 64), 18, fill=G500)
        d.text((x + 32, y + 32), str(i + 1), font=F(SANS_B, 32), fill='white', anchor='mm')
        d.text((x + 90, y + 2), head, font=F(SANS_B, 32), fill=fg)
        yy = y + 50
        for l in wrap(d, body, F(SANS, 26), cw - 100):
            d.text((x + 90, yy), l, font=F(SANS, 26), fill=fg2); yy += 36
    if foot: d.text((W // 2, H - 60), foot, font=F(SANS, 24), fill=acc, anchor='mm')
    p = os.path.join(TMP, name + '.png'); im.convert('RGB').save(p); return p


def showreel():
    S = [seg_shot('sr_logo', 'LOGO_intro', 6.5),
         seg_shot('sr1', 'A01_establish', 4.0),
         seg_shot('sr2', 'A02_orbit', 4.0, start=0.5, speed=1.2),
         seg_shot('sr3', 'S04_modular', 4.5, overlay=lower_third('o_sr3', 'Modular', '1 x 1 m plug-and-play cassettes')),
         seg_shot('sr4', 'A03_modules', 3.5, speed=1.2, overlay=lower_third('o_sr4', 'Living layer', 'Even, aromatic vertical greenery')),
         seg_shot('sr5', 'S03_explode', 4.0, start=0.2, overlay=lower_third('o_sr5', 'Multi-layer', 'Terracotta · Bamboo · Plants · Fan')),
         seg_shot('sr6', 'A05_airflow', 3.5, speed=1.2, overlay=lower_third('o_sr6', 'Passive cooling', 'Cooler air for people waiting')),
         seg_shot('sr7', 'A04_backfan', 3.0, speed=1.3),
         seg_shot('sr8', 'A06_roof', 3.0, speed=1.3, overlay=lower_third('o_sr8', 'Energy independent', 'Solar roof + battery')),
         seg_shot('sr9', 'B03_orbit', 3.0, speed=1.3),
         seg_shot('sr10', 'C02_corridor', 3.0, speed=1.3),
         seg_shot('sr11', 'A07_wide_bus', 4.0),
         seg_card('sr_end', card_logo('c_sr_end', TITLE_EN, 'aero-grove.web.app'), 5)]
    assemble(S, os.path.join(OUT, 'AeroGrove_Showreel.mp4'), 'upbeat')


def profile():
    LT = lower_third
    S = [seg_shot('p_logo', 'LOGO_intro', 6.5),
         seg_card('p_open', card_title('c_p_open', 'Company Profile', 'AeroGrove', TITLE_EN, extra='SMA Negeri 1 Surakarta · SMA Negeri 7 Surakarta'), 6),
         seg_shot('p1', 'A07_wide_bus', 5, overlay=LT('o_p1', 'The problem', 'Tropical cities are getting hotter',
                  'Daily maximum temperature in Surakarta averages 31-33 °C (BMKG 2010-2020); in big Javanese cities it can feel like 35-39 °C.')),
         seg_shot('p2', 'A01_establish', 5, overlay=LT('o_p2', 'Urban Heat Island', 'Bus stops: hot, exposed, no cooling',
                  'Asphalt and concrete store heat, while commuters have nowhere cool to wait.')),
         seg_shot('p3', 'S01_turntable', 5, overlay=LT('o_p3', 'The solution', 'AeroGrove: an eco-modular cooling wall',
                  'Passive evaporative cooling with natural materials and plants, powered by the sun.')),
         seg_card('p_layers', card_layers('c_layers'), 6),
         seg_shot('p4', 'S03_explode', 5, overlay=LT('o_p4', 'Multi-layer', 'Fan · terracotta tubes · bamboo · plants')),
         seg_card('p_modular', card_points('c_modular', 'Modularity', 'Modular by design: 1 x 1 m cassettes', MODULAR), 8),
         seg_shot('p5', 'S04_modular', 5, overlay=LT('o_p5', 'Modularity', 'Installed module by module',
                  'Twelve identical 1 x 1 m cassettes form a 6 x 2 m bus-stop wall.')),
         seg_shot('p6', 'A04_backfan', 5, overlay=LT('o_p6', 'How it works', 'A water curtain flows like rain',
                  'A DC fan behind every module pushes air through the wet terracotta-coir tubes.')),
         seg_shot('p7', 'A05_airflow', 5, overlay=LT('o_p7', 'Result', 'Outlet air about 4-5 °C cooler',
                  'Wet-bulb model estimate at 33 °C / 60% RH, to be validated by field measurement.')),
         seg_shot('p8', 'A06_roof', 5, overlay=LT('o_p8', 'Energy', 'Solar roof + battery + warm light',
                  'About 5.3 peak sun hours per day on Java (Open-Meteo 2023-2026).')),
         seg_card('p_uhi', card_points('c_uhi', 'Urban Heat Island strategy', 'How AeroGrove helps cool the city', UHI, dark=True,
                  foot='Cooling figures are model estimates calibrated with BMKG, Open-Meteo and ASHRAE data.'), 8),
         seg_card('p_case1', card_case('c_case1', 1, 'City Bus Stop', 'A bus stop on a main Surakarta corridor: an open waiting area with high sun exposure.',
                  ['6 x 2 modular cooling wall behind the bench', 'Solar roof + warm-light LEDs', 'Lavender & peppermint scent while waiting']), 5),
         seg_shot('p9', 'A02_orbit', 5),
         seg_shot('p10', 'A08_people', 4.5, overlay=LT('o_p10', 'Case study 01', 'A more comfortable wait for the bus')),
         seg_shot('p11', 'A03_modules', 4.5),
         seg_card('p_case2', card_case('c_case2', 2, 'City Park', 'A shaded pavilion in a public park: a cool resting point for visitors.',
                  ['Blends into the green landscape', 'Seating with a cool breeze', 'Aromatic-plant education']), 5),
         seg_shot('p12', 'B01_establish', 4.5),
         seg_shot('p13', 'B02_walk', 4.5, overlay=LT('o_p13', 'Case study 02', 'A cool spot in the middle of the park')),
         seg_shot('p14', 'B04_detail', 4.5),
         seg_card('p_case3', card_case('c_case3', 3, 'School Yard', 'A corridor of AeroGrove walls in a school courtyard for outdoor activities.',
                  ['Three 5 x 2 module walls form a cool corridor', 'Hands-on renewable-energy learning', 'Supports green-school programmes']), 5),
         seg_shot('p15', 'C01_establish', 4.5),
         seg_shot('p16', 'C02_corridor', 4.5, overlay=LT('o_p16', 'Case study 03', 'A cool corridor for students')),
         seg_shot('p17', 'C03_students', 4),
         seg_card('p_app', card_app('c_app', os.path.join(HERE, 'tex', 'app_dashboard.png')), 6),
         seg_card('p_team', card_team('c_team'), 6),
         seg_shot('p18', 'S02_front', 4.5),
         seg_card('p_credit', card_credits('c_credit'), 5, zoom=False),
         seg_card('p_end', card_logo('c_p_end', 'Cool air from nature, for tropical public spaces.', 'aero-grove.web.app'), 5)]
    assemble(S, os.path.join(OUT, 'AeroGrove_CompanyProfile.mp4'), 'calm')


if __name__ == '__main__':
    import sys
    w = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if w == 'cards':
        print(card_points('t8', 'Modularity', 'Modular by design: 1 x 1 m cassettes', MODULAR))
        print(card_points('t9', 'Urban Heat Island strategy', 'How AeroGrove helps cool the city', UHI, dark=True, foot='Cooling figures are model estimates.'))
        print(card_layers('t2')); print(card_case('t5', 1, 'City Bus Stop', 'desc', ['a'])); print(card_app('t7', os.path.join(HERE, 'tex', 'app_dashboard.png')))
    if w in ('showreel', 'all'): showreel()
    if w in ('profile', 'all'): profile()
