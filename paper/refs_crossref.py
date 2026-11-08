"""Verifikasi referensi lewat Crossref API: cari judul → ambil metadata resmi (penulis, jurnal, volume, halaman, DOI).
  python paper/refs_crossref.py  →  paper/refs.json
"""
import json, os, time, urllib.parse, urllib.request, difflib

Q = [
    ('oke1982', 'The energetic basis of the urban heat island', 'Oke'),
    ('santamouris2014', 'Cooling the cities – A review of reflective and green roof mitigation technologies to fight heat island and improve comfort in urban environments', 'Santamouris'),
    ('santamouris2017', 'Passive and active cooling for the outdoor built environment – Analysis and assessment of the cooling potential of mitigation technologies using performance data from 220 large scale projects', 'Santamouris'),
    ('stull2011', 'Wet-Bulb Temperature from Relative Humidity and Air Temperature', 'Stull'),
    ('camargo2005', 'Experimental performance of a direct evaporative cooler operating during summer in a Brazilian city', 'Camargo'),
    ('amer2015', 'A Review of Evaporative Cooling Technologies', 'Amer'),
    ('xuan2012', 'Research and application of evaporative cooling in China: A review (I) – Research', 'Xuan'),
    ('duan2012', 'Indirect evaporative cooling: Past, present and future potentials', 'Duan'),
    ('alsulaiman2002', 'Evaluation of the performance of local fibers in evaporative cooling', 'Al-Sulaiman'),
    ('liao2002', 'Wind tunnel modeling the system performance of alternative evaporative cooling pads in Taiwan region', 'Liao'),
    ('jain2007', 'Development and testing of two-stage evaporative cooler', 'Jain'),
    ('rawangkul2008', 'Performance analysis of a new sustainable evaporative cooling pad made from coconut coir', 'Rawangkul'),
    ('perez2011', 'Green vertical systems for buildings as passive systems for energy savings', 'Pérez'),
    ('alexandri2008', 'Temperature decreases in an urban canyon due to green walls and green roofs in diverse climates', 'Alexandri'),
    ('wong2010', 'Thermal evaluation of vertical greenery systems for building walls', 'Wong'),
    ('bowler2010', 'Urban greening to cool towns and cities: A systematic review of the empirical evidence', 'Bowler'),
    ('koc2018', 'Evaluating the cooling effects of green infrastructure: A systematic review of methods, indicators and data sources', 'Koc'),
    ('foldvary2018', 'Development of the ASHRAE Global Thermal Comfort Database II', 'Földváry'),
    ('dedear1998', 'Developing an adaptive model of thermal comfort and preference', 'de Dear'),
    ('hoppe1999', 'The physiological equivalent temperature – a universal index for the biometeorological assessment of the thermal environment', 'Höppe'),
    ('steadman1979', 'The Assessment of Sultriness. Part I: A Temperature-Humidity Index Based on Human Physiology and Clothing Science', 'Steadman'),
    ('vanderlugt2006', 'An environmental, economic and practical assessment of bamboo as a building material for supporting structures', 'van der Lugt'),
    ('sharma2015', 'Engineered bamboo for structural applications', 'Sharma'),
    ('koulivand2013', 'Lavender and the Nervous System', 'Koulivand'),
    ('moss2008', 'Modulation of cognitive performance and mood by aromas of peppermint and ylang-ylang', 'Moss'),
    ('cummings2020', 'Potted plants do not improve indoor air quality: a review and analysis of reported VOC removal efficiencies', 'Cummings'),
    ('skoplaki2009', 'On the temperature dependence of photovoltaic module electrical performance: A review of efficiency/power correlations', 'Skoplaki'),
    ('kumar2015', 'The rise of low-cost sensing for managing air pollution in cities', 'Kumar'),
    ('alduchov1996', 'Improved Magnus Form Approximation of Saturation Vapor Pressure', 'Alduchov'),
    ('ulpiani2019', 'Water mist spray for outdoor cooling: A systematic review of technologies, methods and impacts', 'Ulpiani'),
    ('basediya2013', 'Evaporative cooling system for storage of fruits and vegetables - a review', 'Basediya'),
    ('lanza2021', 'Heat-Moderating Effects of Bus Stop Shelters and Tree Shade on Public Transport Ridership', 'Lanza'),
    ('fraser2017', 'Transit system design and vulnerability of riders to heat', 'Fraser'),
    ('santamouris2015', 'Regulating the damaged thermostat of the cities—Status, impacts and mitigation challenges', 'Santamouris'),
    ('mora2017', 'Global risk of deadly heat', 'Mora'),
    ('gago2013', 'The city and urban heat islands: A review of strategies to mitigate adverse effects', 'Gago'),
    ('manteghi2015', 'Water bodies an urban microclimate: a review', 'Manteghi'),
    ('nishimura1998', 'Novel water facilities for creation of comfortable urban micrometeorology', 'Nishimura'),
    ('ljung1983', 'Theory and Practice of Recursive Identification', 'Ljung'),
    ('chandola2009', 'Anomaly detection: A survey', 'Chandola'),
    ('gubbi2013', 'Internet of Things (IoT): A vision, architectural elements, and future directions', 'Gubbi'),
    ('fanger1970', 'Thermal comfort. Analysis and applications in environmental engineering', 'Fanger'),
    ('ibrahim2003', 'Investigation into the use of porous ceramics for evaporative cooling', 'Ibrahim'),
    ('schiano2017', 'Experimental performance of a clay evaporative cooling', 'clay'),
]

UA = 'AeroGrove-research/1.0 (mailto:mersif.storage4@gmail.com)'
out = {}
for key, title, author in Q:
    url = 'https://api.crossref.org/works?' + urllib.parse.urlencode({'query.bibliographic': f'{title} {author}', 'rows': 3,
                                                                      'select': 'DOI,title,author,container-title,volume,issue,page,issued,type,publisher,article-number'})
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30))
    except Exception as e:
        print('ERR', key, e); continue
    best, score = None, 0
    for it in d['message']['items']:
        t = (it.get('title') or [''])[0]
        s = difflib.SequenceMatcher(None, t.lower(), title.lower()).ratio()
        if s > score: best, score = it, s
    if not best: print('NONE', key); continue
    a = best.get('author') or []
    rec = dict(key=key, match=round(score, 2), title=(best.get('title') or [''])[0],
               authors=[(x.get('family', ''), x.get('given', '')) for x in a],
               journal=(best.get('container-title') or [''])[0], volume=best.get('volume', ''), issue=best.get('issue', ''),
               pages=best.get('page', '') or best.get('article-number', ''), year=(best.get('issued', {}).get('date-parts') or [[None]])[0][0],
               doi=best.get('DOI', ''), type=best.get('type', ''), publisher=best.get('publisher', ''))
    out[key] = rec
    print(f"{rec['match']:.2f} {key:16s} {rec['year']} | {rec['title'][:70]} | {rec['journal'][:40]} {rec['volume']} {rec['pages']} | {rec['doi']}")
    time.sleep(0.25)
os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'refs.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
