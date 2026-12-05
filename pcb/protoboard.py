"""
Draws docs/protoboard.svg: the Breather circuit laid out on 21 x 14 hole perfboard
(2.54 mm pitch, 53 x 36 mm), same footprint and orientation as the PCB.
Run: python3 pcb/protoboard.py
Hole coordinates are (column, row) from the top-left hole, viewed from the component side.
"""
import os
COLS, ROWS = 21, 14
S = 34                      # px per hole
MX, MY = 70, 120            # margins
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "protoboard.svg")

NETC = {"VCC": "#ff4d6d", "GND": "#9aa3b5", "VOUT": "#ff9e3d", "VBAT+": "#ff6fb5", "VBAT-": "#b48cff",
        "MOSI": "#5be38a", "MISO": "#c792ff", "SCK": "#3ad6ff", "RST": "#ffb020", "LED_RAW": "#7fe0ff",
        "DIN": "#7fe0ff", "MOT_DRV": "#f2e86d", "MOT_B": "#f2e86d", "MOT_N": "#e07a5f"}

def X(c): return MX + c * S
def Y(r): return MY + r * S

o = []
a = o.append
W, H = MX * 2 + (COLS - 1) * S + 420, MY + (ROWS - 1) * S + 260
a(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
  'font-family="\'JetBrains Mono\',\'SF Mono\',Menlo,Consolas,monospace">')
a(f'<rect width="{W}" height="{H}" fill="#0b1020"/>')
a('<text x="40" y="50" fill="#fff" font-size="28" font-weight="800" letter-spacing="5">BREATHER</text>')
a('<text x="40" y="76" fill="#8f9bbf" font-size="13">Protoboard layout · 21 × 14 holes (53 × 36 mm) · component side · '
  'same footprint as pcb/breather.kicad_pcb</text>')

# board + holes
a(f'<rect x="{X(0)-S*0.6}" y="{Y(0)-S*0.6}" width="{(COLS-1)*S+S*1.2}" height="{(ROWS-1)*S+S*1.2}" rx="6" '
  'fill="#2b4a2b" stroke="#4f7a4f" stroke-width="2"/>')
for c in range(COLS):
    a(f'<text x="{X(c)}" y="{Y(0)-S*0.9}" text-anchor="middle" fill="#6b7aa1" font-size="10">{c}</text>')
for r in range(ROWS):
    a(f'<text x="{X(0)-S*0.95}" y="{Y(r)+4}" text-anchor="middle" fill="#6b7aa1" font-size="10">{r}</text>')
for c in range(COLS):
    for r in range(ROWS):
        a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="4" fill="#c9a24a" opacity="0.55"/>')

# TP4056 module footprint (foam-taped, USB-C over the bottom edge)
a(f'<rect x="{X(0)-S*0.45}" y="{Y(2.6)}" width="{S*6.9}" height="{Y(13)+S*0.6-Y(2.6)}" rx="4" fill="#1b2f5e" '
  'fill-opacity="0.75" stroke="#3b5bb0" stroke-width="2" stroke-dasharray="6 4"/>')
a(f'<text x="{X(3)}" y="{Y(7.4)}" text-anchor="middle" fill="#e6ecff" font-size="16" font-weight="700">TP4056</text>')
a(f'<text x="{X(3)}" y="{Y(8)}" text-anchor="middle" fill="#c9d3f5" font-size="11">USB-C module</text>')
a(f'<text x="{X(3)}" y="{Y(8.5)}" text-anchor="middle" fill="#c9d3f5" font-size="11">on foam tape</text>')
a(f'<text x="{X(3)}" y="{Y(13)+S*1.25}" text-anchor="middle" fill="#ff9e3d" font-size="12">▼ USB-C at board edge</text>')

# parts: (label, [(c, r, pin label)], body rect (c1, r1, c2, r2) or None, colour)
def part(label, pins, body=None, col="#e6ecff", lab_at=None):
    if body:
        c1, r1, c2, r2 = body
        a(f'<rect x="{X(c1)-S*0.42}" y="{Y(r1)-S*0.42}" width="{(c2-c1)*S+S*0.84}" height="{(r2-r1)*S+S*0.84}" '
          f'rx="5" fill="#111729" fill-opacity="0.85" stroke="{col}" stroke-width="1.6"/>')
    for c, r, t in pins:
        a(f'<circle cx="{X(c)}" cy="{Y(r)}" r="6.5" fill="#d4a94a" stroke="#0b1020" stroke-width="1.5"/>')
        if t:
            a(f'<text x="{X(c)}" y="{Y(r)-S*0.32}" text-anchor="middle" fill="#c9d3f5" font-size="9">{t}</text>')
    if label:
        lx, ly = lab_at if lab_at else (pins[0][0], pins[0][1] + 0.6)
        a(f'<text x="{X(lx)}" y="{Y(ly)+4}" text-anchor="middle" fill="{col}" font-size="11" font-weight="700">{label}</text>')

part("U1 ATtiny861 (socket)", [(9, 2 + n, str(n)) for n in range(1, 11)] + [(12, 23 - n, str(n)) for n in range(11, 21)],
     (9, 3, 12, 12), lab_at=(10.5, 13.05))
part("TP4056 wires", [(1, 1, "O+"), (2, 1, "B+"), (3, 1, "B-"), (4, 1, "O-")], (1, 1, 4, 1), lab_at=(2.5, 0.25))
part("LiPo pigtail", [(6, 1, "+"), (7, 1, "-")], (6, 1, 7, 1), lab_at=(6.5, 0.25))
part("ISP → FTDI", [(9, 1, "DTR"), (10, 1, "RXD"), (11, 1, "TXD"), (12, 1, "VCC"), (13, 1, "CTS"), (14, 1, "GND")],
     (9, 1, 14, 1), lab_at=(11.5, 0.25))
part("C1", [(8, 7, ""), (8, 8, "")], (8, 7, 8, 8), lab_at=(7.3, 7.6))
part("R3 10k", [(8, 9, ""), (8, 12, "")], (8, 9, 8, 12), lab_at=(7.0, 10.6))
part("C3", [(13, 7, ""), (13, 8, "")], (13, 7, 13, 8), lab_at=(13.75, 7.6))
part("R1 330", [(13, 9, ""), (16, 9, "")], (13, 9, 16, 9), lab_at=(14.5, 9.9))
part("D1", [(14, 3, "K"), (17, 3, "A")], (14, 3, 17, 3), lab_at=(15.5, 3.9))
part("C2 470µ", [(15, 6, "+"), (16, 6, "−")], (15, 5.3, 16, 6.7), lab_at=(15.5, 7.65))
part("R2 1k", [(14, 12, ""), (17, 12, "")], (14, 12, 17, 12), lab_at=(15.5, 11.45))
part("Q1 PN2222A", [(17, 10, "E"), (18, 10, "B"), (19, 10, "C")], (17, 10, 19, 10), lab_at=(18, 10.9))
part("LED", [(20, 4, "+V"), (20, 5, "DIN"), (20, 6, "GND")], (20, 4, 20, 6), lab_at=(20, 3.2))
part("MOTOR", [(20, 8, "M+"), (20, 9, "M−")], (20, 8, 20, 9), lab_at=(20, 7.2))
part("SW1", [(15, 13, "1"), (16, 13, "COM"), (17, 13, "3")], (15, 13, 17, 13), lab_at=(19, 13.1))
a(f'<rect x="{X(15.6)}" y="{Y(13)+S*0.4}" width="{S*0.8}" height="{S*0.7}" fill="#9aa3b5"/>')   # lever

# connections on the solder side: (net, [(c, r), ...], kind)  kind: "bridge" = solder bridge
# between neighbouring holes, "wire" = insulated wire
CONN = [
    ("MOSI", [(9, 1), (9, 3)], "wire"),
    ("MISO", [(10, 1), (10, 2), (9, 4)], "wire"),
    ("SCK",  [(11, 1), (11, 2), (10, 4), (9, 5)], "wire"),
    ("RST",  [(13, 1), (13, 2), (11, 3), (10.5, 12.5), (9, 12)], "wire"),
    ("RST",  [(8, 12), (9, 12)], "bridge"),
    ("VCC",  [(8, 7), (9, 7)], "bridge"),
    ("GND",  [(8, 8), (9, 8)], "bridge"),
    ("VCC",  [(8, 7), (7, 7), (7, 9), (8, 9)], "wire"),
    ("VCC",  [(9, 7), (10, 7.5), (11, 8), (12, 8)], "wire"),
    ("GND",  [(9, 8), (10, 8.5), (11, 7), (12, 7)], "wire"),
    ("GND",  [(12, 7), (13, 7)], "bridge"),
    ("VCC",  [(12, 8), (13, 8)], "bridge"),
    ("LED_RAW", [(12, 9), (13, 9)], "bridge"),
    ("DIN",  [(16, 9), (18, 7), (19, 5), (20, 5)], "wire"),
    ("VCC",  [(12, 1), (12, 2), (14, 2), (14, 3)], "wire"),
    ("VCC",  [(14, 3), (14, 4.5), (15, 6)], "wire"),
    ("VCC",  [(13, 8), (14, 7), (15, 6)], "wire"),
    ("VCC",  [(14, 3), (14.5, 2.4), (19.5, 2.4), (20, 4)], "wire"),
    ("VCC",  [(20, 4), (20.55, 6), (20, 8)], "wire"),
    ("VCC",  [(15, 6), (14.5, 8), (14.5, 11), (15, 13)], "wire"),
    ("GND",  [(16, 6), (18, 6), (20, 6)], "wire"),
    ("GND",  [(13, 7), (14.2, 6.6), (16, 6)], "wire"),
    ("GND",  [(16, 6), (16.5, 8), (17, 10)], "wire"),
    ("GND",  [(14, 1), (15, 1.6), (15.5, 4.2), (16, 6)], "wire"),
    ("GND",  [(4, 1), (5, 2), (7.5, 2), (8, 4), (8, 8)], "wire"),
    ("MOT_DRV", [(9, 10), (10.5, 11), (13, 11.4), (14, 12)], "wire"),
    ("MOT_B", [(17, 12), (18, 10)], "wire"),
    ("MOT_N", [(19, 10), (19.6, 9.5), (20, 9)], "wire"),
    ("MOT_N", [(17, 3), (18.3, 4), (19.3, 8), (20, 9)], "wire"),
    ("VBAT+", [(2, 1), (3, 2.2), (5.5, 2.2), (6, 1)], "wire"),
    ("VBAT-", [(3, 1), (4, 0.4), (6.5, 0.4), (7, 1)], "wire"),
    ("VOUT", [(1, 1), (0.3, 2), (0.3, 13.5), (16, 13.6), (16, 13)], "wire"),
]
a('<g fill="none" stroke-linecap="round" stroke-linejoin="round">')
for n, pts, kind in CONN:
    d = "M" + " L".join(f"{X(c):.1f} {Y(r):.1f}" for c, r in pts)
    if kind == "bridge":
        a(f'<path d="{d}" stroke="#e6ecff" stroke-width="7" opacity="0.9"/>')
        a(f'<path d="{d}" stroke="{NETC[n]}" stroke-width="2.5"/>')
    else:
        a(f'<path d="{d}" stroke="{NETC[n]}" stroke-width="3" opacity="0.9" stroke-dasharray="9 4"/>')
a('</g>')

# legend
lx, ly = X(COLS - 1) + S * 1.6, Y(0) - 10
a(f'<rect x="{lx-14}" y="{ly-24}" width="370" height="{len(NETC)*22+120}" rx="10" fill="#0f1630" stroke="#26304f"/>')
a(f'<text x="{lx}" y="{ly}" fill="#fff" font-size="14" font-weight="700" letter-spacing="2">SOLDER SIDE</text>')
a(f'<path d="M{lx} {ly+20} H{lx+40}" stroke="#e6ecff" stroke-width="7"/><path d="M{lx} {ly+20} H{lx+40}" stroke="#ff4d6d" stroke-width="2.5"/>')
a(f'<text x="{lx+52}" y="{ly+24}" fill="#e6ecff" font-size="12">solder bridge to the next hole</text>')
a(f'<path d="M{lx} {ly+44} H{lx+40}" stroke="#ff4d6d" stroke-width="3" stroke-dasharray="9 4"/>')
a(f'<text x="{lx+52}" y="{ly+48}" fill="#e6ecff" font-size="12">insulated wire, hole to hole</text>')
seen = []
for i, (n, c) in enumerate([(k, v) for k, v in NETC.items() if v not in seen and not seen.append(v)]):
    pass
y0 = ly + 76
for i, n in enumerate(["VCC", "GND", "VOUT", "VBAT+", "VBAT-", "MOSI", "MISO", "SCK", "RST", "DIN", "MOT_DRV", "MOT_N"]):
    yy = y0 + i * 22
    a(f'<path d="M{lx} {yy} H{lx+40}" stroke="{NETC[n]}" stroke-width="4"/>')
    desc = {"VCC": "switched battery +", "GND": "ground (TP4056 OUT−)", "VOUT": "TP4056 OUT+ → switch",
            "VBAT+": "battery + → TP4056 B+", "VBAT-": "battery − → TP4056 B−", "MOSI": "ISP DTR → pin 1",
            "MISO": "ISP RXD ← pin 2", "SCK": "ISP TXD → pin 3", "RST": "ISP CTS → pin 10, R3",
            "DIN": "pin 14 → R1 → strip DIN", "MOT_DRV": "pin 8 → R2 → Q1 base", "MOT_N": "Q1 C, D1 A, motor −"}[n]
    a(f'<text x="{lx+52}" y="{yy+4}" fill="#e6ecff" font-size="12">{n:<8} {desc}</text>')

notes = ["Component side shown; wires run on the back, so they appear mirrored there.",
         "Cut the board to 21 × 14 holes. TP4056 sits on foam tape over cols 0–6, rows 3–13,",
         "USB-C flush with the bottom edge. Wire its O+/B+/B−/O− pads to the row-1 holes.",
         "SW1: any 2.54 mm-pitch right-angle SPDT slide switch, lever over the bottom edge.",
         "Q1: PN2222A, flat face toward the bottom edge (E-B-C left to right). D1: stripe = K = VCC."]
for i, t in enumerate(notes):
    a(f'<text x="40" y="{Y(ROWS-1)+S*2.4+i*20}" fill="#8f9bbf" font-size="12">• {t}</text>')
a('</svg>')
open(OUT, "w").write("\n".join(o) + "\n")
print("wrote", os.path.normpath(OUT))
