"""AeroGrove — gambar teknik DXF (dibuka/dicetak dengan LibreCAD). Satuan mm.
  python paper/cad/make_cad.py  →  AG-01_cassette.dxf, AG-02_details.dxf, AG-03_busstop.dxf
Lalu: LibreCAD.exe dxf2pdf *.dxf  (lihat render_cad.sh)
"""
import math, os
import ezdxf
from ezdxf.enums import TextEntityAlignment

HERE = os.path.dirname(os.path.abspath(__file__))
TA = TextEntityAlignment

# ---- dimensi utama (mm) ----
MOD = 1000          # kaset 1×1 m
FRAME = 45          # lebar bilah bingkai bambu
TUBE_OD, TUBE_T, TUBE_L = 290, 28, 300
PITCH = MOD / 3
DEPTH = 460         # kedalaman bingkai bambu (tabung 300 + matras sabut 100 + celah)
MAT = 100           # matras sabut kelapa basah
FAN_D, FAN_BOX, FAN_BOX_D = 600, 740, 80
PIPE_D = 36


def new_doc(scale):
    doc = ezdxf.new('R2007', setup=True)
    doc.units = ezdxf.units.MM
    lt = doc.linetypes
    L = doc.layers
    for name, col, lw, ltype in (('OUTLINE', 7, 50, 'CONTINUOUS'), ('THIN', 8, 18, 'CONTINUOUS'), ('HIDDEN', 8, 25, 'DASHED'),
                                 ('CENTER', 1, 18, 'CENTER'), ('DIM', 5, 18, 'CONTINUOUS'), ('TEXT', 7, 25, 'CONTINUOUS'),
                                 ('TERRA', 30, 35, 'CONTINUOUS'), ('BAMBOO', 42, 35, 'CONTINUOUS'), ('WATER', 4, 25, 'CONTINUOUS'),
                                 ('PLANT', 3, 25, 'CONTINUOUS'), ('FRAME', 7, 70, 'CONTINUOUS')):
        layer = L.add(name, color=col); layer.dxf.lineweight = lw
        if ltype in lt: layer.dxf.linetype = ltype
    doc.header['$LTSCALE'] = scale * 0.6
    for k, v in (('$DIMSCALE', 1.0), ('$DIMTXT', 2.8 * scale), ('$DIMASZ', 2.2 * scale), ('$DIMEXE', 1.5 * scale), ('$DIMEXO', 1.0 * scale),
                 ('$DIMGAP', 0.8 * scale), ('$DIMDEC', 0), ('$DIMTAD', 1), ('$DIMTIH', 0), ('$DIMTOH', 0), ('$DIMLUNIT', 2), ('$DIMLFAC', 1.0)):
        doc.header[k] = v
    ds = doc.dimstyles.duplicate_entry('EZDXF', 'AG')
    ds.dxf.dimscale = 1
    ds.dxf.dimlfac = 1.0; ds.dxf.dimpost = ''
    ds.dxf.dimtxt = 2.8 * scale; ds.dxf.dimasz = 2.2 * scale; ds.dxf.dimexe = 1.5 * scale; ds.dxf.dimexo = 1.0 * scale
    ds.dxf.dimgap = 0.8 * scale; ds.dxf.dimdec = 0; ds.dxf.dimtad = 1; ds.dxf.dimtih = 0; ds.dxf.dimtoh = 0; ds.dxf.dimclrd = 5; ds.dxf.dimclre = 5; ds.dxf.dimclrt = 7
    return doc, doc.modelspace()


def text(msp, s, p, h, layer='TEXT', align=TA.LEFT, rot=0):
    t = msp.add_text(s, height=h, dxfattribs={'layer': layer, 'rotation': rot}); t.set_placement(p, align=align); return t


def rect(msp, x, y, w, h, layer='OUTLINE'):
    return msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={'layer': layer})


def hdim(msp, p1, p2, y, scale):
    d = msp.add_linear_dim(base=(p1[0], y), p1=p1, p2=p2, dimstyle='AG', dxfattribs={'layer': 'DIM'}); d.render()


def vdim(msp, p1, p2, x, scale):
    d = msp.add_linear_dim(base=(x, p1[1]), p1=p1, p2=p2, angle=90, dimstyle='AG', dxfattribs={'layer': 'DIM'}); d.render()


def ddim(msp, c, r, ang, scale):
    d = msp.add_diameter_dim(center=c, radius=r, angle=ang, dimstyle='AG', text='%%c<>', dxfattribs={'layer': 'DIM'}); d.render()


def center_cross(msp, c, r):
    msp.add_line((c[0] - r, c[1]), (c[0] + r, c[1]), dxfattribs={'layer': 'CENTER'})
    msp.add_line((c[0], c[1] - r), (c[0], c[1] + r), dxfattribs={'layer': 'CENTER'})


def sheet(msp, scale, title, number, scale_txt, notes):
    """Bingkai A3 (420×297) × skala, dengan kepala gambar."""
    W, H = 420 * scale, 297 * scale
    rect(msp, 0, 0, W, H, 'FRAME'); rect(msp, 10 * scale, 10 * scale, W - 20 * scale, H - 20 * scale, 'FRAME')
    tbw, tbh = 180 * scale, 42 * scale; x0, y0 = W - 10 * scale - tbw, 10 * scale
    rect(msp, x0, y0, tbw, tbh, 'FRAME')
    for yy in (14, 28): msp.add_line((x0, y0 + yy * scale), (x0 + tbw, y0 + yy * scale), dxfattribs={'layer': 'FRAME'})
    for xx in (60, 120): msp.add_line((x0 + xx * scale, y0), (x0 + xx * scale, y0 + 28 * scale), dxfattribs={'layer': 'FRAME'})
    text(msp, 'AeroGrove — Eco-Modular Cooling Wall', (x0 + 4 * scale, y0 + 35.5 * scale), 4.2 * scale)
    text(msp, title, (x0 + 4 * scale, y0 + 30 * scale), 3.0 * scale)
    for i, (k, v) in enumerate((('SCALE', scale_txt), ('UNITS', 'mm'), ('SHEET', number))):
        text(msp, k, (x0 + (4 + 60 * i) * scale, y0 + 23.5 * scale), 2.0 * scale)
        text(msp, v, (x0 + (4 + 60 * i) * scale, y0 + 17 * scale), 3.4 * scale)
    for i, (k, v) in enumerate((('DRAWN', 'AeroGrove Team'), ('CHECKED', 'Mersif Academy'), ('DATE', '06-11-2026'))):
        text(msp, k, (x0 + (4 + 60 * i) * scale, y0 + 9.5 * scale), 2.0 * scale)
        text(msp, v, (x0 + (4 + 60 * i) * scale, y0 + 3.5 * scale), 2.8 * scale)
    y = H - 22 * scale
    text(msp, 'NOTES', (14 * scale, 52 * scale), 3.0 * scale)
    for i, n in enumerate(notes):
        text(msp, f'{i + 1}. {n}', (14 * scale, (46 - 5 * i) * scale), 2.3 * scale)
    return W, H


def tube_front(msp, c):
    msp.add_circle(c, TUBE_OD / 2, dxfattribs={'layer': 'TERRA'})
    msp.add_circle(c, TUBE_OD / 2 - TUBE_T, dxfattribs={'layer': 'TERRA'})
    h = msp.add_hatch(color=30, dxfattribs={'layer': 'TERRA'})
    h.set_pattern_fill('ANSI31', scale=8, angle=0)
    h.paths.add_edge_path().add_arc(c, TUBE_OD / 2, 0, 360)
    h.paths.add_edge_path().add_arc(c, TUBE_OD / 2 - TUBE_T, 0, 360)
    center_cross(msp, c, TUBE_OD / 2 + 25)


def leaf(msp, c, r, a):
    x, y = c; dx, dy = math.cos(a) * r, math.sin(a) * r
    msp.add_spline([(x, y), (x + dx * .5 - dy * .25, y + dy * .5 + dx * .25), (x + dx, y + dy), (x + dx * .5 + dy * .25, y + dy * .5 - dx * .25), (x, y)],
                   dxfattribs={'layer': 'PLANT'})


# ================================================================ SHEET AG-01: kaset 1×1 m (1:10)
def sheet_cassette():
    S = 10
    doc, msp = new_doc(S)
    sheet(msp, S, 'Cassette module 1 × 1 m — views & section', 'AG-01', '1 : 10', [
        'Tubes: terracotta–coconut coir composite (clay : coir = 85 : 15 wt%), fired 900 °C.',
        'Frame: laminated bamboo (Dendrocalamus asper) 45 × 460 mm, borax-treated.',
        '5 of 9 tubes planted (checkerboard); 4 tubes open for airflow.',
        'Wetted coir mat t = 100 mm behind tubes (main evaporative media), fed by drip pipe PE Ø36, Ø2 holes @ 50 mm.',
        'DC fan 600 mm, 12 V, behind each cassette; corner bolts M8 stainless steel.'])
    # ---- tampak depan (asal di 400,700)
    ox, oy = 450, 900
    rect(msp, ox, oy, MOD, MOD, 'BAMBOO'); rect(msp, ox + FRAME, oy + FRAME, MOD - 2 * FRAME, MOD - 2 * FRAME, 'BAMBOO')
    for r in range(3):
        for k in range(3):
            c = (ox + PITCH / 2 + k * PITCH, oy + PITCH / 2 + r * PITCH)
            tube_front(msp, c)
            if (r + k) % 2 == 0:
                for j in range(5): leaf(msp, c, 70, j * 1.2566 + 0.3)
    for (bx, by) in ((ox + 22, oy + 22), (ox + MOD - 22, oy + 22), (ox + 22, oy + MOD - 22), (ox + MOD - 22, oy + MOD - 22)):
        msp.add_circle((bx, by), 8, dxfattribs={'layer': 'OUTLINE'})
    text(msp, 'FRONT VIEW', (ox + MOD / 2, oy - 200), 40, align=TA.MIDDLE_CENTER)
    hdim(msp, (ox, oy), (ox + MOD, oy), oy - 110, S)
    vdim(msp, (ox, oy), (ox, oy + MOD), ox - 110, S)
    hdim(msp, (ox + PITCH / 2, oy + MOD), (ox + PITCH * 1.5, oy + MOD), oy + MOD + 80, S)
    hdim(msp, (ox, oy + MOD), (ox + FRAME, oy + MOD), oy + MOD + 160, S)
    ddim(msp, (ox + PITCH * 2.5, oy + PITCH * 2.5), TUBE_OD / 2, 35, S)
    ddim(msp, (ox + PITCH * 2.5, oy + PITCH * 0.5), TUBE_OD / 2 - TUBE_T, -35, S)
    text(msp, 'A', (ox + MOD + 60, oy + MOD / 2 + 30), 45); text(msp, 'A', (ox - 100, oy + MOD / 2 + 30), 45)
    msp.add_line((ox - 60, oy + MOD / 2), (ox + MOD + 60, oy + MOD / 2), dxfattribs={'layer': 'CENTER'})

    # ---- potongan A-A (kedalaman ke kanan): depan tanaman → tabung → tirai air → bambu → kipas
    sx, sy = 1900, 900
    rect(msp, sx, sy, DEPTH, MOD, 'BAMBOO')
    for r in range(3):
        cz = sy + PITCH / 2 + r * PITCH
        x0 = sx + 20
        for yy in (cz - TUBE_OD / 2, cz + TUBE_OD / 2 - TUBE_T):
            rect(msp, x0, yy, TUBE_L, TUBE_T, 'TERRA')
            h = msp.add_hatch(color=30, dxfattribs={'layer': 'TERRA'}); h.set_pattern_fill('ANSI31', scale=6)
            h.paths.add_polyline_path([(x0, yy), (x0 + TUBE_L, yy), (x0 + TUBE_L, yy + TUBE_T), (x0, yy + TUBE_T)], is_closed=True)
        msp.add_line((x0, cz), (x0 + TUBE_L, cz), dxfattribs={'layer': 'CENTER'})
        # aliran udara (panah)
        msp.add_line((x0 + TUBE_L + 140, cz + 40), (x0 - 160, cz + 40), dxfattribs={'layer': 'WATER'})
        msp.add_solid([(x0 - 160, cz + 40), (x0 - 120, cz + 55), (x0 - 120, cz + 25)], dxfattribs={'layer': 'WATER'})
    wx = sx + 20 + TUBE_L + 6 + MAT / 2
    mx0 = sx + 20 + TUBE_L + 6
    rect(msp, mx0, sy + FRAME, MAT, MOD - 2 * FRAME, 'PLANT')
    hm = msp.add_hatch(color=3, dxfattribs={'layer': 'PLANT'}); hm.set_pattern_fill('ANSI37', scale=10)
    hm.paths.add_polyline_path([(mx0, sy + FRAME), (mx0 + MAT, sy + FRAME), (mx0 + MAT, sy + MOD - FRAME), (mx0, sy + MOD - FRAME)], is_closed=True)
    hdim(msp, (mx0, sy + MOD - FRAME), (mx0 + MAT, sy + MOD - FRAME), sy + MOD + 90, S)
    msp.add_circle((wx, sy + MOD + PIPE_D / 2 + 4), PIPE_D / 2, dxfattribs={'layer': 'OUTLINE'})
    # kipas di belakang
    fx = sx + DEPTH + 20
    rect(msp, fx, sy + (MOD - FAN_BOX) / 2, FAN_BOX_D, FAN_BOX, 'OUTLINE')
    msp.add_line((fx + FAN_BOX_D / 2, sy + MOD / 2 - FAN_D / 2), (fx + FAN_BOX_D / 2, sy + MOD / 2 + FAN_D / 2), dxfattribs={'layer': 'HIDDEN'})
    text(msp, 'SECTION A-A', (sx + 230, sy - 200), 40, align=TA.MIDDLE_CENTER)
    hdim(msp, (sx, sy), (sx + DEPTH, sy), sy - 110, S)
    hdim(msp, (sx + 20, sy + MOD), (sx + 20 + TUBE_L, sy + MOD), sy + MOD + 160, S)
    hdim(msp, (fx, sy + (MOD - FAN_BOX) / 2), (fx + FAN_BOX_D, sy + (MOD - FAN_BOX) / 2), sy - 40, S)
    vdim(msp, (fx + FAN_BOX_D, sy + (MOD - FAN_BOX) / 2), (fx + FAN_BOX_D, sy + (MOD + FAN_BOX) / 2), fx + FAN_BOX_D + 110, S)
    vdim(msp, (sx + 20, sy + PITCH / 2 + TUBE_OD / 2), (sx + 20, sy + PITCH / 2 - TUBE_OD / 2), sx - 90, S)
    labels = [((sx - 160, sy + MOD / 2 + 330), 'AIR OUT (front, cooled)'), ((wx + 130, sy + MOD + 30), 'Drip pipe Ø36'),
              ((sx + DEPTH + 120, sy + 90), 'Wetted coir mat'), ((fx + 110, sy + MOD - 60), 'DC fan Ø600'), ((sx + 30, sy - 40), 'Terracotta–coir tube')]
    for p, s in labels: text(msp, s, p, 28)

    # ---- tampak atas
    tx, ty = 1900, 2300
    rect(msp, tx, ty, MOD, DEPTH, 'BAMBOO')
    for k in range(3):
        cx = tx + PITCH / 2 + k * PITCH
        rect(msp, cx - TUBE_OD / 2, ty + 20, TUBE_OD, TUBE_L, 'TERRA')
        msp.add_line((cx, ty), (cx, ty + DEPTH), dxfattribs={'layer': 'CENTER'})
    rect(msp, tx + 45, ty + 20 + TUBE_L + 6, MOD - 90, MAT, 'PLANT')
    rect(msp, tx + (MOD - FAN_BOX) / 2, ty + DEPTH + 20, FAN_BOX, FAN_BOX_D, 'OUTLINE')
    text(msp, 'TOP VIEW', (tx + MOD / 2, ty - 70), 40, align=TA.MIDDLE_CENTER)
    hdim(msp, (tx, ty + DEPTH + 100), (tx + MOD, ty + DEPTH + 100), ty + DEPTH + 160, S)
    vdim(msp, (tx + MOD, ty), (tx + MOD, ty + DEPTH), tx + MOD + 90, S)
    doc.saveas(os.path.join(HERE, 'AG-01_cassette.dxf'))


# ================================================================ SHEET AG-02: detail (1:5)
def sheet_details():
    S = 5
    doc, msp = new_doc(S)
    sheet(msp, S, 'Details — terracotta–coir tube, bamboo joint, plant insert', 'AG-02', '1 : 5', [
        'Tube wall 28 mm, porosity target 25–35 %, water absorption ≥ 15 % (clay–coir).',
        'Coir fibre 5–15 mm, 15 wt%: burns out during firing, leaving capillary pore channels.',
        'Bamboo frame joints: half-lap, glued (PU) + 2 × M8 stainless bolts per corner.',
        'Plant insert: coco-peat sleeve Ø160 × 150 mm, removable, drip-irrigated.',
        'All dimensions in mm unless noted.'])
    # tabung: tampak depan & potongan memanjang
    c = (330, 1080)
    tube_front(msp, c)
    ddim(msp, c, TUBE_OD / 2, 45, S); ddim(msp, c, TUBE_OD / 2 - TUBE_T, -40, S)
    text(msp, 'TUBE — END VIEW', (c[0], c[1] - 260), 16, align=TA.MIDDLE_CENTER)
    x0, y0 = 650, 935
    for yy in (y0, y0 + TUBE_OD - TUBE_T):
        rect(msp, x0, yy, TUBE_L, TUBE_T, 'TERRA')
        h = msp.add_hatch(color=30, dxfattribs={'layer': 'TERRA'}); h.set_pattern_fill('ANSI31', scale=3)
        h.paths.add_polyline_path([(x0, yy), (x0 + TUBE_L, yy), (x0 + TUBE_L, yy + TUBE_T), (x0, yy + TUBE_T)], is_closed=True)
    msp.add_line((x0 - 20, y0 + TUBE_OD / 2), (x0 + TUBE_L + 20, y0 + TUBE_OD / 2), dxfattribs={'layer': 'CENTER'})
    # pori (lingkaran kecil) dalam dinding
    for i in range(14):
        for yy in (y0 + 9, y0 + 19, y0 + TUBE_OD - 19, y0 + TUBE_OD - 9):
            msp.add_circle((x0 + 12 + i * 20.5, yy), 2.2, dxfattribs={'layer': 'THIN'})
    hdim(msp, (x0, y0), (x0 + TUBE_L, y0), y0 - 50, S)
    vdim(msp, (x0 + TUBE_L, y0), (x0 + TUBE_L, y0 + TUBE_OD), x0 + TUBE_L + 50, S)
    vdim(msp, (x0, y0), (x0, y0 + TUBE_T), x0 - 40, S)
    text(msp, 'TUBE — LONGITUDINAL SECTION', (x0 + TUBE_L / 2, y0 - 120), 16, align=TA.MIDDLE_CENTER)
    # sisipan tanaman
    px, py = 1200, 940
    rect(msp, px, py, 150, 160, 'PLANT'); msp.add_line((px, py + 40), (px + 150, py + 40), dxfattribs={'layer': 'THIN'})
    for j in range(5): leaf(msp, (px + 75, py + 160), 70, math.pi / 2 + (j - 2) * 0.45)
    hdim(msp, (px, py), (px + 150, py), py - 50, S); vdim(msp, (px + 150, py), (px + 150, py + 160), px + 200, S)
    text(msp, 'PLANT INSERT (coco-peat sleeve)', (px + 75, py - 120), 16, align=TA.MIDDLE_CENTER)
    # sambungan bambu (half-lap) + baut
    jx, jy = 250, 430
    rect(msp, jx, jy, 300, 45, 'BAMBOO'); rect(msp, jx, jy, 45, 300, 'BAMBOO')
    msp.add_line((jx, jy + 22.5), (jx + 45, jy + 22.5), dxfattribs={'layer': 'HIDDEN'})
    for b in ((jx + 22.5, jy + 22.5 + 0), (jx + 22.5, jy + 100)):
        msp.add_circle(b, 4.5, dxfattribs={'layer': 'OUTLINE'}); msp.add_circle(b, 8, dxfattribs={'layer': 'THIN'})
    hdim(msp, (jx, jy), (jx + 300, jy), jy - 45, S); hdim(msp, (jx, jy + 300), (jx + 45, jy + 300), jy + 340, S)
    vdim(msp, (jx + 22.5, jy + 22.5), (jx + 22.5, jy + 100), jx - 50, S)
    text(msp, 'BAMBOO CORNER JOINT + M8 BOLTS', (jx + 150, jy - 110), 16, align=TA.MIDDLE_CENTER)
    # sambungan antar-kaset
    kx, ky = 900, 430
    rect(msp, kx, ky, 45, 300, 'BAMBOO'); rect(msp, kx + 47, ky, 45, 300, 'BAMBOO')
    msp.add_line((kx + 46, ky - 20), (kx + 46, ky + 320), dxfattribs={'layer': 'CENTER'})
    rect(msp, kx - 30, ky + 120, 152, 60, 'OUTLINE')
    for b in ((kx + 22.5, ky + 150), (kx + 69.5, ky + 150)): msp.add_circle(b, 4.5, dxfattribs={'layer': 'OUTLINE'})
    hdim(msp, (kx, ky + 300), (kx + 92, ky + 300), ky + 340, S)
    vdim(msp, (kx + 122, ky + 120), (kx + 122, ky + 180), kx + 170, S)
    text(msp, 'CASSETTE-TO-CASSETTE CLAMP (SS plate 152×60×3)', (kx + 46, ky - 110), 16, align=TA.MIDDLE_CENTER)
    doc.saveas(os.path.join(HERE, 'AG-02_details.dxf'))


# ================================================================ SHEET AG-03: halte 6×2 (1:50)
def sheet_busstop():
    S = 50
    doc, msp = new_doc(S)
    sheet(msp, S, 'Bus-stop assembly — 6 × 2 cassettes, solar roof', 'AG-03', '1 : 50', [
        'Wall: 12 cassettes (6 × 2) on marble bench plinth 460 mm high.',
        'Roof: 7600 × 3000 mm, slope 4°, PV array 6 × 110 Wp (660 Wp) + 4 warm LED bars 3000 K.',
        'Battery: LiFePO4 12.8 V 100 Ah in bench; 500 L recirculating tank + roof rainwater + mains make-up.',
        'Sensor nodes: intake (rear) and outlet (front, seating zone h = 1100 mm).',
        'Posts: bamboo-laminated 180 × 180 mm on steel base plates, anchor M16.'])
    ox, oy = 3500, 8200
    W6, H2, Z0 = 6000, 2000, 460
    # bangku
    rect(msp, ox - 400, oy, W6 + 800, Z0, 'OUTLINE')
    for k in range(7): msp.add_line((ox - 400 + k * (W6 + 800) / 6.8, oy), (ox - 400 + k * (W6 + 800) / 6.8 + 300, oy + Z0), dxfattribs={'layer': 'THIN'})
    # kaset
    for mz in range(2):
        for mx in range(6):
            x, y = ox + mx * MOD, oy + Z0 + mz * MOD
            rect(msp, x, y, MOD, MOD, 'BAMBOO')
            for r in range(3):
                for k in range(3):
                    msp.add_circle((x + PITCH / 2 + k * PITCH, y + PITCH / 2 + r * PITCH), TUBE_OD / 2, dxfattribs={'layer': 'TERRA'})
    # tiang & atap
    for sx in (-1, 1):
        px = ox + W6 / 2 + sx * 3250 - 90
        rect(msp, px, oy, 180, 3100, 'OUTLINE')
    msp.add_lwpolyline([(ox + W6 / 2 - 3800, oy + 3100), (ox + W6 / 2 + 3800, oy + 3100), (ox + W6 / 2 + 3800, oy + 3160), (ox + W6 / 2 - 3800, oy + 3160)], close=True, dxfattribs={'layer': 'OUTLINE'})
    for i in range(6): rect(msp, ox + W6 / 2 - 3600 + i * 1200, oy + 3160, 1150, 40, 'WATER')
    # sensor node
    for sx in (-1, 1): rect(msp, ox + W6 / 2 + sx * 3050 - 80, oy + 1100, 160, 120, 'PLANT')
    text(msp, 'FRONT ELEVATION', (ox + W6 / 2, oy - 900), 200, align=TA.MIDDLE_CENTER)
    msp.add_line((ox - 1500, oy), (ox + W6 + 1500, oy), dxfattribs={'layer': 'OUTLINE'})
    hdim(msp, (ox, oy + Z0), (ox + W6, oy + Z0), oy - 400, S)
    hdim(msp, (ox + W6 / 2 - 3800, oy + 3160), (ox + W6 / 2 + 3800, oy + 3160), oy + 3700, S)
    hdim(msp, (ox, oy + Z0 + H2), (ox + MOD, oy + Z0 + H2), oy + Z0 + H2 + 350, S)
    vdim(msp, (ox + W6, oy), (ox + W6, oy + Z0), ox + W6 + 500, S)
    vdim(msp, (ox + W6, oy + Z0), (ox + W6, oy + Z0 + H2), ox + W6 + 500, S)
    vdim(msp, (ox + W6 / 2 + 3250 + 90, oy), (ox + W6 / 2 + 3250 + 90, oy + 3100), ox + W6 + 1300, S)
    text(msp, 'Outlet sensor node', (ox + W6 / 2 + 3150, oy + 1300), 120)
    # tampak samping
    sx0, sy0 = 13600, 8200
    rect(msp, sx0, sy0, 1000, Z0, 'OUTLINE')
    rect(msp, sx0 + 490, sy0 + Z0, DEPTH, H2, 'BAMBOO')
    rect(msp, sx0 + 490 + DEPTH + 20, sy0 + Z0 + 130, FAN_BOX_D, FAN_BOX, 'OUTLINE'); rect(msp, sx0 + 490 + DEPTH + 20, sy0 + Z0 + 1130, FAN_BOX_D, FAN_BOX, 'OUTLINE')
    rect(msp, sx0 - 50 - 90, sy0, 180, 3100, 'OUTLINE'); rect(msp, sx0 + 1700 - 90, sy0, 180, 3100, 'OUTLINE')
    ang = math.radians(4); L = 3000; rx, ry = sx0 - 700, sy0 + 3180
    msp.add_line((rx, ry), (rx + L * math.cos(ang), ry - L * math.sin(ang)), dxfattribs={'layer': 'OUTLINE'})
    msp.add_line((sx0 - 1500, sy0), (sx0 + 3000, sy0), dxfattribs={'layer': 'OUTLINE'})
    for k in range(4):   # arah aliran udara
        y = sy0 + Z0 + 250 + k * 480
        msp.add_line((sx0 + 1400, y), (sx0 - 900, y), dxfattribs={'layer': 'WATER'})
        msp.add_solid([(sx0 - 900, y), (sx0 - 750, y + 60), (sx0 - 750, y - 60)], dxfattribs={'layer': 'WATER'})
    text(msp, 'SIDE ELEVATION', (sx0 + 600, sy0 - 900), 200, align=TA.MIDDLE_CENTER)
    text(msp, 'cool air →  seating', (sx0 - 1450, sy0 + Z0 + 2300), 120)
    text(msp, 'roof slope 4°', (rx + 300, ry + 200), 120)
    hdim(msp, (sx0, sy0), (sx0 + 1000, sy0), sy0 - 400, S)
    hdim(msp, (sx0 - 50, sy0 + 3100), (sx0 + 1700, sy0 + 3100), sy0 + 3700, S)
    # denah
    plx, ply = 3500, 3900
    rect(msp, plx - 400, ply, W6 + 800, 1000, 'OUTLINE')
    rect(msp, plx, ply + 490, W6, DEPTH, 'BAMBOO')
    for mx in range(6): rect(msp, plx + mx * MOD + (MOD - FAN_BOX) / 2, ply + 490 + DEPTH + 20, FAN_BOX, FAN_BOX_D, 'OUTLINE')
    msp.add_lwpolyline([(plx + W6 / 2 - 3800, ply - 600), (plx + W6 / 2 + 3800, ply - 600), (plx + W6 / 2 + 3800, ply + 2400), (plx + W6 / 2 - 3800, ply + 2400)], close=True, dxfattribs={'layer': 'HIDDEN'})
    for sx in (-1, 1):
        for yy in (ply - 90 - 50, ply + 1700 - 90): rect(msp, plx + W6 / 2 + sx * 3250 - 90, yy, 180, 180, 'OUTLINE')
    text(msp, 'PLAN (roof outline dashed)', (plx + W6 / 2, ply + 2750), 200, align=TA.MIDDLE_CENTER)
    vdim(msp, (plx + W6 / 2 + 3800, ply - 600), (plx + W6 / 2 + 3800, ply + 2400), plx + W6 / 2 + 4300, S)
    vdim(msp, (plx - 400, ply), (plx - 400, ply + 1000), plx - 900, S)
    doc.saveas(os.path.join(HERE, 'AG-03_busstop.dxf'))


sheet_cassette(); sheet_details(); sheet_busstop()
print('DXF OK')
