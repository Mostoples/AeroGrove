"""English voice-over for the AeroGrove company profile (edge-tts neural voice).
Writes assets/vo/<id>.mp3 and assets/vo/vo.json with per-word timings for captions.
  python tools/make_vo.py
"""
import asyncio, json, os, subprocess
import edge_tts
FFPROBE = r'C:\Users\mosto\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin\ffprobe.exe'

VOICE, RATE = 'en-US-AndrewNeural', '-4%'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'assets', 'vo'); os.makedirs(OUT, exist_ok=True)

LINES = [
    ('intro',    'This is AeroGrove: an eco-modular cooling wall for tropical public spaces.'),
    ('problem',  'Our cities are getting hotter. In Surakarta, daily highs average thirty-one to thirty-three degrees Celsius.'),
    ('uhi',      'Asphalt and concrete trap that heat. This is the urban heat island, and people waiting at bus stops feel it first.'),
    ('solution', 'AeroGrove cools the air passively, with natural materials, living plants and the power of the sun.'),
    ('how1',     'A solar fan pulls hot air through a wet coconut-coir mat and porous terracotta tubes, kept moist by a falling curtain of water.'),
    ('how2',     'As the water evaporates, it absorbs heat, and the air comes out about four to five degrees cooler.'),
    ('layers',   'Four layers work together: the fan, the wet terracotta tubes, a bamboo frame, and aromatic plants.'),
    ('mod1',     'Everything is built from one standard cassette, one metre by one metre.'),
    ('mod2',     'Each cassette holds nine terracotta tubes, a wet coir mat, a bamboo frame, its own drip line and a small DC fan.'),
    ('mod3',     'Five tubes are planted in the same pattern, so the greenery stays even across the whole wall.'),
    ('mod4',     'Corner bolts lock the cassettes together, and water and twelve-volt power simply plug in.'),
    ('assemble', 'A bus stop uses twelve modules, six wide and two high. Any single module can be swapped out for maintenance.'),
    ('result',   'The result is a cooler, fresher breeze, gently scented with lavender and peppermint.'),
    ('energy',   'The solar roof powers the system and adds shade, with a battery for the evening.'),
    ('uhi0',     'So how does AeroGrove fight the urban heat island?'),
    ('uhi1',     'Shade keeps the sun off people and pavement.'),
    ('uhi2',     'Evaporation and living plants pull heat out of the air.'),
    ('uhi3',     'And with no air conditioner, no waste heat is pushed into the street.'),
    ('uhi4',     'Repeated across bus stops, parks and schools, AeroGrove builds a network of cool spots across the city.'),
    ('case1',    'Case study one: a city bus stop, where commuters wait in the open sun.'),
    ('case2',    'Case study two: a pavilion in a city park, a cool place to rest.'),
    ('case3',    'Case study three: a school yard, where three walls form a cool corridor for students.'),
    ('app',      'A web app monitors temperature, humidity and solar power, and controls every module.'),
    ('team',     'AeroGrove is developed by students of SMA Negeri 1 and SMA Negeri 7 Surakarta.'),
    ('outro',    'AeroGrove. Cool air from nature, for tropical public spaces.'),
]


async def one(i, text):
    mp3 = os.path.join(OUT, f'{i}.mp3')
    com = edge_tts.Communicate(text, VOICE, rate=RATE, boundary='WordBoundary')
    words = []
    with open(mp3, 'wb') as f:
        async for ch in com.stream():
            if ch['type'] == 'audio':
                f.write(ch['data'])
            elif ch['type'] == 'WordBoundary':
                s = ch['offset'] / 1e7; d = ch['duration'] / 1e7
                words.append({'text': ch['text'], 'start': round(s, 3), 'end': round(s + d, 3)})
    dur = float(subprocess.run([FFPROBE, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp3],
                               capture_output=True, text=True).stdout.strip())
    return {'id': i, 'text': text, 'src': f'assets/vo/{i}.mp3', 'duration': round(dur, 3), 'words': words}


async def main():
    res = [await one(i, t) for i, t in LINES]
    json.dump(res, open(os.path.join(OUT, 'vo.json'), 'w', encoding='utf-8'), indent=1)
    for r in res:
        print(f"{r['id']:9s} {r['duration']:5.2f}s  {len(r['words'])} words")
    print('total', round(sum(r['duration'] for r in res), 1))

asyncio.run(main())
