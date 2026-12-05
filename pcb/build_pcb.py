"""
Generates pcb/breather.kicad_pcb: the Breather main board (ATtiny861, through-hole).

Run with KiCad's bundled Python:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 pcb/build_pcb.py

Board coordinates below are in mm from the board's top-left corner. The bottom
edge (y = H) is the edge that faces the case's USB/switch wall.
"""
import os, sys
import pcbnew
from pcbnew import FromMM, VECTOR2I, EDA_ANGLE, DEGREES_T

HERE = os.path.dirname(os.path.abspath(__file__))
FPLIB = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
OUT = os.path.join(HERE, "breather.kicad_pcb")

W, H = 53.0, 36.0          # board size
OX, OY = 100.0, 100.0      # where the board sits on the KiCad page

def P(x, y):
    return VECTOR2I(FromMM(OX + x), FromMM(OY + y))

board = pcbnew.BOARD()
board.SetCopperLayerCount(2)

# ---------------------------------------------------------------- design rules
ds = board.GetDesignSettings()
ds.m_MinClearance = FromMM(0.2)
ds.m_TrackMinWidth = FromMM(0.25)
ds.m_ViasMinSize = FromMM(0.6)
ds.m_MinThroughDrill = FromMM(0.3)
ds.m_CopperEdgeClearance = FromMM(0.5)
nc = ds.m_NetSettings.GetDefaultNetclass()
nc.SetClearance(FromMM(0.25))
nc.SetTrackWidth(FromMM(0.4))
nc.SetViaDiameter(FromMM(0.8))
nc.SetViaDrill(FromMM(0.4))

# ---------------------------------------------------------------- nets
NETS = ["GND", "VCC", "VOUT", "VBAT+", "VBAT-", "MOSI", "MISO", "SCK", "RST",
        "LED_RAW", "DIN", "MOT_DRV", "MOT_B", "MOT_N"]
net = {}
for n in NETS:
    ni = pcbnew.NETINFO_ITEM(board, n)
    board.Add(ni)
    net[n] = ni

# ---------------------------------------------------------------- parts
# ref, lib, footprint, value, (x, y) of pad 1, rotation deg, {pad: net}
PARTS = [
    ("U1", "Package_DIP", "DIP-20_W7.62mm_Socket", "ATtiny861A-PU", (25.0, 9.0), 0,
        {"1": "MOSI", "2": "MISO", "3": "SCK", "5": "VCC", "6": "GND", "8": "MOT_DRV",
         "10": "RST", "14": "LED_RAW", "15": "VCC", "16": "GND"}),
    ("J2", "Connector_PinHeader_2.54mm", "PinHeader_1x06_P2.54mm_Vertical", "ISP to FTDI", (25.0, 3.0), 90,
        {"1": "MOSI", "2": "MISO", "3": "SCK", "4": "VCC", "5": "RST", "6": "GND"}),
    ("J3", "Connector_PinHeader_2.54mm", "PinHeader_1x04_P2.54mm_Vertical", "TP4056 wires", (3.0, 3.4), 90,
        {"1": "VOUT", "2": "VBAT+", "3": "VBAT-", "4": "GND"}),
    ("J1", "Connector_JST", "JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical", "LiPo", (15.0, 3.0), 0,
        {"1": "VBAT+", "2": "VBAT-"}),
    ("C1", "Capacitor_THT", "C_Disc_D5.0mm_W2.5mm_P2.50mm", "100nF", (20.6, 19.16), -90,
        {"1": "VCC", "2": "GND"}),
    ("R3", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "10k", (20.0, 24.5), -90,
        {"1": "VCC", "2": "RST"}),
    ("D1", "Diode_THT", "D_DO-35_SOD27_P7.62mm_Horizontal", "1N4148", (36.5, 7.5), 0,
        {"1": "VCC", "2": "MOT_N"}),
    ("R1", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "330R", (36.0, 11.5), 0,
        {"1": "LED_RAW", "2": "DIN"}),
    ("J4", "Connector_PinHeader_2.54mm", "PinHeader_1x03_P2.54mm_Vertical", "LED strip", (49.5, 6.5), 0,
        {"1": "VCC", "2": "DIN", "3": "GND"}),
    ("C3", "Capacitor_THT", "C_Disc_D5.0mm_W2.5mm_P2.50mm", "100nF", (36.3, 19.16), -90,
        {"1": "VCC", "2": "GND"}),
    ("C2", "Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "470uF 6.3V", (40.5, 19.5), 0,
        {"1": "VCC", "2": "GND"}),
    ("J5", "Connector_PinHeader_2.54mm", "PinHeader_1x02_P2.54mm_Vertical", "Motor", (49.5, 16.0), 0,
        {"1": "VCC", "2": "MOT_N"}),
    ("R2", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "1k", (36.0, 25.5), 0,
        {"1": "MOT_DRV", "2": "MOT_B"}),
    ("Q1", "Package_TO_SOT_THT", "TO-92_Inline_Wide", "PN2222A", (45.9, 26.0), 0,
        {"1": "GND", "2": "MOT_B", "3": "MOT_N"}),       # PN2222A: 1=E 2=B 3=C
    ("SW1", "Button_Switch_THT", "SW_Slide_SPDT_Angled_CK_OS102011MA1Q", "Power", (40.5, H - 2.3), 0,
        {"1": "VCC", "2": "VOUT"}),
]

fps = {}
for ref, lib, name, val, (x, y), rot, pads in PARTS:
    fp = pcbnew.FootprintLoad(f"{FPLIB}/{lib}.pretty", name)
    fp.SetReference(ref)
    fp.SetValue(val)
    fp.SetPosition(P(x, y))
    fp.SetOrientation(EDA_ANGLE(rot, DEGREES_T))
    for p in fp.Pads():
        n = p.GetNumber()
        if n in pads:
            p.SetNet(net[pads[n]])
    board.Add(fp)
    fps[ref] = fp

def pad(ref, num):
    for p in fps[ref].Pads():
        if p.GetNumber() == str(num):
            v = p.GetPosition()
            return (round(pcbnew.ToMM(v.x) - OX, 3), round(pcbnew.ToMM(v.y) - OY, 3))
    raise KeyError((ref, num))

if __name__ == "__main__" and "--pads" in sys.argv:
    for ref, *_ , pads in PARTS:
        print(ref, {n: pad(ref, n) for n in sorted(pads, key=lambda s: int(s))})
    for ref, fp in fps.items():
        bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        print(f"  {ref} courtyard x {pcbnew.ToMM(bb.GetLeft())-OX:.2f}..{pcbnew.ToMM(bb.GetRight())-OX:.2f}"
              f"  y {pcbnew.ToMM(bb.GetTop())-OY:.2f}..{pcbnew.ToMM(bb.GetBottom())-OY:.2f}")
    sys.exit(0)

# ---------------------------------------------------------------- tracks
F, B = pcbnew.F_Cu, pcbnew.B_Cu
SIG, PWR = 0.3, 0.5

def track(n, layer, pts, w):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2))
        t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(net[n])
        board.Add(t)

# ISP lines, header -> chip (top)
track("MOSI", F, [pad("J2", 1), pad("U1", 1)], SIG)
track("MISO", F, [pad("J2", 2), (27.54, 10.24), (26.24, 11.54), pad("U1", 2)], SIG)
track("SCK",  F, [pad("J2", 3), (30.08, 12.78), (28.78, 14.08), pad("U1", 3)], SIG)
# RESET (bottom): header -> down the right of the chip -> under it -> pin 10 and R3
track("RST", B, [pad("J2", 5), (35.16, 5.0), (34.3, 5.86), (34.3, 33.6), (25.0, 33.6), pad("U1", 10)], SIG)
track("RST", B, [(25.0, 33.6), (20.8, 33.6), (20.0, 32.8), pad("R3", 2)], SIG)
# LED data: pin 14 -> R1 -> strip DIN (top)
track("LED_RAW", F, [pad("U1", 14), (34.3, 22.56), (34.3, 12.5), pad("R1", 1)], SIG)
track("DIN", F, [pad("R1", 2), (46.0, 9.04), pad("J4", 2)], SIG)
# Motor: pin 8 -> R2 -> Q1 base (top); collector -> motor- and diode anode (bottom)
track("MOT_DRV", F, [pad("U1", 8), (26.27, 28.05), (34.5, 28.05), (36.0, 26.55), pad("R2", 1)], SIG)
track("MOT_B", F, [pad("R2", 2), (44.9, 24.2), (47.6, 24.2), (48.44, 25.04), pad("Q1", 2)], SIG)
track("MOT_N", B, [pad("Q1", 3), (50.98, 20.06), pad("J5", 2), (46.6, 15.64), (46.6, 9.0), pad("D1", 2)], PWR)
# Battery: JST -> TP4056 B+/B- pads
track("VBAT+", F, [pad("J3", 2), (5.54, 5.6), (13.4, 5.6), (15.0, 4.0), pad("J1", 1)], PWR)
track("VBAT-", B, [pad("J3", 3), (8.08, 5.2), (16.0, 5.2), (17.0, 4.2), pad("J1", 2)], PWR)
# TP4056 OUT+ -> switch (top, around the left and bottom edges)
track("VOUT", F, [pad("J3", 1), (1.6, 4.8), (1.6, 34.6), (36.3, 34.6), (36.3, 31.0), (41.6, 31.0),
                  (42.5, 31.9), pad("SW1", 2)], PWR)
# VCC, left group (top): C1 - pin 5 - R3, pin 5 - pin 15 (AVCC) inside the socket
track("VCC", F, [pad("C1", 1), (22.4, 19.16)], PWR)
track("VCC", F, [(22.4, 19.16), pad("U1", 5)], PWR)
track("VCC", F, [(22.4, 19.16), (22.4, 22.1), pad("R3", 1)], PWR)
track("VCC", F, [pad("U1", 5), (26.3, 20.43), (31.3, 20.43), pad("U1", 15)], PWR)
# VCC, header -> D1 -> strip + -> motor + (top)
track("VCC", F, [pad("J2", 4), (32.62, 5.6), (34.4, 7.4), pad("D1", 1)], PWR)
track("VCC", F, [pad("D1", 1), (38.0, 6.0), (48.0, 6.0), pad("J4", 1)], PWR)
track("VCC", F, [pad("J4", 1), (51.7, 6.5), (51.7, 15.0), (50.7, 16.0), pad("J5", 1)], PWR)
# VCC (bottom): header -> chip pin 5; D1 -> C3 -> C2 -> switch
track("VCC", B, [pad("J2", 4), (31.4, 4.6), (23.2, 4.6), (23.2, 17.6), pad("U1", 5)], PWR)
track("VCC", B, [pad("D1", 1), (37.6, 8.6), (37.6, 18.0), pad("C3", 1)], PWR)
track("VCC", B, [pad("C3", 1), pad("C2", 1)], PWR)
track("VCC", B, [pad("C2", 1), pad("SW1", 1)], PWR)
# AGND (pin 16) -> GND (pin 6), bottom, between the socket rows
track("GND", B, [pad("U1", 16), (30.08, 19.16), (27.54, 21.7), pad("U1", 6)], PWR)

# ---------------------------------------------------------------- outline
def line(layer, a, b, w=0.1):
    s_ = pcbnew.PCB_SHAPE(board); s_.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s_.SetStart(P(*a)); s_.SetEnd(P(*b)); s_.SetLayer(layer); s_.SetWidth(FromMM(w))
    board.Add(s_)

def rect(layer, x1, y1, x2, y2, w=0.1):
    for a, b in [((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))]:
        line(layer, a, b, w)

# Outline: square on the left (sits against the case's straight battery divider),
# r = 3 mm on the right so the board clears the case's rounded inner corners.
CR = 3.0
def arc(layer, start, mid, end, w=0.1):
    a = pcbnew.PCB_SHAPE(board); a.SetShape(pcbnew.SHAPE_T_ARC)
    a.SetArcGeometry(P(*start), P(*mid), P(*end)); a.SetLayer(layer); a.SetWidth(FromMM(w))
    board.Add(a)
k = CR * (1 - 0.7071068)
line(pcbnew.Edge_Cuts, (0, 0), (W - CR, 0))
arc(pcbnew.Edge_Cuts, (W - CR, 0), (W - k, k), (W, CR))
line(pcbnew.Edge_Cuts, (W, CR), (W, H - CR))
arc(pcbnew.Edge_Cuts, (W, H - CR), (W - k, H - k), (W - CR, H))
line(pcbnew.Edge_Cuts, (W - CR, H), (0, H))
line(pcbnew.Edge_Cuts, (0, H), (0, 0))

# ---------------------------------------------------------------- silkscreen
def text(s_, x, y, layer=pcbnew.F_SilkS, h=0.8, just=0):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s_); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(h), FromMM(h))); t.SetTextThickness(FromMM(h * 0.15))
    if just < 0: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    if just > 0: t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    if layer in (pcbnew.B_SilkS,): t.SetMirrored(True)
    board.Add(t)

# TP4056 module footprint area (stick it down with foam tape, USB-C at the edge)
rect(pcbnew.F_SilkS, 0.75, 7.0, 18.25, H - 0.3, 0.15)
text("TP4056", 9.5, 18.0, h=1.4)
text("USB-C module", 9.5, 20.2, h=1.0)
text("(foam tape)", 9.5, 22.2, h=0.9)
text("USB-C", 9.5, H - 1.6, h=1.0)
for x, s_ in zip((3.0, 5.54, 8.08, 10.62), ("O+", "B+", "B-", "O-")):
    text(s_, x, 1.2, h=0.8)
text("+", 15.0, 6.45, h=0.8); text("-", 17.0, 6.45, h=0.8); text("LiPo", 21.3, 5.8, h=0.8)
for x, s_ in zip((25.0, 27.54, 30.08, 32.62, 35.16, 37.7), ("DTR", "RXD", "TXD", "VCC", "CTS", "GND")):
    text(s_, x, 1.0, h=0.8)
for y, s_ in zip((6.5, 9.04, 11.58), ("+V", "DIN", "GND")):
    text(s_, 47.9, y, h=0.8, just=1)
text("M+", 47.9, 16.0, h=0.8, just=1); text("M-", 47.9, 18.54, h=0.8, just=1)
text("E B C", 48.44, 29.0, h=0.8)
text("ON/OFF", 42.5, 29.6, h=0.8)

# back side, in the pad-free area under the TP4056: title + notes
for y, s_, h in [(10.0, "BREATHER v1", 1.6), (13.0, "ATtiny861", 1.0), (15.0, "sdcharle/breather", 0.9),
                 (19.0, "Program via ISP", 0.9), (21.0, "with SW1 OFF", 0.9),
                 (25.0, "Q1 PN2222A", 0.9), (27.0, "E-B-C, flat front", 0.9)]:
    text(s_, 9.5, y, pcbnew.B_SilkS, h=h)

# reference designators: move the ones that collide, hide the ones a label already covers
REF_MOVE = {"C1": (21.2, 16.6), "C3": (36.3, 16.6), "R1": (39.8, 13.6)}
REF_HIDE = {"J1", "J3", "J4", "J5", "SW1"}
for ref, fp in fps.items():
    if ref in REF_MOVE:
        fp.Reference().SetPosition(P(*REF_MOVE[ref]))
    if ref in REF_HIDE:
        fp.Reference().SetVisible(False)

# ---------------------------------------------------------------- GND pour, both layers
for layer in (F, B):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer); z.SetNet(net["GND"])
    z.SetLocalClearance(FromMM(0.3))
    z.SetMinThickness(FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(0, 0), (W, 0), (W, H), (0, H)]:
        ol.Append(FromMM(OX + x), FromMM(OY + y))
    board.Add(z)

# Q1's emitter sits in a narrow gap on the top layer: connect it solid
for p_ in fps["Q1"].Pads():
    if p_.GetNumber() == "1":
        p_.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)

pcbnew.ZONE_FILLER(board).Fill(board.Zones())
board.BuildConnectivity()
pcbnew.SaveBoard(OUT, board)
print("saved", OUT)
