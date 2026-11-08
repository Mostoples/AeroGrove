// AeroGrove — competition presentation (English, 7 minutes). node deck/build_deck.js
const path = require('path');
const pptxgen = require('pptxgenjs');
const { applyTheme } = require(process.env.PPTX_SKILL + '/scripts/apply_theme.js');
const D = require('./data.json'); const N = D.N;
const IMG = f => path.join(__dirname, 'img', f);
const ROOT = path.join(__dirname, '..');

const THEME = { name: 'AeroGrove', headFontFace: 'Cambria', bodyFontFace: 'Calibri',
  colors: { dk1: '1E3A23', lt1: 'FFFFFF', dk2: '17482C', lt2: 'EEF6EF', accent1: '2FA873', accent2: 'C4693A', accent3: '7C58A8', accent4: '3FA9D9', accent5: 'F2B632', accent6: '94DCB7', hlink: '17694A', folHlink: '7C58A8' } };
const HEX = THEME.colors;
const pres = new pptxgen(); pres.layout = 'LAYOUT_WIDE'; pres.title = 'AeroGrove'; pres.author = 'AeroGrove Team';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------- layouts
pres.defineSlideMaster({ title: 'DARK', background: { color: HEX.dk2 },
  objects: [{ placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.45, w: 12.1, h: 0.9, fontSize: 36, bold: true, color: C.background1, fontFace: THEME.headFontFace, margin: 0 }, text: '' } }],
  slideNumber: { x: 12.4, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent6 } });
pres.defineSlideMaster({ title: 'LIGHT', background: { color: HEX.lt1 },
  objects: [
    { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.4, w: 12.1, h: 0.85, fontSize: 34, bold: true, color: C.text1, fontFace: THEME.headFontFace, margin: 0 }, text: '' } },
    { text: { text: 'AeroGrove · Eco-Modular Cooling Wall', options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent1, margin: 0 } } }],
  slideNumber: { x: 12.4, y: 7.0, w: 0.6, h: 0.3, fontSize: 10, color: C.accent1 } });

// motif: cincin terakota (bukaan tabung)
function ring(slide, x, y, d, col, label, labelCol) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: HEX.lt1 }, line: { color: col, width: d * 9 }, objectName: 'ring' });
  if (label) slide.addText(label, { x, y, w: d, h: d, align: 'center', valign: 'middle', fontSize: d * 22, bold: true, color: labelCol || col, margin: 0, isTextBox: true });
}
function card(slide, x, y, w, h, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.15, fill: { color: fill || HEX.lt2 }, line: { color: fill || HEX.lt2 },
    shadow: { type: 'outer', color: '17482C', opacity: 0.12, blur: 8, offset: 2, angle: 90 }, objectName: 'card' });
}
function photo(slide, file, x, y, w, h) {
  slide.addImage({ path: IMG(file), x, y, w, h, sizing: { type: 'cover', w, h }, rounding: false, altText: file.replace('.jpg', '') });
}

// ================= 1. Title
pres.addSection({ title: 'Opening' });
let s = pres.addSlide({ masterName: 'DARK', sectionTitle: 'Opening' });
photo(s, 'busstop_front.jpg', 6.9, 0, 6.43, 7.5);
s.addShape(pres.shapes.RECTANGLE, { x: 6.9, y: 0, w: 6.43, h: 7.5, fill: { color: HEX.dk2, transparency: 82 }, line: { color: HEX.dk2, transparency: 100 } });
s.addImage({ path: path.join(ROOT, 'brand', 'aerogrove_logo_white.png'), x: 0.6, y: 0.55, w: 4.6, h: 4.6 * 857 / 1274 });
s.addText('Eco-Modular Cooling Wall with Bamboo-Terracotta Composite and Aromatic Herbs Mitigating Urban Heat Island Effects in Tropical Public Space',
  { x: 0.6, y: 3.85, w: 6.0, h: 1.5, fontSize: 18, color: C.background1, fontFace: THEME.headFontFace, italic: true, margin: 0, isTextBox: true });
s.addText([{ text: 'Rizkyta · Almira · Aida · Athayya · Dela · Farannisa', options: { breakLine: true } },
           { text: 'SMA Negeri 1 Surakarta · SMA Negeri 7 Surakarta', options: { color: HEX.accent6 } }],
  { x: 0.6, y: 5.7, w: 6.0, h: 0.9, fontSize: 14, color: C.background1, margin: 0, isTextBox: true });
s.addNotes('Good morning, judges. We are the AeroGrove team from SMA Negeri 1 and SMA Negeri 7 Surakarta. Our project is a solar-powered, modular cooling wall made from terracotta, coconut coir, bamboo and aromatic plants, designed for tropical bus stops.');

// ================= 2. Problem
pres.addSection({ title: 'Problem' });
s = pres.addSlide({ masterName: 'LIGHT', sectionTitle: 'Problem' });
s.addText('Bus stops are the hottest place to wait', { placeholder: 'title' });
photo(s, 'busstop_wide.jpg', 7.2, 1.5, 5.5, 5.2);
const stats = [[`${N.clim_Tx_min.toFixed(0)}–${N.clim_Tx_max.toFixed(0)} °C`, 'mean daily maximum in Surakarta (BMKG 2010–2020)', HEX.accent2],
  [`+${N.diurnal.tsv_without_peak.toFixed(1)}`, 'peak thermal sensation at a bus stop: “warm to hot”', HEX.accent3],
  ['30 %', 'of people already face deadly heat ≥ 20 days a year (Mora et al., 2017)', HEX.accent4]];
stats.forEach(([v, l, col], i) => {
  const y = 1.6 + i * 1.75; card(s, 0.6, y, 6.2, 1.5);
  s.addText(v, { x: 0.85, y: y + 0.15, w: 2.6, h: 1.2, fontSize: 40, bold: true, color: col, fontFace: THEME.headFontFace, valign: 'middle', margin: 0, isTextBox: true });
  s.addText(l, { x: 3.55, y: y + 0.15, w: 3.1, h: 1.2, fontSize: 15, color: C.text1, valign: 'middle', margin: 0, isTextBox: true });
});
s.addNotes('Cities trap heat in asphalt and concrete. In Surakarta, daily maximums average 31 to 33 degrees, and commuters wait in the open with no cooling. Our comfort model, trained on more than thirteen thousand tropical records, rates the peak bus-stop condition as warm to hot. Air conditioning cannot work in open space and only adds waste heat.');

// ================= 3. Solution
pres.addSection({ title: 'Solution' });
s = pres.addSlide({ masterName: 'LIGHT', sectionTitle: 'Solution' });
s.addText('AeroGrove: four natural layers, one cool breeze', { placeholder: 'title' });
photo(s, 'studio.jpg', 0.6, 1.5, 6.3, 5.2);
const layers = [['1', 'Solar DC fan', 'Pulls hot air through the wall, 12 V from the roof', HEX.dk2],
  ['2', 'Wet coir mat + terracotta tubes', 'Water evaporates and absorbs heat; tubes store water and hold plants', HEX.accent2],
  ['3', 'Bamboo frame', 'Light, renewable, local structure for every cassette', 'B8954A'],
  ['4', 'Aromatic plants', 'Lavender, peppermint, lemongrass: calm, fresh scent', HEX.accent1]];
layers.forEach(([n, h, t, col], i) => {
  const y = 1.55 + i * 1.3; ring(s, 7.3, y + 0.1, 0.85, col, n);
  s.addText(h, { x: 8.4, y, w: 4.4, h: 0.45, fontSize: 18, bold: true, color: C.text1, margin: 0, isTextBox: true });
  s.addText(t, { x: 8.4, y: y + 0.45, w: 4.4, h: 0.7, fontSize: 14, color: C.text2, margin: 0, isTextBox: true });
});
s.addNotes('AeroGrove has four layers. A solar fan pulls hot air through a wet coconut-coir mat and terracotta tubes, where water evaporates and absorbs heat. A bamboo frame holds everything, and aromatic plants release a calming scent. The air that reaches the bench is cooler, fresher and scented.');

// ================= 4. Modular cassette
s = pres.addSlide({ masterName: 'LIGHT', sectionTitle: 'Solution' });
s.addText('One standard 1 × 1 m cassette, repeated', { placeholder: 'title' });
s.addImage({ path: path.join(ROOT, 'paper', 'cad', 'AG-01_cassette.png'), x: 0.6, y: 1.45, w: 7.4, h: 7.4 * 0.7071, altText: 'LibreCAD drawing AG-01' });
const specs = [['9', 'terracotta–coir tubes Ø290 mm'], ['5', 'planted tubes in the same pattern'], ['12', 'cassettes for one bus stop (6 × 2)'], ['660', 'Wp solar roof powers the system']];
specs.forEach(([v, l], i) => {
  const x = 8.4 + (i % 2) * 2.25, y = 1.6 + Math.floor(i / 2) * 2.05; card(s, x, y, 2.05, 1.85);
  s.addText(v, { x, y: y + 0.15, w: 2.05, h: 0.9, align: 'center', fontSize: 40, bold: true, color: i % 2 ? C.accent2 : C.accent1, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addText(l, { x: x + 0.15, y: y + 1.0, w: 1.75, h: 0.75, align: 'center', fontSize: 13, color: C.text1, margin: 0, isTextBox: true });
});
s.addText('Corner M8 bolts lock cassettes together; water and 12 V power simply plug in. One module can be swapped for maintenance.',
  { x: 8.4, y: 5.85, w: 4.3, h: 0.9, fontSize: 13, color: C.text2, italic: true, margin: 0, isTextBox: true });
s.addNotes('Everything is built from one standard cassette, one metre square, drawn in full detail in LibreCAD. Each holds nine terracotta-coir tubes, five of them planted in the same pattern, so greenery stays even. Corner bolts lock cassettes together, and twelve make one bus stop under a 660-watt solar roof.');

// ================= 5. Physics / NTU
pres.addSection({ title: 'Results' });
s = pres.addSlide({ masterName: 'LIGHT', sectionTitle: 'Results' });
s.addText('Key finding: the wet coir mat does the cooling', { placeholder: 'title' });
s.addChart(pres.charts.BAR, [{ name: 'Effectiveness ε', labels: ['Open tubes only', 'Coir mat 40 mm', 'Coir mat 100 mm'], values: [N.ntu.eps_tube, N.ntu.eps_40_60, N.ntu.eps_100_60] }], {
  x: 0.6, y: 1.5, w: 6.6, h: 5.2, barDir: 'col', chartColors: [HEX.accent2, 'E3A56F', HEX.accent1], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.00',
  dataLabelFontSize: 14, dataLabelColor: HEX.dk1, valAxisMaxVal: 1, valAxisMinVal: 0, valAxisLabelFormatCode: '0.0', valGridLine: { color: 'DDE8E0', size: 0.5 }, catGridLine: { style: 'none' },
  showLegend: false, showTitle: true, title: 'Saturation effectiveness at 60 % fan (NTU model)', titleFontSize: 14, titleColor: HEX.dk1,
  catAxisLabelFontSize: 13, valAxisLabelFontSize: 12, catAxisLabelColor: HEX.dk1, valAxisLabelColor: '5B7A6C', catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', titleFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt' });
card(s, 7.6, 1.6, 5.1, 2.3, HEX.lt2);
const sub = t => ({ text: t, options: { subscript: true } });
s.addText([{ text: 'T' }, sub('out'), { text: ' = T' }, sub('in'), { text: ' − ε (T' }, sub('in'), { text: ' − T' }, sub('wb'), { text: ')', options: { breakLine: true } },
           { text: 'ε = 1 − exp(−NTU)' }],
  { x: 7.85, y: 1.8, w: 4.7, h: 1.0, fontSize: 20, bold: true, color: C.text1, fontFace: 'Cambria Math', margin: 0, isTextBox: true });
s.addText('Wet-bulb by Stull (2011); NTU from heat-transfer area of the wetted media.', { x: 7.85, y: 2.9, w: 4.7, h: 0.8, fontSize: 13, color: C.text2, margin: 0, isTextBox: true });
s.addText([{ text: `${(N.ntu.eps_100_60 / N.ntu.eps_tube).toFixed(0)}×`, options: { fontSize: 48, bold: true, color: HEX.accent1, fontFace: THEME.headFontFace, breakLine: true } },
           { text: 'more effective with a 100 mm wet coir mat than with open terracotta tubes alone', options: { fontSize: 15, color: HEX.dk1 } }],
  { x: 7.6, y: 4.2, w: 5.1, h: 2.4, margin: 0, isTextBox: true });
s.addNotes('Our most important engineering finding: open terracotta tubes alone give an effectiveness of only 0.06. A 100-millimetre wet coconut-coir mat raises it to about 0.75. So the coir mat is the cooling engine, and the terracotta tubes store water, hold plants and give the wall its identity.');

// ================= 6. Cooling & comfort (diurnal)
s = pres.addSlide({ masterName: 'LIGHT', sectionTitle: 'Results' });
s.addText('Up to 5 °C cooler, comfort moves to neutral', { placeholder: 'title' });
const hrs = D.hourly.map(h => String(h.h).padStart(2, '0'));
s.addChart(pres.charts.LINE, [{ name: 'Ambient at bus stop', labels: hrs, values: D.hourly.map(h => h.T) }, { name: 'AeroGrove outlet', labels: hrs, values: D.hourly.map(h => h.Tout) }], {
  x: 0.6, y: 1.5, w: 8.0, h: 5.2, chartColors: [HEX.accent2, HEX.accent1], lineSize: 3, lineDataSymbol: 'none', valAxisMinVal: 22, valAxisMaxVal: 35,
  valAxisTitle: 'Temperature (°C)', showValAxisTitle: true, valAxisTitleFontSize: 12, valAxisTitleColor: '5B7A6C', catAxisTitle: 'Local time, simulated April day', showCatAxisTitle: true, catAxisTitleFontSize: 12, catAxisTitleColor: '5B7A6C',
  valGridLine: { color: 'DDE8E0', size: 0.5 }, catGridLine: { style: 'none' }, showLegend: true, legendPos: 'b', legendFontSize: 12, catAxisLabelFontSize: 11, valAxisLabelFontSize: 11,
  catAxisLabelColor: '5B7A6C', valAxisLabelColor: '5B7A6C', catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', valAxisTitleFontFace: '+mn-lt', catAxisTitleFontFace: '+mn-lt', catAxisLabelFrequency: 3 });
[[`${N.diurnal.dT_peak.toFixed(1)} °C`, 'peak cooling', HEX.accent1], [`+${N.diurnal.tsv_without_peak.toFixed(2)} → +${N.diurnal.tsv_with_peak.toFixed(2)}`, 'peak thermal sensation, without → with', HEX.accent3], [`${N.ref_case.dT.toFixed(1)} °C`, 'drop at 33 °C / 60 % RH reference', HEX.accent4]].forEach(([v, l, col], i) => {
  const y = 1.6 + i * 1.7; card(s, 8.9, y, 3.8, 1.5);
  s.addText(v, { x: 9.1, y: y + 0.12, w: 3.4, h: 0.75, fontSize: 30, bold: true, color: col, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
  s.addText(l, { x: 9.1, y: y + 0.85, w: 3.4, h: 0.55, fontSize: 13, color: C.text1, margin: 0, isTextBox: true });
});
s.addNotes('We simulated a typical April day using ten years of BMKG data. AeroGrove cools the air by up to 5 degrees in the afternoon, and peak thermal sensation drops from 1.5, warm, to 0.3, neutral. These are calibrated model estimates; field measurement is our next step.');

// ================= 7. Energy & water
s = pres.addSlide({ masterName: 'LIGHT', sectionTitle: 'Results' });
s.addText('Self-powered by the sun; water is the key resource', { placeholder: 'title' });
s.addChart(pres.charts.BAR, [{ name: 'kWh per day', labels: ['PV generation', 'System load'], values: [N.diurnal.E_pv_kWh, N.diurnal.E_load_kWh] }], {
  x: 0.6, y: 1.5, w: 5.9, h: 4.6, barDir: 'col', chartColors: [HEX.accent5, HEX.accent1], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0.00" kWh"', dataLabelFontSize: 14, dataLabelColor: HEX.dk1,
  valAxisMinVal: 0, valGridLine: { color: 'DDE8E0', size: 0.5 }, catGridLine: { style: 'none' }, showLegend: false, showTitle: true, title: 'Daily energy balance (12 cassettes)', titleFontSize: 14, titleColor: HEX.dk1,
  catAxisLabelFontSize: 13, valAxisLabelFontSize: 11, catAxisLabelColor: HEX.dk1, valAxisLabelColor: '5B7A6C', catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', titleFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt' });
s.addChart(pres.charts.BAR, [{ name: 'Litres per day', labels: ['Water demand', 'Roof rain yield'], values: [N.diurnal.water_L_day, N.rain.roof_L_day] }], {
  x: 6.8, y: 1.5, w: 5.9, h: 4.6, barDir: 'col', chartColors: [HEX.accent4, HEX.accent6], showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: '0" L"', dataLabelFontSize: 14, dataLabelColor: HEX.dk1,
  valAxisMinVal: 0, valGridLine: { color: 'DDE8E0', size: 0.5 }, catGridLine: { style: 'none' }, showLegend: false, showTitle: true, title: 'Daily water balance (average rain)', titleFontSize: 14, titleColor: HEX.dk1,
  catAxisLabelFontSize: 13, valAxisLabelFontSize: 11, catAxisLabelColor: HEX.dk1, valAxisLabelColor: '5B7A6C', catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', titleFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt' });
s.addText(`PV produces about ${(N.diurnal.E_pv_kWh / N.diurnal.E_load_kWh).toFixed(1)}× the energy needed. Water demand exceeds average rain, so a 500 L recirculating tank with mains make-up is part of the design.`,
  { x: 0.6, y: 6.25, w: 12.1, h: 0.6, fontSize: 14, color: C.text2, margin: 0, isTextBox: true });
s.addNotes('The 660-watt solar roof produces nearly four times the daily load, because the AI keeps the fan slow when slow air already brings comfort. Water is the real constraint: about 260 litres a day versus about 140 litres of roof rain, so we add a recirculating tank with mains make-up.');

// ================= 8. AIoT
pres.addSection({ title: 'AIoT' });
s = pres.addSlide({ masterName: 'DARK', sectionTitle: 'AIoT' });
s.addText('AIoT: every module measured and optimised', { placeholder: 'title' });
s.addImage({ path: IMG('console.jpg'), x: 0.6, y: 1.55, w: 7.6, h: 7.6 * 960 / 1440, altText: 'AeroGrove AIoT console' });
const feats = [['ESP32 sensor node', 'Intake / outlet T & RH, tank level, PV power, fan rpm'], ['Firebase cloud', 'Live telemetry every 10 s, commands back to the wall'],
  ['AI control', 'Slowest fan that keeps comfort neutral, battery-aware'], [`Fault detection in ${N.rls.delay_s} s`, 'RLS learns effectiveness; a drop raises an alert']];
feats.forEach(([h, t], i) => {
  const y = 1.6 + i * 1.2; ring(s, 8.6, y + 0.12, 0.6, [HEX.accent6, HEX.accent4, HEX.accent5, HEX.accent2][i]);
  s.addText(h, { x: 9.4, y, w: 3.4, h: 0.42, fontSize: 17, bold: true, color: C.background1, margin: 0, isTextBox: true });
  s.addText(t, { x: 9.4, y: y + 0.42, w: 3.4, h: 0.65, fontSize: 13, color: C.accent6, margin: 0, isTextBox: true });
});
s.addText('Live at aero-grove.web.app/apps', { x: 0.6, y: 6.55, w: 7.6, h: 0.4, fontSize: 14, bold: true, color: C.accent5, margin: 0, isTextBox: true });
s.addNotes('Each wall has an ESP32 sensor node that sends temperature, humidity, water level, solar power and fan speed to Firebase every ten seconds. Our web console shows a 3D digital twin, a fleet map and alerts. The AI chooses the slowest fan that keeps comfort neutral, and it learns the cooling effectiveness, so it detected an injected wetting fault in under four minutes.');

// ================= 9. Case studies
s = pres.addSlide({ masterName: 'LIGHT', sectionTitle: 'AIoT' });
s.addText('One module, many public spaces', { placeholder: 'title' });
[['busstop_front.jpg', 'City bus stop', '6 × 2 cassettes · solar roof'], ['park.jpg', 'City park', 'shaded cool pavilion'], ['school_corridor.jpg', 'School yard', 'three walls · cool corridor']].forEach(([f, h, t], i) => {
  const x = 0.6 + i * 4.1; photo(s, f, x, 1.5, 3.9, 3.6);
  s.addText(h, { x, y: 5.25, w: 3.9, h: 0.5, fontSize: 20, bold: true, color: C.text1, margin: 0, isTextBox: true });
  s.addText(t, { x, y: 5.75, w: 3.9, h: 0.45, fontSize: 14, color: C.text2, margin: 0, isTextBox: true });
});
s.addNotes('Because every cassette is identical, AeroGrove scales from a bus stop to a park pavilion and a school corridor. Repeated across the city, these walls form a network of cool spots, combining shade, evaporative cooling and greenery with no waste heat.');

// ================= 10. Conclusion
pres.addSection({ title: 'Closing' });
s = pres.addSlide({ masterName: 'DARK', sectionTitle: 'Closing' });
s.addText('Cool air from nature, ready to scale', { placeholder: 'title' });
const concl = [['Local & modular', '1 × 1 m cassettes from terracotta, coir and bamboo, fully drawn in LibreCAD'], ['Measurably cooler', `Up to ${N.diurnal.dT_peak.toFixed(0)} °C cooler air; comfort moves to neutral (model)`],
  ['Smart & solar', 'AIoT control and fault detection on a self-powered system'], ['Next step', 'Build the prototype and validate with 14-day field measurements']];
concl.forEach(([h, t], i) => {
  const x = 0.6 + (i % 2) * 6.15, y = 1.7 + Math.floor(i / 2) * 2.2; card(s, x, y, 5.95, 1.95, '1F5A39');
  ring(s, x + 0.3, y + 0.55, 0.85, [HEX.accent1, HEX.accent4, HEX.accent5, HEX.accent2][i], String(i + 1), HEX.dk2);
  s.addText(h, { x: x + 1.45, y: y + 0.3, w: 4.3, h: 0.5, fontSize: 20, bold: true, color: C.background1, margin: 0, isTextBox: true });
  s.addText(t, { x: x + 1.45, y: y + 0.85, w: 4.3, h: 0.9, fontSize: 14, color: C.accent6, margin: 0, isTextBox: true });
});
s.addText('Thank you · Breathe · Cool · Thrive', { x: 0.6, y: 6.35, w: 12.1, h: 0.5, fontSize: 18, italic: true, color: C.accent5, fontFace: THEME.headFontFace, margin: 0, isTextBox: true });
s.addNotes('To conclude: AeroGrove turns local materials into a modular, solar-powered cooling wall with intelligent control. Our model shows up to five degrees of cooling and neutral comfort. Next, we will build the prototype and validate it in the field. Thank you, we welcome your questions.');

(async () => {
  const out = path.join(__dirname, 'AeroGrove_Presentation.pptx');
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log('written', out);
})();
