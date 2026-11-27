"""DeskController v2 design: parts, nets, schematic + board placement, routing.

Board coordinates in mm, origin = board top-left (pcb.py adds the page offset).
pcb tuple = (x, y, rot[, "B"])  -> "B" = SMD part on the bottom (solder) side.
Track points are (x, y) or "REF.PAD" (resolved to that pad's centre).
"""
PROJECT = "/Users/heinrichkahler/Documents/KiCad/10.0/projects/DeskController"
NAME = "DeskController"
BOARD_W, BOARD_H = 160.0, 110.0

FP_TERM2 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"
FP_TERM6 = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-6-5.08_1x06_P5.08mm_Horizontal"
FP_JACK = "Connector_BarrelJack:BarrelJack_Horizontal"
FP_USB = "Connector_USB:USB_A_Molex_67643_Horizontal"
FP_R = "Resistor_SMD:R_1206_3216Metric"
FP_LED = "LED_SMD:LED_1206_3216Metric"
FP_OPTO = "Package_DIP:SMDIP-4_W9.53mm"
FP_H2 = "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical"
FP_H3 = "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical"

ESP_PINS = {
    1: "EN", 2: "VP_IO36", 3: "VN_IO39", 4: "IO34", 5: "IO35", 6: "IO32", 7: "IO33",
    8: "IO25", 9: "IO26", 10: "IO27", 11: "IO14", 12: "IO12", 13: "IO13", 14: "GND", 15: "VIN",
    16: "IO23", 17: "IO22", 18: "TXD0", 19: "RXD0", 20: "IO21", 21: "IO19", 22: "IO18",
    23: "IO5", 24: "IO17", 25: "IO16", 26: "IO4", 27: "IO2", 28: "IO15", 29: "GND", 30: "3V3",
}
HDR_NETS = ["IO23", "IO22", "TXD0", "RXD0", "IO21", "IO19", "IO18", "IO5", "IO17", "IO16",
            "IO4", "IO2", "IO15", "GND", "+3V3"]
SW_GPIO = {1: (6, "IO32"), 2: (7, "IO33"), 3: (8, "IO25")}          # channel: (ESP pin, name)
BTN_GPIO = {1: (9, "IO26"), 2: (10, "IO27"), 3: (11, "IO14"), 4: (13, "IO13")}

C = {}


def add(ref, lib, value, fp, sch, pcb, nets):
    C[ref] = dict(lib=lib, value=value, fp=fp, sch=sch, pcb=pcb, nets=nets, units=None)


# ---------------- 12 V ----------------
add("J1", "Connector:Screw_Terminal_01x02", "12V IN (from PSU)", FP_TERM2,
    (45.72, 50.8, 0), (100, 32, 270), {"1": "+12V", "2": "GND"})
add("C1", "Device:C_Polarized", "470uF 25V", "Capacitor_SMD:CP_Elec_10x10",
    (66.04, 50.8, 0), (115, 24, 90, "B"), {"1": "+12V", "2": "GND"})
add("R1", "Device:R", "2k2", FP_R, (83.82, 50.8, 0), (126, 27, 90, "B"), {"1": "+12V", "2": "LED12_A"})
add("D1", "Device:LED", "12V (green)", FP_LED, (101.6, 50.8, 0), (126, 21, 270, "B"),
    {"1": "GND", "2": "LED12_A"})
add("J2", "Connector:Barrel_Jack_Switch", "12V OUT USB hub", FP_JACK, (40.64, 78.74, 0), (146, 10, 180),
    {"1": "+12V", "2": "GND", "3": "NC"})
add("J3", "Connector:Barrel_Jack_Switch", "12V OUT USB charger", FP_JACK, (40.64, 101.6, 0), (146, 25, 180),
    {"1": "+12V", "2": "GND", "3": "NC"})
add("J4", "Connector:Screw_Terminal_01x02", "12V OUT direct A", FP_TERM2, (78.74, 81.28, 0), (154.5, 40, 90),
    {"1": "+12V", "2": "GND"})
add("J5", "Connector:Screw_Terminal_01x02", "12V OUT direct B", FP_TERM2, (78.74, 101.6, 0), (154.5, 51.3, 90),
    {"1": "+12V", "2": "GND"})

# ---------------- 5 V ----------------
add("U2", "DeskController:Buck_Module", "LM2596S ZX-001 (5.0V)", "DeskController:Buck_LM2596S_ZX-001",
    (144.78, 50.8, 0), (100, 70, 0), {"1": "+12V", "2": "GND", "3": "+5V", "4": "GND"})
add("C2", "Device:C_Polarized", "470uF 10V", "Capacitor_SMD:CP_Elec_8x10",
    (170.18, 50.8, 0), (120, 101.5, 90, "B"), {"1": "+5V", "2": "GND"})
add("R2", "Device:R", "1k", FP_R, (187.96, 50.8, 0), (110, 103, 90, "B"), {"1": "+5V", "2": "LED5_A"})
add("D2", "Device:LED", "5V (green)", FP_LED, (205.74, 50.8, 0), (110, 97.5, 270, "B"),
    {"1": "GND", "2": "LED5_A"})
for i, (ref, val, y) in enumerate([("J6", "5V USB HDMI switch 1", 67), ("J7", "5V USB HDMI switch 2", 85),
                                   ("J8", "5V USB USB switch", 103)]):
    d = "USB%d_D" % (i + 1)
    add(ref, "Connector:USB_A", val, FP_USB, (144.78, 81.28 + 30.48 * i, 0), (147, y, 90),
        {"1": "+5V", "2": d, "3": d, "4": "GND", "SH": "GND"})
add("J11", "Connector:Conn_01x02_Pin", "5V aux (display power)", FP_H2,
    (190.5, 83.82, 0), (90.62, 102.5, 270), {"1": "+5V", "2": "GND"})

# ---------------- ESP32 + expansion ----------------
esp = {str(p): "NC" for p in ESP_PINS}
esp.update({"14": "GND", "29": "GND", "15": "+5V"})
for k, (p, _) in SW_GPIO.items():
    esp[str(p)] = "SW%d_GPIO" % k
for k, (p, _) in BTN_GPIO.items():
    esp[str(p)] = "BTN%d_GPIO" % k
for j, net in enumerate(HDR_NETS):
    esp[str(16 + j)] = net
add("U1", "DeskController:ESP32_DevKit_30pin", "ESP32 DevKit V1 (30 pin)",
    "DeskController:ESP32_DevKit_V1_30pin_Socket", (264.16, 76.2, 0), (83, 72, 270), esp)
add("J10", "Connector:Conn_01x15_Pin", "Expansion / display header",
    "Connector_PinHeader_2.54mm:PinHeader_1x15_P2.54mm_Vertical", (322.58, 78.74, 0), (83, 102.5, 270),
    {str(i + 1): n for i, n in enumerate(HDR_NETS)})

# ---------------- switch toggle channels (SMD opto on bottom) ----------------
SW_CX = {1: 113.64, 2: 123.8, 3: 133.96}       # channel centres (between its C and E terminal pins)
SW_Y = {1: 40.5, 2: 38.5, 3: 36.5}             # horizontal level of each channel's GPIO line
SW_RX = {1: 108, 2: 116, 3: 126}               # series resistor position on that line
for k in (1, 2, 3):
    y = 172.72 + 22.86 * (k - 1)
    add("R%d" % (k + 2), "Device:R", "220", FP_R, (58.42, y, 90), (SW_RX[k], SW_Y[k], 0, "B"),
        {"1": "SW%d_GPIO" % k, "2": "OPTO%d_A" % k})
    add("U%d" % (k + 2), "Isolator:PC817", "PC817 (SMD)", FP_OPTO, (83.82, y, 0), (SW_CX[k], 48.26, 270, "B"),
        {"1": "OPTO%d_A" % k, "2": "GND", "3": "SW%d_E" % k, "4": "SW%d_C" % k})
add("J9", "Connector:Screw_Terminal_01x06", "Switch buttons SW3 E,C / SW2 E,C / SW1 E,C", FP_TERM6,
    (114.3, 195.58, 0), (136.5, 57.5, 180),
    {"1": "SW3_E", "2": "SW3_C", "3": "SW2_E", "4": "SW2_C", "5": "SW1_E", "6": "SW1_C"})

# ---------------- 4 button GPIO blocks ----------------
BTN_X = {1: 4, 2: 13, 3: 22, 4: 31}
BTN_Y = {1: 64.0, 2: 65.2, 3: 66.4, 4: 67.6}
for k in (1, 2, 3, 4):
    y = 170.18 + 22.86 * (k - 1)
    x = BTN_X[k]
    add("R%d" % (k + 5), "Device:R", "330", FP_R, (165.1, y, 90), (x, 72, 90, "B"),
        {"1": "BTN%d_IO" % k, "2": "BTN%d_GPIO" % k})
    add("J%d" % (k + 11), "Connector_Generic:Conn_01x02", "BTN%d %s (IO, COM)" % (k, BTN_GPIO[k][1]), FP_H2,
        (213.36, y, 0), (x, 78, 90), {"1": "BTN%d_IO" % k, "2": "BTN%d_COM" % k})
    add("JP%d" % k, "Jumper:SolderJumper_3_Open", "BTN%d select (3V3 / COM / GND)" % k,
        "DeskController:SolderJumper-3_Open_Pad1.5x2.0mm_Gap0.5mm",
        (254, y, 0), (x + 2.54, 84, 180, "B"), {"1": "+3V3", "2": "BTN%d_COM" % k, "3": "GND"})

POWER_NETS = {"GND", "+12V", "+5V", "+3V3"}

MECH = [
    ("PS1", "DeskController:PSU_WX-DC2405_Standoffs", "AC-DC 12V module", (48.9, 39.4, 0)),
    ("ZT1", "DeskController:ZipTie_Slots", "AC cord tie", (15, 3.5, 0)),
    ("ZT2", "DeskController:ZipTie_Slots", "AC cord tie", (28, 3.5, 0)),
    ("H1", "MountingHole:MountingHole_3.2mm_M3", "M3", (112, 7, 0)),
    ("H2", "MountingHole:MountingHole_3.2mm_M3", "M3", (136, 100, 0)),
]

# ---------------- routing ----------------
B, F = "B", "F"
TRACKS = [
    # 12V: input -> C1 / LED -> bus -> jacks, direct terminals, buck IN+
    ("+12V", 2.5, B, ["J1.1", (140, 32)]),
    ("+12V", 2.5, B, [(140, 10), (140, 67), "U2.1"]),
    ("+12V", 2.5, B, [(140, 10), "J2.1"]),
    ("+12V", 2.5, B, [(140, 25), "J3.1"]),
    ("+12V", 2.5, B, [(140, 40), "J4.1"]),
    ("+12V", 2.5, B, [(140, 51.3), "J5.1"]),
    ("+12V", 1.5, B, ["C1.1", (115, 32)]),
    ("+12V", 0.8, B, ["R1.1", (126, 32)]),
    ("LED12_A", 0.6, B, ["R1.2", "D1.2"]),
    # 5V: buck OUT+ -> down the left of the module -> bottom rail -> USB bus + ESP VIN
    ("+5V", 2.0, B, ["U2.3", (97, 70), (97, 106)]),
    ("+5V", 2.0, B, [(143, 67), (143, 106), (44.9, 106), (44.9, 72), "U1.15"]),
    ("+5V", 2.0, B, [(143, 67), "J6.1"]),
    ("+5V", 2.0, B, [(143, 85), "J7.1"]),
    ("+5V", 2.0, B, [(143, 103), "J8.1"]),
    ("+5V", 1.5, B, ["C2.1", (120, 106)]),
    ("+5V", 0.8, B, ["R2.1", (110, 106)]),
    ("+5V", 1.0, B, [(90.62, 106), "J11.1"]),
    ("LED5_A", 0.6, B, ["R2.2", "D2.2"]),
    ("USB1_D", 0.6, B, ["J6.2", "J6.3"]),
    ("USB2_D", 0.6, B, ["J7.2", "J7.3"]),
    ("USB3_D", 0.6, B, ["J8.2", "J8.3"]),
    # switch channels: ESP pin -> band -> up -> R -> opto -> terminal
    ("SW3_GPIO", 0.6, B, ["U1.8", (65.22, 64.0), (102.6, 64.0), (102.6, 36.5), "R5.1"]),
    ("SW2_GPIO", 0.6, B, ["U1.7", (67.76, 65.2), (103.7, 65.2), (103.7, 38.5), "R4.1"]),
    ("SW1_GPIO", 0.6, B, ["U1.6", (70.3, 66.4), (104.8, 66.4), (104.8, 40.5), "R3.1"]),
]
for k in (1, 2, 3):
    cx, r, u = SW_CX[k], "R%d" % (k + 2), "U%d" % (k + 2)
    TRACKS += [
        ("OPTO%d_A" % k, 0.6, B, [r + ".2", (cx - 1.27, SW_Y[k]), u + ".1"]),
        ("SW%d_C" % k, 0.8, B, [u + ".4", (cx - 2.54, 55.5), "J9.%d" % (8 - 2 * k)]),
        ("SW%d_E" % k, 0.8, B, [u + ".3", (cx + 2.54, 55.5), "J9.%d" % (7 - 2 * k)]),
    ]
# buttons: ESP pin -> band (left) -> drop -> 330R -> header IO ; COM down to jumper
for k in (1, 2, 3, 4):
    x, y = BTN_X[k], BTN_Y[k]
    p = BTN_GPIO[k][0]
    TRACKS += [
        ("BTN%d_GPIO" % k, 0.6, B, ["U1.%d" % p, (83 - 2.54 * (p - 1), y), (x, y), "R%d.2" % (k + 5)]),
        ("BTN%d_IO" % k, 0.6, B, ["R%d.1" % (k + 5), "J%d.1" % (k + 11)]),
        ("BTN%d_COM" % k, 0.6, B, ["J%d.2" % (k + 11), "JP%d.2" % k]),
        ("+3V3", 0.8, B, ["JP%d.1" % k, ("JP%d.1" % k, 0, 3.5)]),
    ]
# ESP right row -> expansion header (straight down)
for j, net in enumerate(HDR_NETS):
    TRACKS.append((net, 0.6, B, ["U1.%d" % (16 + j), "J10.%d" % (j + 1)]))
# 3V3 to the jumper headers: bottom stub from ESP 3V3 to a via, then top-layer rail
TRACKS += [
    ("+3V3", 0.8, B, ["U1.30", (47.44, 95), (49.5, 93)]),
    ("+3V3", 0.8, F, [(49.5, 93), (43, 93), (43, 87.5), ("JP1.1", 0, 3.5)]),
]
# vias sit 3.5mm below each solder jumper's 3V3 pad (pad y = 84 -> rail at y = 87.5)
VIAS = [("+3V3", (49.5, 93))] + [("+3V3", ("JP%d.1" % k, 0, 3.5)) for k in (1, 2, 3, 4)]

KEEPOUTS = [
    ("PSU + AC cord: no top copper", [F], (0, 0, 95.5, 65.5)),
    ("ESP32 antenna", [F, B], (84, 70.5, 93.5, 98.9)),
]

SILK = [  # (text, x, y, size, angle)
    ("12V IN", 100, 25.5, 1.2, 0), ("+", 103.5, 32, 1.2, 0), ("-", 103.5, 37.1, 1.2, 0),
    ("HUB 12V", 133, 6.5, 1.2, 0), ("CHARGER 12V", 131, 21.5, 1.0, 0),
    ("12V OUT", 150, 31, 1.0, 0), ("+", 159, 40, 1.0, 0), ("-", 159, 34.9, 1.0, 0),
    ("+", 159, 51.3, 1.0, 0), ("-", 159, 46.2, 1.0, 0),
    ("HDMI SW1 5V", 142.85, 63.5, 1.0, 90), ("HDMI SW2 5V", 142.85, 81.5, 1.0, 90), ("USB SW 5V", 142.85, 99.5, 1.0, 90),
    ("SW1", 113.64, 51.0, 1.0, 0), ("SW2", 123.8, 51.0, 1.0, 0), ("SW3", 133.96, 51.0, 1.0, 0),
    ("C  E", 113.64, 64.0, 0.9, 0), ("C  E", 123.8, 64.0, 0.9, 0), ("C  E", 133.96, 64.0, 0.9, 0),
    ("DeskController v2.1", 120, 44, 1.5, 0),
    ("DISPLAY / EXPANSION", 65, 108.5, 1.0, 0),
    ("5V", 90.62, 105.2, 0.8, 0), ("G", 88.08, 105.2, 0.8, 0),
    ("BUTTONS: solder-bridge C to 3V3 or G (bottom)", 20, 91, 0.9, 0),
]
for j, lab in enumerate(["23", "22", "TX", "RX", "21", "19", "18", "5", "17", "16", "4", "2", "15", "G", "3V3"]):
    SILK.append((lab, 83 - 2.54 * j, 105.2, 0.8, 0))
for k in (1, 2, 3, 4):
    x = BTN_X[k]
    SILK += [(BTN_GPIO[k][1], x + 1.27, 75.8, 0.9, 0), ("BTN", x + 1.27, 80.2, 0.7, 0),
             ("G  C  3V3", x + 2.54, 86.6, 0.6, 0)]

REV, DATE = "2.1", "2026-11-26"
NOTES = [
    ("title", "12V DISTRIBUTION", 25.4, 38.1),
    ("note", "PSU (WX-DC2405) is off-schematic: kettle-cord inlet wired straight to its AC terminal; DC out -> J1.\\n"
             "J2/J3 barrel jacks, J4/J5 screw terminals for direct 12V wiring.", 25.4, 40.64),
    ("title", "5V (LM2596S ZX-001) + USB-A FOR HDMI/USB SWITCHES", 129.54, 38.1),
    ("note", "Set the ZX-001 to 5.0V before fitting. USB D+/D- shorted = dedicated-charger signature.", 129.54, 40.64),
    ("title", "ESP32 + EXPANSION HEADER (future touchscreen)", 238.76, 38.1),
    ("title", "SWITCH TOGGLE OUTPUTS (opto-isolated)", 25.4, 157.48),
    ("note", "IO32/IO33/IO25 are boot-quiet. C = button leg that sits high, E = button leg on the switch GND.", 25.4, 160.02),
    ("title", "4 BUTTON GPIOs (IO26, IO27, IO14, IO13)", 154.94, 157.48),
    ("note", "Button between IO and COM. Solder-bridge COM->GND (use internal pull-up) or COM->3V3 (internal pull-down).\\n"
             "330R protects the pin if it is configured as an output.", 154.94, 160.02),
]
BOTTOM_TEXT = ("DeskController v2.1", 120, 78)

# bottom silkscreen (mirrored, readable from the solder side): label each solder-jumper pad
BOTTOM_SILK = []
for k in (1, 2, 3, 4):
    for lab, ref in (("G", "JP%d.3"), ("C", "JP%d.2"), ("3V3", "JP%d.1")):
        BOTTOM_SILK.append((lab, (ref % k, 0, -2.1), 0.7))
