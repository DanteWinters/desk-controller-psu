"""Project symbol + footprint libraries and lib tables."""
import os
import uuid
from design import PROJECT, NAME, ESP_PINS

U = lambda: str(uuid.uuid4())
FONT = '(effects (font (size 1.27 1.27)))'
HFONT = '(effects (font (size 1.27 1.27)) (hide yes))'


def pin(num, name, x, y, ang, ptype="passive"):
    return ('(pin %s line (at %g %g %d) (length 5.08) (name "%s" %s) (number "%s" %s))'
            % (ptype, x, y, ang, name, FONT, num, FONT))


def symbol(name, ref, fp, desc, rect, pins, ref_y, val_y):
    return "\n".join([
        '(symbol "%s" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)' % name,
        '(property "Reference" "%s" (at 0 %g 0) %s)' % (ref, ref_y, FONT),
        '(property "Value" "%s" (at 0 %g 0) %s)' % (name, val_y, FONT),
        '(property "Footprint" "%s" (at 0 0 0) %s)' % (fp, HFONT),
        '(property "Datasheet" "" (at 0 0 0) %s)' % HFONT,
        '(property "Description" "%s" (at 0 0 0) %s)' % (desc, HFONT),
        '(symbol "%s_0_1" (rectangle (start %g %g) (end %g %g) (stroke (width 0.254) (type default)) (fill (type background))))'
        % ((name,) + rect),
        '(symbol "%s_1_1"' % name, "\n".join(pins), '))'])


def esp_symbol():
    pins = [pin(k, ESP_PINS[k], -15.24, 17.78 - 2.54 * (k - 1), 0) for k in range(1, 16)]
    pins += [pin(k, ESP_PINS[k], 15.24, 17.78 - 2.54 * (k - 16), 180) for k in range(16, 31)]
    return symbol("ESP32_DevKit_30pin", "U", NAME + ":ESP32_DevKit_V1_30pin_Socket",
                  "ESP32-WROOM-32 DevKit V1, 30 pins (2x15, rows 25.4mm apart)",
                  (-10.16, 20.32, 10.16, -20.32), pins, 22.86, -22.86)


def buck_symbol():
    pins = [pin(1, "IN+", -12.7, 2.54, 0), pin(2, "IN-", -12.7, -2.54, 0),
            pin(3, "OUT+", 12.7, 2.54, 180), pin(4, "OUT-", 12.7, -2.54, 180)]
    return symbol("Buck_Module", "U", NAME + ":Buck_LM2596S_ZX-001",
                  "LM2596S DC-DC module ZX-001 (43x21mm), output pre-set to 5.0V",
                  (-7.62, 5.08, 7.62, -5.08), pins, 7.62, -7.62)


SYMBOLS = {"ESP32_DevKit_30pin": esp_symbol, "Buck_Module": buck_symbol}


# ---------------- footprints ----------------
def fp_text(kind, text, x, y, layer, size=1.0):
    return ('(property "%s" "%s" (at %g %g 0) (layer "%s") (uuid "%s") (effects (font (size %g %g) (thickness 0.15))))'
            % (kind, text, x, y, layer, U(), size, size))


def user_text(text, x, y, layer="F.SilkS", size=1.0):
    return ('(fp_text user "%s" (at %g %g 0) (layer "%s") (uuid "%s") (effects (font (size %g %g) (thickness 0.15))))'
            % (text, x, y, layer, U(), size, size))


def rect(x1, y1, x2, y2, layer, w):
    return ('(fp_rect (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (fill no) (layer "%s") (uuid "%s"))'
            % (x1, y1, x2, y2, w, layer, U()))


def line(x1, y1, x2, y2, layer, w=0.12):
    return ('(fp_line (start %g %g) (end %g %g) (stroke (width %g) (type solid)) (layer "%s") (uuid "%s"))'
            % (x1, y1, x2, y2, w, layer, U()))


def tht(num, x, y, size, drill, shape="circle"):
    return ('(pad "%s" thru_hole %s (at %g %g) (size %g %g) (drill %g) (layers "*.Cu" "*.Mask") (uuid "%s"))'
            % (num, shape, x, y, size, size, drill, U()))


def npth(x, y, sx, sy, oval=False):
    if oval:
        return ('(pad "" np_thru_hole oval (at %g %g) (size %g %g) (drill oval %g %g) (layers "*.Cu" "*.Mask") (uuid "%s"))'
                % (x, y, sx, sy, sx, sy, U()))
    return ('(pad "" np_thru_hole circle (at %g %g) (size %g %g) (drill %g) (layers "*.Cu" "*.Mask") (uuid "%s"))'
            % (x, y, sx, sx, sx, U()))


def footprint(name, descr, body, attr="through_hole", ref_xy=(0, -3), val_xy=(0, 3)):
    return "\n".join([
        '(footprint "%s" (version 20241229) (generator "deskcontroller_gen") (layer "F.Cu")' % name,
        '(descr "%s")' % descr,
        fp_text("Reference", "REF**", ref_xy[0], ref_xy[1], "F.SilkS"),
        fp_text("Value", name, val_xy[0], val_xy[1], "F.Fab"),
        '(attr %s)' % attr, "\n".join(body), ')'])


def fp_esp():
    b = []
    for k in range(15):
        b.append(tht(k + 1, 0, 2.54 * k, 1.8, 1.0, "rect" if k == 0 else "circle"))
        b.append(tht(k + 16, 25.4, 2.54 * k, 1.8, 1.0))
    b += [rect(-1.5, -10.5, 26.9, 41.0, "F.SilkS", 0.12), rect(-1.75, -10.75, 27.15, 41.25, "F.CrtYd", 0.05),
          rect(1.5, -10.0, 23.9, -1.5, "F.Fab", 0.1),
          user_text("ANTENNA", 12.7, -6, "F.SilkS", 1.2), user_text("USB", 12.7, 39, "F.SilkS", 1.2),
          user_text("EN", 2.2, 0, "F.SilkS", 0.8), user_text("VIN", 4, 35.56, "F.SilkS", 0.8),
          user_text("3V3", 22.9, 35.56, "F.SilkS", 0.8), user_text("D23", 22.9, 0, "F.SilkS", 0.8)]
    return footprint("ESP32_DevKit_V1_30pin_Socket",
                     "ESP32 DevKit V1 30-pin on two 1x15 female headers, rows 25.4mm apart. Pin 1 = EN, 15 = VIN, 16 = IO23, 30 = 3V3",
                     b, ref_xy=(12.7, 17), val_xy=(12.7, 20))


def fp_buck():
    # ZX-001: 43 x 21 board, pads 39.5 (A) x 17.78 (B) apart. OUT on the left end, IN on the right end.
    ax, by = 39.5, 17.78
    ox, oy = (43 - ax) / 2, (21 - by) / 2
    b = [tht(3, 0, 0, 2.2, 1.1, "rect"), tht(4, 0, by, 2.2, 1.1), tht(1, ax, 0, 2.2, 1.1, "rect"), tht(2, ax, by, 2.2, 1.1),
         rect(-ox, -oy, ax + ox, by + oy, "F.SilkS", 0.12),
         rect(-ox - 0.5, -oy - 0.5, ax + ox + 0.5, by + oy + 0.5, "F.CrtYd", 0.05),
         user_text("OUT+", 4, 0), user_text("OUT-", 4, by), user_text("IN+", ax - 3.5, 0), user_text("IN-", ax - 3.5, by),
         user_text("LM2596S ZX-001 (pre-set 5.0V)", ax / 2, by / 2, "F.SilkS", 1.2),
         user_text("check IN/OUT vs module silk", ax / 2, by / 2 + 2.5, "F.SilkS", 0.9)]
    return footprint("Buck_LM2596S_ZX-001",
                     "LM2596S ZX-001 module 43x21mm, pads 39.5 x 17.78mm (header pins or wire legs). OUT end left, IN end right.",
                     b, ref_xy=(ax / 2, 5), val_xy=(ax / 2, 12))


def fp_psu():
    w, h = 89.8, 48.8
    hx, hy = 82.7 / 2, 41.9 / 2
    b = [npth(sx * hx, sy * hy, 3.2, 3.2) for sx in (-1, 1) for sy in (-1, 1)]
    b += [rect(-w / 2, -h / 2, w / 2, h / 2, "F.SilkS", 0.15),
          rect(-w / 2 - 0.25, -h / 2 - 0.25, w / 2 + 0.25, h / 2 + 0.25, "F.CrtYd", 0.05),
          user_text("AC IN (wired direct)", -18.9, -21.5, "F.SilkS", 1.2),
          user_text("DC OUT", 37.5, -8.5, "F.SilkS", 1.2),
          user_text("WX-DC2405 on M3 standoffs - NO TOP COPPER", 0, 0, "F.SilkS", 1.5)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.append('(fp_circle (center %g %g) (end %g %g) (stroke (width 0.12) (type solid)) (fill no) (layer "F.SilkS") (uuid "%s"))'
                     % (sx * hx, sy * hy, sx * hx + 3, sy * hy, U()))
    return footprint("PSU_WX-DC2405_Standoffs",
                     "Mechanical outline + 4x M3 holes (82.7 x 41.9mm) for WX-DC2405 open-frame AC-DC module",
                     b, attr="through_hole board_only exclude_from_pos_files exclude_from_bom",
                     ref_xy=(0, 4), val_xy=(0, 7))


def fp_ziptie():
    b = [npth(0, 0, 5, 2, oval=True), npth(0, 9, 5, 2, oval=True),
         line(-2.5, 4.5, 2.5, 4.5, "F.SilkS"), rect(-3, -1.5, 3, 10.5, "F.CrtYd", 0.05)]
    return footprint("ZipTie_Slots", "Two 5x2mm slots 9mm apart for a cable tie",
                     b, attr="through_hole board_only exclude_from_pos_files exclude_from_bom",
                     ref_xy=(4.5, 4.5), val_xy=(0, 12))


def fp_solder_jumper3():
    # Same idea as KiCad's SolderJumper-3 footprints, but with 0.5mm gaps that a home laser can etch
    # and that still bridge easily with a solder blob. Pad 2 (C) is the middle pad.
    pads = ['(pad "%d" smd rect (at %g 0) (size 1.5 2.0) (layers "F.Cu" "F.Mask") (uuid "%s"))' % (n, x, U())
            for n, x in ((1, -2.0), (2, 0.0), (3, 2.0))]
    b = pads + [rect(-3.1, -1.35, 3.1, 1.35, "F.SilkS", 0.12), rect(-3.35, -1.6, 3.35, 1.6, "F.CrtYd", 0.05)]
    return footprint("SolderJumper-3_Open_Pad1.5x2.0mm_Gap0.5mm",
                     "3-pad solder jumper, open. Bridge pad 2 (middle) to pad 1 or pad 3 with solder. 0.5mm gaps for home etching.",
                     b, attr="smd", ref_xy=(-4.6, 0), val_xy=(0, 2.5))


def fp_barrier2():
    # 2-position barrier screw terminal, 7.62mm pitch, 12mm deep body, pins 2mm from the back edge,
    # 1.2 x 0.6mm blade pins -> 1.5mm holes. Wire/screw side is towards -y.
    b = [tht(1, 0, 0, 3.0, 1.5, "rect"), tht(2, 7.62, 0, 3.0, 1.5),
         rect(-3.81, -10, 11.43, 2, "F.SilkS", 0.12), rect(-4.06, -10.25, 11.68, 2.25, "F.CrtYd", 0.05),
         line(3.81, -10, 3.81, 2, "F.SilkS"), user_text("WIRES", 3.81, -8.5, "F.Fab", 0.8)]
    return footprint("TerminalBlock_Barrier_1x02_P7.62mm",
                     "Barrier screw terminal, 2 positions, 7.62mm pitch, 12mm body, pins 2mm from back edge, 1.5mm holes",
                     b, ref_xy=(3.81, 3.5), val_xy=(3.81, -5))


def fp_term500(n):
    # PCB screw terminal (KF301 style), 5.0mm pitch, body N*5+0.38 wide, 7.6mm deep: pin 3.4mm from the wire face,
    # 4.2mm from the back. 0.8mm pins -> 1.3mm holes. Wire side is towards -y.
    w = (n - 1) * 5.0
    b = [tht(i + 1, 5.0 * i, 0, 2.4, 1.3, "rect" if i == 0 else "circle") for i in range(n)]
    b += [rect(-2.69, -3.4, w + 2.69, 4.2, "F.SilkS", 0.12), rect(-2.94, -3.65, w + 2.94, 4.45, "F.CrtYd", 0.05),
          user_text("WIRES", w / 2, -2.6, "F.Fab", 0.6)]
    return footprint("TerminalBlock_1x%02d_P5.00mm" % n,
                     "Screw terminal, %d positions, 5.0mm pitch, 7.6mm deep body, pin 3.4mm from wire face, 1.3mm holes" % n,
                     b, ref_xy=(w / 2, -2.3), val_xy=(w / 2, -4.6))


FOOTPRINTS = {"ESP32_DevKit_V1_30pin_Socket": fp_esp, "Buck_LM2596S_ZX-001": fp_buck,
              "SolderJumper-3_Open_Pad1.5x2.0mm_Gap0.5mm": fp_solder_jumper3,
              "TerminalBlock_Barrier_1x02_P7.62mm": fp_barrier2,
              "TerminalBlock_1x02_P5.00mm": lambda: fp_term500(2)}


def write_all():
    with open(os.path.join(PROJECT, NAME + ".kicad_sym"), "w") as f:
        f.write('(kicad_symbol_lib (version 20241209) (generator "deskcontroller_gen") (generator_version "10.0")\n')
        for fn in SYMBOLS.values():
            f.write(fn() + "\n")
        f.write(")\n")
    pdir = os.path.join(PROJECT, NAME + ".pretty")
    os.makedirs(pdir, exist_ok=True)
    for old in os.listdir(pdir):
        if old.endswith(".kicad_mod") and old[:-10] not in FOOTPRINTS:
            os.remove(os.path.join(pdir, old))
    for name, fn in FOOTPRINTS.items():
        with open(os.path.join(pdir, name + ".kicad_mod"), "w") as f:
            f.write(fn() + "\n")
    with open(os.path.join(PROJECT, "sym-lib-table"), "w") as f:
        f.write('(sym_lib_table\n  (version 7)\n  (lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.kicad_sym")(options "")(descr "Project symbols"))\n)\n' % (NAME, NAME))
    with open(os.path.join(PROJECT, "fp-lib-table"), "w") as f:
        f.write('(fp_lib_table\n  (version 7)\n  (lib (name "%s")(type "KiCad")(uri "${KIPRJMOD}/%s.pretty")(options "")(descr "Project footprints"))\n)\n' % (NAME, NAME))
