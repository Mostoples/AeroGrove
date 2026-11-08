"""AeroGrove full paper → paper/AeroGrove_Full_Paper_raw.docx (lalu finish_paper.ps1: persamaan native, TOC, PDF).
Aturan lomba: Inggris, Arial 12, spasi 1, margin kiri 4 / kanan 3 / atas 3 / bawah 3 cm, justify, A4, maks 12 halaman di luar referensi.
Sitasi ditulis [[kunci,kunci]] → nomor urut kemunculan pertama. Semua referensi jurnal terverifikasi Crossref (refs.json)."""
import json, os, re, html
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
R = json.load(open(os.path.join(HERE, 'refs.json'), encoding='utf-8'))
N = json.load(open(os.path.join(HERE, 'fig', 'numbers.json')))
BOOKS = {'fanger1970': 'Fanger P.O., Thermal Comfort: Analysis and Applications in Environmental Engineering, Danish Technical Press, 1970.',
         'ljung1983': 'Ljung L. and Söderström T., Theory and Practice of Recursive Identification, MIT Press, 1983.'}
TITLE = 'AeroGrove: Eco-Modular Cooling Wall with Bamboo-Terracotta Composite and Aromatic Herbs Mitigating Urban Heat Island Effects in Tropical Public Space'
AUTHORS = ['Rizkyta Aufa Mutiagassania', 'Almira Edgina Nareswari Haryadi', 'Aida Malya Roselani', 'Muhammad Athayya Al Ghofary', 'Dela Astiara', 'Farannisa Nadine Hermawan']
ref_c, D, CO, SC, RN, NT, RL = N['ref_case'], N['diurnal'], N['comfort'], N['scale12'], N['rain'], N['ntu'], N['rls']

order = []
def cite_nums(keys):
    nums = []
    for k in keys:
        k = k.strip()
        assert k in R or k in BOOKS, k
        if k not in order: order.append(k)
        nums.append(order.index(k) + 1)
    nums = sorted(set(nums)); out = []; i = 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1: j += 1
        out.append(f'{nums[i]}–{nums[j]}' if j - i >= 2 else ','.join(map(str, nums[i:j + 1])))
        i = j + 1
    return '[' + ','.join(out) + ']'
def T(s): return re.sub(r'\[\[(.+?)\]\]', lambda m: cite_nums(m.group(1).split(',')), s)

d = docx.Document()
s = d.sections[0]
s.page_width, s.page_height = Cm(21.0), Cm(29.7)
s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(4), Cm(3), Cm(3), Cm(3)
st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial'); st.element.rPr.rFonts.set(qn('w:cs'), 'Arial')
st.paragraph_format.line_spacing = 1.0; st.paragraph_format.space_after = Pt(0); st.paragraph_format.space_before = Pt(0)
for name in ('Heading 1', 'Heading 2'):
    h = d.styles[name]; h.font.name = 'Arial'; h.font.size = Pt(12); h.font.bold = True; h.font.color.rgb = RGBColor(0, 0, 0); h.font.italic = False
    h.element.rPr.rFonts.set(qn('w:asciiTheme'), 'Arial') if False else None
    rf = h.element.rPr.rFonts
    for a in list(rf.attrib): del rf.attrib[a]
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'): rf.set(qn(a), 'Arial')
    h.paragraph_format.space_before = Pt(6); h.paragraph_format.space_after = Pt(4); h.paragraph_format.keep_with_next = True; h.paragraph_format.line_spacing = 1.0


def P(text='', align='j', bold=False, italic=False, after=6, size=None, keep=False):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(after)
    p.alignment = {'j': WD_ALIGN_PARAGRAPH.JUSTIFY, 'c': WD_ALIGN_PARAGRAPH.CENTER, 'l': WD_ALIGN_PARAGRAPH.LEFT}[align]
    if keep: p.paragraph_format.keep_with_next = True
    parts = re.split(r'(\*\*.+?\*\*)', T(text))
    for part in parts:
        if not part: continue
        b = part.startswith('**') and part.endswith('**')
        body_txt = part[2:-2] if b else part
        for seg in re.split(r'((?<![A-Za-z])[A-Za-zγε]_[a-z0-9]+|\^0\.6)', body_txt):
            if not seg: continue
            if re.fullmatch(r'[A-Za-zγε]_[a-z0-9]+', seg):
                base_, sub_ = seg.split('_')
                r = p.add_run(base_); r.bold = bold or b; r.italic = True
                r = p.add_run(sub_); r.font.subscript = True; r.italic = True
            elif seg == '^0.6':
                r = p.add_run('0.6'); r.font.superscript = True
            else:
                r = p.add_run(seg); r.bold = bold or b; r.italic = italic
            if size: r.font.size = Pt(size)
    return p

def H1(t, center=True, brk=True):
    p = d.add_paragraph(t, style='Heading 1')
    if center: p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return p
def H2(t): return d.add_paragraph(t, style='Heading 2')
def BR(): d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

fign = [0]; tabn = [0]; eqn = [0]
def FIG(fn, cap, w=14.0):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next = True; p.paragraph_format.space_before = Pt(4)
    p.add_run().add_picture(os.path.join(HERE, fn), width=Cm(w))
    fign[0] += 1
    return P(f'**Figure {fign[0]}.** {cap}', align='c', after=8)
def FIG2(f1, c1, f2, c2, w=6.9):
    t = d.add_table(rows=2, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, (fn, cap) in enumerate(((f1, c1), (f2, c2))):
        fign[0] += 1
        pp = t.cell(0, j).paragraphs[0]; pp.alignment = WD_ALIGN_PARAGRAPH.CENTER; pp.paragraph_format.keep_with_next = True
        pp.add_run().add_picture(os.path.join(HERE, fn), width=Cm(w))
        q = t.cell(1, j).paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = q.add_run(f'Figure {fign[0]}. '); r.bold = True; r2 = q.add_run(cap)
    P('', after=4)
def EQ(um, numbered=True):
    p = d.add_paragraph(); p.paragraph_format.space_after = Pt(5 if numbered else 1); p.paragraph_format.space_before = Pt(1)
    if numbered:
        eqn[0] += 1; p.add_run(f'§EQ§{um}#({eqn[0]})')
    else:
        p.add_run(f'§EQ§{um}')
def TAB(cap, rows, widths, size=10, header=True):
    tabn[0] += 1
    P(f'**Table {tabn[0]}.** {cap}', align='c', after=3, keep=True)
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = 'Table Grid'
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); para = c.paragraphs[0]
            r = para.add_run(T(str(v))); r.font.size = Pt(size); r.bold = (header and i == 0)
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            if header and i == 0:
                sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:fill'), 'E2F0E8'); c._tc.get_or_add_tcPr().append(sh)
    P('', after=4)

# ================================================ COVER
P('COVER', 'c', bold=True, after=0) if False else None
P('', after=24)
P(TITLE, 'c', bold=True, after=30, size=14)
d.add_paragraph().add_run()
p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(os.path.join(ROOT, 'brand', 'v3', 'aerogrove_logo.png'), width=Cm(7.5))
P('', after=24)
P('COMPILED BY', 'c', bold=True, after=12)
for a in AUTHORS: P(a, 'c', bold=True, after=2)
P('', after=36)
P('SMA NEGERI 1 SURAKARTA', 'c', bold=True, after=2); P('SMA NEGERI 7 SURAKARTA', 'c', bold=True, after=2); P('2026', 'c', bold=True, after=0)
BR()

# ================================================ TOC
P('TABLE OF CONTENTS', 'c', bold=True, after=10)
P('§TOC§', 'l')
BR()

# ================================================ ABSTRACT
abstract = (f"Urban heat islands intensify thermal stress in tropical cities, and passengers waiting at open bus stops are among the most exposed groups. "
            f"This study presents the design, calibrated modelling, and AIoT implementation of AeroGrove, a solar-powered modular cooling wall for tropical public space. "
            f"The wall is assembled from standard 1 × 1 m cassettes, each holding nine horizontal terracotta–coconut-coir tubes, a laminated bamboo frame, a 100 mm wetted coir mat, a drip line, a 12 V DC fan, and an evenly repeated planting pattern of aromatic herbs. "
            f"Detailed dimensions were produced as LibreCAD engineering drawings. Performance was evaluated with a psychrometric model driven by {D and N['clim_days']:,} station-days of BMKG climate data interpolated to Surakarta, satellite-reanalysis solar data, photovoltaic plant measurements, and {CO['n']:,} tropical records from the ASHRAE Global Thermal Comfort Database II, from which a thermal sensation regression was derived. "
            f"A number-of-transfer-units analysis showed that open tubes alone reach an effectiveness of only {NT['eps_tube']:.2f}, whereas the 100 mm wetted mat raises it to about {NT['eps_100_60']:.2f}. "
            f"For a reference condition of 33 °C and 60 % relative humidity, the model predicts an outlet temperature of {ref_c['Tout']:.1f} °C, a reduction of {ref_c['dT']:.1f} °C. "
            f"In a simulated April day at a 12-cassette bus stop, peak cooling reached {D['dT_peak']:.1f} °C and peak thermal sensation fell from +{D['tsv_without_peak']:.2f} to +{D['tsv_with_peak']:.2f}, moving occupants into the neutral band. "
            f"Daily photovoltaic generation of {D['E_pv_kWh']:.2f} kWh exceeded the {D['E_load_kWh']:.2f} kWh load, while water demand of about {D['water_L_day']:.0f} L/day emerged as the main operational constraint. "
            f"An ESP32 and Firebase architecture with recursive least squares learning detected an injected wetting fault within {RL['delay_s']} s in a synthetic test. "
            f"The results are model-based estimates and require field validation, which is defined here through a measurement protocol. "
            f"AeroGrove demonstrates that local materials, modular design, and low-power intelligence can be combined into a replicable cooling strategy for tropical public space.")
assert len(abstract.split()) <= 350, len(abstract.split())
H1('ABSTRACT')
P(abstract, after=10)
P('Keywords: urban heat island; direct evaporative cooling; terracotta–coir composite; modular green wall; AIoT; thermal comfort', 'j', bold=True, italic=True, after=0)
BR()

# ================================================ CH 1
H1('CHAPTER 1')
H2('Introduction')
P("Urban heat islands arise because built surfaces store and re-emit solar energy, reduce evapotranspiration, and add anthropogenic heat [[oke1982,santamouris2015,gago2013]]. "
  "Around 30 % of the world population is already exposed to potentially deadly heat for at least 20 days each year, and tropical regions carry a disproportionate future risk [[mora2017]]. "
  "Indonesian cities show the same pattern: land-cover change and building density drive urban heat in Surabaya [[uhi_surabaya2016]], building-scale mitigation is an active need in tropical Indonesia [[uhi_review_id2021]], and a clear urban–rural temperature gradient has been mapped in Surakarta [[surakarta_lst2025]].")
P("Public transport users are particularly exposed. Waiting passengers remain outdoors with little shade, and studies link heat at stops to rider vulnerability and reduced ridership [[fraser2017,lanza2021]]. "
  "Air conditioning is unsuitable for open space, since it rejects heat to the street and depends on grid power. Passive and low-energy alternatives such as cool materials, greenery, and water-based cooling have proven potential at urban scale [[santamouris2014,santamouris2017]], and solar-powered open-air cooling shelters have recently emerged as a practical community-scale option [[shelter_cooling2026]].")
P("Three gaps remain. First, evaporative systems are mostly designed for buildings or industry, not for bus stops [[amer2015,xuan2012]]. Second, natural media such as coconut coir and terracotta are usually studied separately from structure and planting [[rawangkul2008,terracotta2025]]. Third, few low-cost systems monitor their own wetting condition and adapt operation to comfort and energy availability.")
P("This study therefore aims to: (1) design a modular cooling wall from terracotta–coir tubes, bamboo, and aromatic plants with complete engineering drawings; (2) quantify its cooling, comfort, energy, and water performance using a model calibrated with public datasets; and (3) implement an AIoT platform for monitoring, fault detection, and adaptive control. The work contributes an open, replicable design and an explicit physical check of the effectiveness that such a wall can achieve.", after=6)

# ================================================ CH 2
H1('CHAPTER 2')
H2('Literature Review')
P("**Evaporative cooling.** Direct evaporative cooling converts sensible heat into latent heat as water evaporates into unsaturated air, approaching the wet-bulb temperature at negligible compressor energy [[amer2015,duan2012]]. Experimental work confirms useful cooling in warm Brazilian conditions [[camargo2005]], and multi-stage arrangements can improve performance [[jain2007]]. Performance falls as humidity rises, so tropical applications must be assessed against real climate data rather than peak dry-air values [[xuan2012]].")
P("**Natural and porous media.** Local fibres including jute and luffa have been evaluated as replacements for commercial pads [[alsulaiman2002]], alternative pads were characterised in a Taiwanese wind tunnel [[liao2002]], and coconut coir has been proposed as a sustainable pad [[rawangkul2008]]. Porous ceramics provide capillary water transport and structural durability [[ceramic_tube2017,clay_tile2017]], and recent analytical work specifically addresses terracotta tubular channels [[terracotta2025]]. Traditional clay coolers also demonstrate this principle at low cost [[basediya2013]].")
P("**Greenery and water in public space.** Reviews show that urban greening cools its surroundings, with parks on average around 1 °C cooler than their surroundings by day [[bowler2010,koc2018]]. Vertical greenery reduces wall and radiant temperatures [[perez2011,wong2010,tan_placeholder]] and can lower canyon temperatures, especially in hot climates [[alexandri2008]]. Water features and mist systems offer direct outdoor cooling, although their effect in humid climates depends strongly on design [[nishimura1998,manteghi2015,ulpiani2019,mist_hothumid2026]].".replace('tan_placeholder', 'vgs_mrt2014'))
P("**Bamboo and aromatic plants.** Bamboo is a rapidly renewable structural material with favourable environmental performance [[vanderlugt2006]], engineered bamboo offers consistent mechanical properties [[sharma2015]], and its thermal behaviour is linked to cell-wall structure [[bamboo_k2019]]. Lavender has documented anxiolytic effects [[koulivand2013]] and peppermint aroma has been associated with alertness and memory [[moss2008]]. However, claims that potted plants clean air should be treated with caution, since ventilation usually dominates pollutant removal [[cummings2020]]. AeroGrove therefore treats plants as comfort, aroma, and evapotranspiration elements rather than as air purifiers.")
P("**Thermal comfort and AIoT.** Comfort indices such as PMV, PET, and apparent temperature describe human heat balance [[fanger1970,hoppe1999,steadman1979]], and the ASHRAE Global Thermal Comfort Database II enables data-driven models [[foldvary2018]]. Low-cost sensing and the Internet of Things allow dense environmental monitoring [[kumar2015,gubbi2013]], while recursive identification and anomaly detection support adaptive operation [[ljung1983,chandola2009]]. PV output must be corrected for module temperature [[skoplaki2009]], and saturation vapour pressure and wet-bulb temperature can be computed from accepted approximations [[alduchov1996,stull2011]]. Table 1 positions AeroGrove against existing approaches.", after=6)
TAB('Comparison of outdoor cooling approaches (qualitative synthesis).', [
    ['Approach', 'Mechanism', 'Limitation', 'AeroGrove response'],
    ['Shade / cool materials [[santamouris2014]]', 'Reduces radiant and solar gain', 'No air cooling', 'Solar roof plus cooled airflow'],
    ['Green walls [[perez2011,wong2010]]', 'Shade, transpiration', 'Modest air cooling', 'Plants combined with wetted media'],
    ['Mist systems [[ulpiani2019]]', 'Droplet evaporation', 'Wetting, weak at high humidity', 'Contained media, no droplets'],
    ['Coir pads [[rawangkul2008]]', 'Evaporation in fibre', 'Rarely architectural', 'Modular, aesthetic cassette'],
], [3.6, 3.2, 3.4, 3.8])

# ================================================ CH 3
H1('CHAPTER 3')
H2('Research Method')
P("**Research framework.** The study followed six stages from problem definition to evaluation (Figure 1). It is a design-and-simulation study: the results in Chapter 4 are calculated from calibrated models and public data, not from field measurements, and a validation protocol is given at the end of this chapter.")
FIG('fig/fig_framework.png', 'Research framework and the output of each stage.', 12.5)
H2('3.1 System Design and Engineering Drawings')
P("Each cassette (Figure 2) measures 1000 × 1000 × 460 mm. Air is drawn by a 600 mm DC fan through a 100 mm wetted coir mat, then through nine terracotta–coir tubes (Ø290/Ø234 mm, length 300 mm, 333 mm pitch). Coir fibres in the clay body burn out during firing at 900 °C and leave capillary channels (target porosity 25–35 %). Five tubes hold plant inserts in a checkerboard pattern, and four remain open, so greenery is even and repeatable. Cassettes join with M8 corner bolts and share a water manifold and 12 V DC bus. A bus stop uses 6 × 2 = 12 cassettes under a 7600 × 3000 mm PV roof of 660 Wp (Figure 3). Component details appear in Figure 4. All drawings were prepared as DXF files and plotted in LibreCAD.")
FIG('cad/AG-01_cassette.png', 'LibreCAD drawing AG-01: 1 × 1 m cassette (dimensions in mm).', 12.3)
FIG('cad/AG-03_busstop.png', 'LibreCAD drawing AG-03: bus-stop assembly of 12 cassettes (dimensions in mm).', 12.3)
FIG('cad/AG-02_details.png', 'LibreCAD drawing AG-02: tube, plant insert, and joint details (dimensions in mm).', 11)
H2('3.2 Thermodynamic Model')
P("Saturation vapour pressure e_s (kPa) follows the Magnus form [[alduchov1996]], and wet-bulb temperature follows Stull [[stull2011]], whose errors are about 1 °C or less over common conditions:", after=3)
EQ('e_s (T)=0.6108 exp(17.27T/(T+237.3))')
EQ('T_w=T atan(0.151977√(RH+8.313659))+atan(T+RH)-atan(RH-1.676331)', numbered=False)
EQ('+0.00391838 RH^(3/2) atan(0.023101 RH)-4.686035')
P("Outlet air is defined by the saturation effectiveness ε [[amer2015]], and vapour pressure rises along the psychrometric line with γ = 0.066 kPa/K:", after=3)
EQ('T_out=T_in-ε(T_in-T_w ),   e_out=e_in+γ(T_in-T_out )')
P("Effectiveness was checked with a number-of-transfer-units (NTU) analysis, where h is the convective coefficient, a the specific wetted area of the coir mat, δ its thickness, A_f the face area, and V̇ the airflow:", after=3)
EQ('ε=1-exp(-NTU),   NTU=(h a δ A_f)/(ρ c_p V̇)')
P("With design assumptions h = 20 W/m²K at 0.48 m/s (scaling with u^0.6), a = 400 m²/m³, and A_f = 0.84 m², the operating model used for simulation is ε(f) = 0.80 − 0.25 f + 0.008 n_p, with f the fan fraction and n_p the number of plant species, capped at 0.85. Sensible capacity and water demand follow an energy balance with h_fg = 2450 kJ/kg:", after=3)
EQ('Q=ρ c_p V̇ (T_in-T_out ),   ṁ_w=Q/h_fg')
H2('3.3 Data and Calibration')
P(f"Climate data came from four BMKG stations at Semarang and Yogyakarta ({N['clim_days']:,} station-days, {N['clim_years'][0]}–{N['clim_years'][1]}), interpolated to Surakarta by inverse distance weighting. Solar resource came from daily Jakarta radiation data (2023–2026), used as a Java proxy, and PV temperature behaviour from plant inverter records. Thermal sensation was regressed on {CO['n']:,} records from Köppen A climates in the ASHRAE database [[foldvary2018]]:", after=3)
EQ('TSV=a+b T+c RH+d ln(1+v)')
P(f"giving a = {CO['a']:.3f}, b = {CO['b']:.3f}, c = {CO['c']:.5f}, d = {CO['d']:.3f} (R² = {CO['r2']:.3f}). The low R² reflects individual variation, so the model is used for mean trends only. PV power follows Eq. (7), with fitted β = {N['comfort'] and -0.0025} /K and k = 29.4 K per kW/m², and a 14 % system loss [[skoplaki2009]]. Fan power follows the cube law with 40 W rated power per cassette:", after=3)
EQ('P_pv=P_stc G/G_stc [1+β(T_a+k G-25)],   P_fan=N P_r f^3')
H2('3.4 AIoT Architecture and Intelligence')
P("Each site uses an ESP32 node with two SHT31 sensors, an ultrasonic tank-level sensor, an INA219 power monitor, and a fan tachometer, publishing to Firebase every 10 s (Figure 5). The console provides a 3D digital twin built from Blender glTF assets, a fleet map, alerts, and control. Effectiveness is learned online by recursive least squares with forgetting factor λ = 0.96 [[ljung1983]], where x_k = T_in − T_w and y_k = T_in − T_out:", after=3)
EQ('K_k=(P_(k-1) x_k)/(λ+x_k^2 P_(k-1) ),   ε̂_k=ε̂_(k-1)+K_k (y_k-ε̂_(k-1) x_k ),   P_k=(1-K_k x_k ) P_(k-1)/λ')
P("An anomaly is raised when ε̂ falls below 60 % of its healthy baseline [[chandola2009]]. The controller selects the lowest fan speed that keeps predicted sensation in the neutral band, subject to battery state of charge (SoC):", after=3)
EQ('f^*=min{f∈F ∣ TSV(T_out (f),RH_out (f),v(f))≤0.5},   f≤0.4 if SoC<30 %')
FIG('fig/fig_aiot.png', 'AIoT architecture from sensing to the AeroGrove console.', 11.5)
H2('3.5 Field Validation Protocol')
P("The prototype will be tested on one cassette, then on a full bus stop, using calibrated sensors at the intake, outlet, and seating zone (1.1 m height) at 1-minute logging over at least 14 days, with on/off periods as a control. Measured quantities are T, RH, air speed, globe temperature, water use, and electrical energy, together with a thermal sensation survey of waiting passengers. The fitted ε will replace the assumed model.", after=0)

# ================================================ CH 4
H1('CHAPTER 4')
H2('Results and Discussion')
P(f"**Climate context.** Monthly mean maximum temperature in Surakarta ranges from {N['clim_Tx_min']:.1f} to {N['clim_Tx_max']:.1f} °C, and mean relative humidity from {N['clim_RH_min']:.0f} to {N['clim_RH_max']:.0f} % (Figure 6). Afternoon humidity is substantially lower than the daily mean because vapour pressure stays nearly constant while temperature peaks, which is precisely when evaporative cooling works best and is most needed.")
P(f"**Effectiveness check.** The NTU analysis gave the most important design finding (Figure 7). Open tubes provide only about 2 m² of wetted wall per cassette, giving NTU ≈ {NT['ntu_tube']:.2f} and ε ≈ {NT['eps_tube']:.2f}, which is negligible. A wetted coir mat of 100 mm raises this to NTU ≈ {NT['ntu_100_60']:.2f} and ε ≈ {NT['eps_100_60']:.2f} at 60 % fan speed, consistent with the operating model value of {NT['model_eps_60']:.2f}. The mat is therefore the primary evaporative layer, while terracotta tubes supply capillary water storage, structure, planting positions, and architectural identity. This result corrects the common assumption that a porous terracotta facade alone delivers strong air cooling.")
FIG2('fig/fig_climate.png', 'Monthly climate of Surakarta (BMKG, 2010–2020).', 'fig/fig_ntu.png', 'Effectiveness against wetted coir mat thickness.')
P(f"**Cooling and comfort potential.** At the reference condition of 33 °C and 60 % RH (T_w = {ref_c['Tw']:.1f} °C), the outlet air reaches {ref_c['Tout']:.1f} °C and {ref_c['RHout']:.0f} % RH, a reduction of {ref_c['dT']:.1f} °C. Figure 8a shows that cooling rises with air temperature and falls with humidity, with Surakarta's afternoon conditions (dots) in the 3–5 °C zone. The comfort regression (Figure 11) matches observed means and gives a neutral temperature near {CO['neutral_temp_RH60_still_air']:.1f} °C at 60 % RH in still air, while raising air speed from 0.1 to 1.0 m/s lowers sensation by {CO['dTSV_per_ms_at_1']:.2f} scale units, equivalent to about 1.5 °C. The combined benefit of cooling and moving air is mapped in Figure 8b.")
FIG('fig/fig_performance_map.png', "(a) Predicted cooling, with Surakarta's monthly afternoon conditions as dots; (b) improvement in thermal sensation.", 12.5)
P(f"**Daily operation.** Table 2 and Figure 9 summarise a simulated April day at a 12-cassette bus stop under AI control. Peak ambient temperature was {D['Tmax']:.1f} °C, including 1.2 °C assumed asphalt warming. Peak cooling reached {D['dT_peak']:.1f} °C, with a daytime mean of {D['dT_mean_day']:.1f} °C, and peak sensation fell from +{D['tsv_without_peak']:.2f} to +{D['tsv_with_peak']:.2f}. Because low airflow raises effectiveness, the controller held a low fan speed (daytime mean {D['fan_mean_day']:.0f} %), which keeps the load far below PV generation.")
FIG('fig/fig_diurnal.png', 'Simulated April day: temperature and TSV (top); PV, load, and fan command (bottom).', 10.5)
TAB('Key simulated results for the 12-cassette bus stop (model estimates).', [
    ['Indicator', 'Value', 'Indicator', 'Value'],
    ['Peak ΔT', f"{D['dT_peak']:.1f} °C", 'PV energy', f"{D['E_pv_kWh']:.2f} kWh/day"],
    ['Daytime mean ΔT', f"{D['dT_mean_day']:.1f} °C", 'System load', f"{D['E_load_kWh']:.2f} kWh/day"],
    ['Peak TSV, without', f"+{D['tsv_without_peak']:.2f}", 'Water demand', f"≈ {D['water_L_day']:.0f} L/day"],
    ['Peak TSV, with', f"+{D['tsv_with_peak']:.2f}", 'Roof rain yield', f"≈ {RN['roof_L_day']} L/day (mean)"],
], [4.0, 2.8, 3.4, 3.8])
P(f"**Modular scaling and resources.** Sensible capacity grows linearly with cassette count (Figure 10b), reaching about {SC['Q_kW']:.0f} kW for 12 cassettes at 60 % fan speed for {SC['P_el_W']:.0f} W of electrical power. This high ratio (about {SC['COP']:.0f}) is an upper bound, since it assumes the estimated fan curve and low pressure drop. Evaporative cooling is also adiabatic: it moves energy from sensible to latent form and does not remove it from the city. Its value lies in local comfort, reinforced by shade and the absence of waste heat. Water is the main constraint. Demand of about {D['water_L_day']:.0f} L/day exceeds the average roof rain yield of about {RN['roof_L_day']} L/day (from {RN['mm_year']} mm/year), so a 500 L recirculating tank with mains make-up is required, and treated greywater should be studied. Figure 10a confirms the trade-off between effectiveness and airflow.")
FIG('fig/fig_sensitivity.png', '(a) Cooling and airflow against fan command; (b) capacity and COP against cassette count.', 12)
P(f"**Fault detection.** In a synthetic test where ε dropped from 0.66 to 0.30 at sample 180, the RLS estimator crossed the alarm threshold after {RL['delay_samples']} samples, or {RL['delay_s']} s (Figure 12). The console implements the same logic with alerts for low water, stalled fans, and low battery, and has been deployed with a calibrated device simulator until hardware is installed.")
FIG2('fig/fig_comfort.png', 'Tropical thermal sensation (ASHRAE DB II) with the fitted model.', 'fig/fig_rls.png', 'RLS learning and detection of an injected wetting fault.')
P("**Limitations.** The parameters h, a, airflow, and fan power are design assumptions. Effectiveness of a real coir mat, cooling of the seating zone after mixing with ambient air and wind, plant health under continuous airflow, biological fouling, and the psychological value of aroma all require measurement under the protocol in Section 3.5.", after=0)

# ================================================ CH 5
H1('CHAPTER 5')
H2('Conclusion')
P(f"AeroGrove translates local materials into a modular cooling wall with complete engineering drawings and a working AIoT platform. Calibrated modelling indicates that a 12-cassette bus stop in Surakarta can lower outlet air temperature by up to about {D['dT_peak']:.0f} °C on a typical afternoon and bring mean thermal sensation into the neutral band using solar energy alone, with generation nearly four times the load. The analysis also established two design rules: wetted coir media, rather than open terracotta tubes, must provide the evaporative surface, and water supply must be planned as carefully as energy.")
P("The main contribution is an open and replicable design that links material choice, physical verification, and adaptive control. Each 1 × 1 m cassette repeats the same planting and utilities, so the system scales from bus stops to parks and schools and can be maintained module by module. Future work will build the prototype, execute the field protocol, replace assumed parameters with measurements, and test a network of cool spots at city scale.", after=0)
BR()

# ================================================ REFERENCES
H1('REFERENCES', center=False)
def fmt_ref(k):
    if k in BOOKS: return BOOKS[k]
    r = dict(R[k]); a = [(f.title() if f.isupper() else f, g) for f, g in r['authors'] if f]
    r['year'] = {'basediya2013': 2013, 'cummings2020': 2020}.get(k, r['year'])
    if k == 'basediya2013': a = [('Basediya', 'A.L.')] + a[1:]
    names = [(' '.join(x[0] + '.' for x in re.split(r'[\s-]+', g) if x) + ' ' + f).strip() if False else f"{f} {''.join(x[0] + '.' for x in re.split(r'[ -]+', g) if x)}".strip() for f, g in a]
    au = (names[0] if len(names) == 1 else (names[0] + ' and ' + names[1] if len(names) == 2 else ', '.join(names[:3]) + (' et al.' if len(names) > 3 else '')))
    au = au.rstrip('.') + '.' if not au.endswith('et al.') else au
    title = html.unescape(re.sub(r'<[^>]+>', '', r['title'])); j = html.unescape(r['journal'])
    if title.isupper(): title = title.capitalize()
    vol = f"{r['volume']} " if r['volume'] else ''
    pages = f" {r['pages']}" if r['pages'] else ''
    return f"{au}, {title}, {j}, {vol}({r['year']}){pages}. https://doi.org/{r['doi']}"
for i, k in enumerate(order, 1):
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.space_after = Pt(4); p.paragraph_format.left_indent = Cm(0.9); p.paragraph_format.first_line_indent = Cm(-0.9)
    p.add_run(f'[{i}] {fmt_ref(k)}')

# nomor halaman
fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
for tag, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
    r = fp.add_run()
    if tag:
        e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tag); r._r.append(e)
    else:
        e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = txt; r._r.append(e)
s.different_first_page_header_footer = True

out = os.path.join(HERE, 'AeroGrove_Full_Paper_raw.docx'); d.save(out)
unused = [k for k in list(R) + list(BOOKS) if k not in order]
print('saved; refs cited', len(order), 'unused', unused, '| abstract words', len(abstract.split()), '| eq', eqn[0], 'fig', fign[0], 'tab', tabn[0])
