"""DeskController v3 design: parts, nets, schematic + board placement, routing.

Single-sided board: every track is on the bottom copper (B.Cu), SMD parts sit on the bottom,
through-hole connectors on top. No vias, no top copper.

Board coordinates in mm, origin = board top-left (pcb.py adds the page offset).
pcb tuple = (x, y, rot[, "B"])  -> "B" = SMD part on the bottom (solder) side.
Track points are (x, y), "REF.PAD" (that pad's centre) or ("REF.PAD", dx, dy) (pad centre + offset).
"""
PROJECT = "/Users/heinrichkahler/Documents/KiCad/10.0/projects/DeskController"
NAME = "DeskController"
BOARD_W, BOARD_H = 114.0, 83.0

FP_TERM2 = "DeskController:TerminalBlock_1x02_P5.00mm"
FP_BARRIER2 = "DeskController:TerminalBlock_Barrier_1x02_P7.62mm"
FP_JACK = "Connector_BarrelJack:BarrelJack_Horizontal"
FP_USB = "Connector_USB:USB_A_Molex_67643_Horizontal"
FP_R = "Resistor_SMD:R_1206_3216Metric"
FP_LED = "LED_SMD:LED_1206_3216Metric"
FP_OPTO = "Package_DIP:SMDIP-4_W9.53mm"
FP_H2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
FP_SJ3 = "DeskController:SolderJumper-3_Open_Pad1.5x2.0mm_Gap0.5mm"

ESP_PINS = {
    1: "EN", 2: "VP_IO36", 3: "VN_IO39", 4: "IO34", 5: "IO35", 6: "IO32", 7: "IO33",
    8: "IO25", 9: "IO26", 10: "IO27", 11: "IO14", 12: "IO12", 13: "IO13", 14: "GND", 15: "VIN",
    16: "IO23", 17: "IO22", 18: "TXD0", 19: "RXD0", 20: "IO21", 21: "IO19", 22: "IO18",
    23: "IO5", 24: "IO17", 25: "IO16", 26: "IO4", 27: "IO2", 28: "IO15", 29: "GND", 30: "3V3",
}
HDR_NETS = ["IO23", "IO22", "TXD0", "RXD0", "IO21", "IO19", "IO18", "IO5", "IO17", "IO16",
            "IO4", "IO2", "IO15", "GND", "+3V3"]
# channel (left -> right on the board): (ESP pin, GPIO name)
SW_GPIO = {1: (8, "IO25"), 2: (7, "IO33"), 3: (6, "IO32")}
BTN_GPIO = {1: (13, "IO13"), 2: (11, "IO14"), 3: (10, "IO27"), 4: (9, "IO26")}

# ESP32 DevKit placement: rotated so the antenna points right and USB points left.
# Top header row (pins 1..15) at y = ESP_Y, pin k at x = ESP_X - 2.54*(k-1); bottom row (16..30) at y = ESP_Y + 25.4.
ESP_X, ESP_Y = 48.0, 49.5


def esp_x(pin):
    return round(ESP_X - 2.54 * ((pin - 1) % 15), 2)


C = {}


def add(ref, lib, value, fp, sch, pcb, nets):
    C[ref] = dict(lib=lib, value=value, fp=fp, sch=sch, pcb=pcb, nets=nets, units=None)


# ---------------- 12 V ----------------
# J1..J3: identical 7.62mm barrier terminals side by side on the top edge, all on the same 12V/GND
TERM12_X = {"J1": 40.0, "J2": 56.0, "J3": 72.0}  # pin 1 (GND, left); pin 2 (+12V) is 7.62mm to the right
TERM12_Y = 10.5
TRUNK_Y = 14.5                                  # 12V trunk along the top, just below J1..J3
RX = 92.0                                       # 12V drop to the barrel jacks (right-hand column)
add("J1", "Connector:Screw_Terminal_01x02", "12V IN (barrier terminal, 7.62mm)", FP_BARRIER2,
    (45.72, 50.8, 0), (TERM12_X["J1"], TERM12_Y, 0), {"1": "GND", "2": "+12V"})
add("J2", "Connector:Screw_Terminal_01x02", "12V OUT direct A (barrier, 7.62mm)", FP_BARRIER2,
    (45.72, 78.74, 0), (TERM12_X["J2"], TERM12_Y, 0), {"1": "GND", "2": "+12V"})
add("J3", "Connector:Screw_Terminal_01x02", "12V OUT direct B (barrier, 7.62mm)", FP_BARRIER2,
    (45.72, 101.6, 0), (TERM12_X["J3"], TERM12_Y, 0), {"1": "GND", "2": "+12V"})
add("C1", "Device:C_Polarized", "470uF 25V", "Capacitor_SMD:CP_Elec_10x10",
    (66.04, 50.8, 0), (72, 22, 270, "B"), {"1": "+12V", "2": "GND"})
add("R1", "Device:R", "2k2", FP_R, (83.82, 50.8, 0), (87.5, 20, 270, "B"), {"1": "+12V", "2": "LED12_A"})
add("D1", "Device:LED", "12V (green)", FP_LED, (101.6, 50.8, 0), (87.5, 25, 90, "B"),
    {"1": "GND", "2": "LED12_A"})
add("J4", "Connector:Barrel_Jack_Switch", "12V OUT USB hub", FP_JACK, (78.74, 78.74, 0), (100, 9.5, 180),
    {"1": "+12V", "2": "GND", "3": "NC"})
add("J5", "Connector:Barrel_Jack_Switch", "12V OUT USB charger", FP_JACK, (78.74, 101.6, 0), (100, 24, 180),
    {"1": "+12V", "2": "GND", "3": "NC"})

# ---------------- 5 V ----------------
# ZX-001 stands upright (rotated 90): IN+/IN- at the top on the 12V trunk, OUT+/OUT- at the bottom.
# OUT+ sits level with the gap between the ESP header rows so 5V runs straight left to VIN under the module.
BUCK_X, BUCK_Y = 63.0, ESP_Y + 8.5          # OUT+ pad; IN+ is 39.5mm above it
BUS_X = 97.0                                 # 5V bus to the USB sockets
add("U2", "DeskController:Buck_Module", "LM2596S ZX-001 (5.0V)", "DeskController:Buck_LM2596S_ZX-001",
    (144.78, 50.8, 0), (BUCK_X, BUCK_Y, 90), {"1": "+12V", "2": "GND", "3": "+5V", "4": "GND"})
add("C2", "Device:C_Polarized", "470uF 10V", "Capacitor_SMD:CP_Elec_8x10",
    (170.18, 50.8, 0), (85, 68, 90, "B"), {"1": "+5V", "2": "GND"})
add("R2", "Device:R", "1k", FP_R, (187.96, 50.8, 0), (75, 72, 90, "B"), {"1": "+5V", "2": "LED5_A"})
add("D2", "Device:LED", "5V (green)", FP_LED, (205.74, 50.8, 0), (75, 66, 270, "B"),
    {"1": "GND", "2": "LED5_A"})
USB_Y = (41, 58.5, 76)
for i, (ref, val) in enumerate([("J6", "5V USB HDMI switch 1"), ("J7", "5V USB HDMI switch 2"), ("J8", "5V USB USB switch")]):
    d = "USB%d_D" % (i + 1)
    add(ref, "Connector:USB_A", val, FP_USB, (144.78, 81.28 + 30.48 * i, 0), (101, USB_Y[i], 90),
        {"1": "+5V", "2": d, "3": d, "4": "GND", "SH": "GND"})
add("J16", "Connector:Conn_01x02_Pin", "5V aux (display power)", FP_H2,
    (190.5, 83.82, 0), (55.62, ESP_Y + 30.5, 270), {"1": "+5V", "2": "GND"})

# ---------------- ESP32 + expansion ----------------
esp = {str(p): "NC" for p in ESP_PINS}
# pin 14 (GND, top row) is left unconnected: the DevKit joins its GND pins on its own board, and pin 29 is grounded here
esp.update({"29": "GND", "15": "+5V"})
for k, (p, _) in SW_GPIO.items():
    esp[str(p)] = "SW%d_GPIO" % k
for k, (p, _) in BTN_GPIO.items():
    esp[str(p)] = "BTN%d_GPIO" % k
for j, net in enumerate(HDR_NETS):
    esp[str(16 + j)] = net
add("U1", "DeskController:ESP32_DevKit_30pin", "ESP32 DevKit V1 (30 pin)",
    "DeskController:ESP32_DevKit_V1_30pin_Socket", (264.16, 76.2, 0), (ESP_X, ESP_Y, 270), esp)
add("J17", "Connector:Conn_01x15_Pin", "Expansion / display header",
    "Connector_PinHeader_2.54mm:PinHeader_1x15_P2.54mm_Vertical", (322.58, 78.74, 0), (ESP_X, ESP_Y + 30.5, 270),
    {str(i + 1): n for i, n in enumerate(HDR_NETS)})

# ---------------- switch toggle channels (SMD opto on bottom, 2-way 5mm terminal above it at the top edge) ----------------
SW_CX = {1: 6.0, 2: 17.0, 3: 28.0}              # opto + terminal centre (E pad = cx-1.27, C pad = cx+1.27; pins cx -/+ 2.5)
TERM_Y = 3.9                                    # 5mm terminal pin row: wire face 3.4mm above it, 0.5mm from the edge
OPTO_Y = 14.5
SW_LEVEL = {1: 26.5, 2: 24.5, 3: 22.5}          # horizontal GPIO line level under the optos
SW_RX = {1: 13, 2: 23, 3: 33}                   # series resistor centre on that line
SW_RISER = {1: 49.5, 2: 50.6, 3: 51.7}          # vertical run up the right of the button area
SW_JOG = {1: 45.0, 2: 46.1, 3: 47.2}            # short run right, just above the ESP header row
for k in (1, 2, 3):
    y = 172.72 + 22.86 * (k - 1)
    add("R%d" % (k + 2), "Device:R", "220", FP_R, (58.42, y, 90), (SW_RX[k], SW_LEVEL[k], 0, "B"),
        {"1": "OPTO%d_A" % k, "2": "SW%d_GPIO" % k})
    add("U%d" % (k + 2), "Isolator:PC817", "PC817 (SMD)", FP_OPTO, (83.82, y, 0), (SW_CX[k], OPTO_Y, 90, "B"),
        {"1": "OPTO%d_A" % k, "2": "GND", "3": "SW%d_E" % k, "4": "SW%d_C" % k})
    add("J%d" % (k + 8), "Connector:Screw_Terminal_01x02", "SW%d %s (E, C)" % (k, SW_GPIO[k][1]), FP_TERM2,
        (114.3, y, 0), (SW_CX[k] - 2.5, TERM_Y, 0), {"1": "SW%d_E" % k, "2": "SW%d_C" % k})

# ---------------- 4 button GPIO blocks ----------------
# per block: 2-way 5mm terminal (IO over the 330R, C 5mm right of it), solder jumper 7.5mm right of the 330R
BTN_X = {1: 5.5, 2: 16.5, 3: 27.5, 4: 38.5}     # 330R position = terminal pin 1 (IO)
BTN_TERM_Y = 30.5
RAIL_Y = 39.5                                    # 3V3 rail runs under every 330R, between its pads
JP_DX = 8.0
BTN_LEVEL = {1: 46.8, 2: 45.7, 3: 42.6, 4: 43.7}  # BTN1/2 run left from the ESP, BTN3/4 run right
for k in (1, 2, 3, 4):
    y = 170.18 + 22.86 * (k - 1)
    x = BTN_X[k]
    add("R%d" % (k + 5), "Device:R", "330", FP_R, (165.1, y, 90), (x, RAIL_Y, 90, "B"),
        {"1": "BTN%d_GPIO" % k, "2": "BTN%d_IO" % k})
    add("J%d" % (k + 11), "Connector:Screw_Terminal_01x02", "BTN%d %s (IO, C)" % (k, BTN_GPIO[k][1]), FP_TERM2,
        (213.36, y, 0), (x, BTN_TERM_Y, 0), {"1": "BTN%d_IO" % k, "2": "BTN%d_COM" % k})
    add("JP%d" % k, "Jumper:SolderJumper_3_Open", "BTN%d select (3V3 / COM / GND)" % k, FP_SJ3,
        (254, y, 0), (x + JP_DX, RAIL_Y - 4, 90, "B"), {"1": "+3V3", "2": "BTN%d_COM" % k, "3": "GND"})

POWER_NETS = {"GND", "+12V", "+5V", "+3V3"}

MECH = [
    ("H1", "MountingHole:MountingHole_3.2mm_M3", "M3", (4, 79.5, 0)),
    ("H2", "MountingHole:MountingHole_3.2mm_M3", "M3", (88, 5, 0)),
    ("H3", "MountingHole:MountingHole_3.2mm_M3", "M3", (56, 32, 0)),
]

# ---------------- routing (all bottom copper) ----------------
B = "B"
IN_Y = BUCK_Y - 39.5
TRACKS = [
    # 12V: J1 -> trunk along the top past J2/J3 and the buck input -> C1, LED -> down the right to the jacks
    ("+12V", 2.5, B, ["J1.2", ("J1.2", 0, TRUNK_Y - TERM12_Y), (RX, TRUNK_Y), (RX, 9.5), "J4.1"]),
    ("+12V", 2.5, B, [(RX, TRUNK_Y), (RX, 24), "J5.1"]),
    ("+12V", 2.5, B, [(BUCK_X, TRUNK_Y), "U2.1"]),
    ("+12V", 2.5, B, [("J2.2", 0, TRUNK_Y - TERM12_Y), "J2.2"]),
    ("+12V", 2.5, B, [("J3.2", 0, TRUNK_Y - TERM12_Y), "J3.2"]),
    ("+12V", 1.5, B, ["C1.1", (72, TRUNK_Y)]),
    ("+12V", 0.8, B, ["R1.1", (87.5, TRUNK_Y)]),
    ("LED12_A", 0.6, B, ["R1.2", "D1.2"]),
    # 5V: OUT+ -> left between the ESP header rows (under the module) -> up to VIN
    ("+5V", 2.0, B, ["U2.3", (esp_x(15), BUCK_Y), "U1.15"]),
    # 5V: OUT+ -> straight down -> bottom rail -> USB bus, J16
    ("+5V", 2.0, B, ["U2.3", (BUCK_X, 77), (BUS_X, 77), (BUS_X, USB_Y[0])]),
    ("+5V", 1.0, B, [(BUCK_X, 77), (55.62, 77), "J16.1"]),
    ("+5V", 1.5, B, ["C2.1", (85, 77)]),
    ("+5V", 0.8, B, ["R2.1", (75, 77)]),
    ("LED5_A", 0.6, B, ["R2.2", "D2.2"]),
]
for i, ref in enumerate(("J6", "J7", "J8")):
    TRACKS += [("+5V", 2.0, B, [(BUS_X, USB_Y[i]), ref + ".1"]),
               ("USB%d_D" % (i + 1), 0.6, B, [ref + ".2", ref + ".3"])]
# switch channels: ESP pin -> jog right -> riser -> left under the optos -> 220R -> opto -> terminal
for k in (1, 2, 3):
    p = SW_GPIO[k][0]
    cx, r, u, j = SW_CX[k], "R%d" % (k + 2), "U%d" % (k + 2), "J%d" % (k + 8)
    TRACKS += [
        ("SW%d_GPIO" % k, 0.6, B, ["U1.%d" % p, (esp_x(p), SW_JOG[k]), (SW_RISER[k], SW_JOG[k]),
                                   (SW_RISER[k], SW_LEVEL[k]), r + ".2"]),
        ("OPTO%d_A" % k, 0.6, B, [r + ".1", ("%s.1" % u, 0, SW_LEVEL[k] - OPTO_Y - 4.76), u + ".1"]),
        # opto output pad -> up -> 45 degree jog out to the 5mm terminal pins
        ("SW%d_E" % k, 0.8, B, [u + ".3", (cx - 1.27, 8.43), (cx - 2.5, 7.2), j + ".1"]),
        ("SW%d_C" % k, 0.8, B, [u + ".4", (cx + 1.27, 8.43), (cx + 2.5, 7.2), j + ".2"]),
    ]
# buttons: ESP pin -> level -> up to 330R (bridges the 3V3 rail) -> terminal IO; C -> solder jumper middle pad
for k in (1, 2, 3, 4):
    x = BTN_X[k]
    p = BTN_GPIO[k][0]
    j = "J%d" % (k + 11)
    TRACKS += [
        ("BTN%d_GPIO" % k, 0.6, B, ["U1.%d" % p, (esp_x(p), BTN_LEVEL[k]), (x, BTN_LEVEL[k]), "R%d.1" % (k + 5)]),
        ("BTN%d_IO" % k, 0.6, B, [j + ".1", "R%d.2" % (k + 5)]),
        ("BTN%d_COM" % k, 0.6, B, [j + ".2", (x + 5, RAIL_Y - 4), "JP%d.2" % k]),
        ("+3V3", 0.8, B, ["JP%d.1" % k, ("JP%d.1" % k, 0, 2)]),
    ]
# 3V3 rail: from the last jumper, left under all four 330Rs, down past the ESP's USB end to its 3V3 pin
TRACKS.append(("+3V3", 0.8, B, [("JP4.1", 0, 2), (3.5, RAIL_Y), (3.5, ESP_Y + 25.4), "U1.30"]))
# ESP right row -> expansion header (straight down)
for j, net in enumerate(HDR_NETS):
    TRACKS.append((net, 0.6, B, ["U1.%d" % (16 + j), "J17.%d" % (j + 1)]))
VIAS = []

POUR_LAYERS = ["B"]
# (name, layers, rect, pour_only): pour_only keepouts still allow tracks (the 5V line passes under the antenna)
KEEPOUTS = [
    ("ESP32 antenna (no copper pour)", ["B"], (49, 48, 58.5, 76.4), True),
]

SILK = [  # (text, x, y, size, angle)
    ("HUB 12V", 88, 9.5, 1.0, 0), ("CHARGER 12V", 88.5, 24, 1.0, 0),
    ("HDMI SW1 5V", 95, 36, 0.9, 90), ("HDMI SW2 5V", 95, 53.5, 0.9, 90), ("USB SW 5V", 95, 71, 0.9, 90),
    ("DeskController v3", 89, 48, 1.3, 90),
    ("DISPLAY / EXPANSION", 30, 77.4, 0.8, 0),
    ("5V", 55.62, 82.3, 0.7, 0), ("G", 53.08, 82.3, 0.7, 0),
]
for ref, lab in (("J1", "12V IN"), ("J2", "12V OUT"), ("J3", "12V OUT")):
    x = TERM12_X[ref]
    SILK += [(lab, x + 3.81, TERM12_Y - 6, 0.9, 0), ("-", x, 13.7, 1.2, 0), ("+", x + 7.62, 13.7, 1.2, 0)]
for k in (1, 2, 3):
    cx = SW_CX[k]
    SILK += [("E", cx - 2.5, TERM_Y + 4.9, 0.7, 0), ("C", cx + 2.5, TERM_Y + 4.9, 0.7, 0),
             ("SW%d" % k, cx, TERM_Y + 4.9, 0.8, 0)]
for j, lab in enumerate(["23", "22", "TX", "RX", "21", "19", "18", "5", "17", "16", "4", "2", "15", "G", "3V3"]):
    SILK.append((lab, ESP_X - 2.54 * j, ESP_Y + 32.4, 0.6, 0))
for k in (1, 2, 3, 4):
    x = BTN_X[k]
    SILK += [(BTN_GPIO[k][1], x + 2.5, BTN_TERM_Y - 4.2, 0.7, 0),
             ("IO", x, BTN_TERM_Y + 5.0, 0.6, 0), ("C", x + 5, BTN_TERM_Y + 5.0, 0.6, 0)]

REV, DATE = "3", "2026-12-09"
NOTES = [
    ("title", "12V DISTRIBUTION", 25.4, 38.1),
    ("note", "External 12V PSU -> J1. J2/J3 = direct 12V outputs (same 7.62mm barrier terminal). J4/J5 = barrel jacks.",
     25.4, 40.64),
    ("title", "5V (LM2596S ZX-001) + USB-A FOR HDMI/USB SWITCHES", 129.54, 38.1),
    ("note", "Set the ZX-001 to 5.0V before fitting. USB D+/D- shorted = dedicated-charger signature.", 129.54, 40.64),
    ("title", "ESP32 + EXPANSION HEADER (future touchscreen)", 238.76, 38.1),
    ("title", "SWITCH TOGGLE OUTPUTS (opto-isolated)", 25.4, 157.48),
    ("note", "SW1 = IO25, SW2 = IO33, SW3 = IO32 (boot-quiet). J9/J10/J11 = SW1/SW2/SW3 (E, C).\\n"
             "C = button leg that sits high, E = button leg on the switch GND.",
     25.4, 160.02),
    ("title", "4 BUTTON GPIOs (IO13, IO14, IO27, IO26)", 154.94, 157.48),
    ("note", "Button between IO and COM. Solder-bridge COM->GND (use internal pull-up) or COM->3V3 (internal pull-down).\\n"
             "330R protects the pin if it is configured as an output.", 154.94, 160.02),
]
BOTTOM_TEXT = ("DeskController v3", 72, 40)

# bottom silkscreen (mirrored, readable from the solder side): label each solder-jumper pad
BOTTOM_SILK = []
for k in (1, 2, 3, 4):
    for lab, ref in (("G", "JP%d.3"), ("C", "JP%d.2"), ("3V3", "JP%d.1")):
        BOTTOM_SILK.append((lab, (ref % k, 2.4, 0), 0.6))
