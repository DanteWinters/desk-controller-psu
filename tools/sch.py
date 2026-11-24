"""Generates the schematic (labels-on-stubs style), with multi-unit support."""
import math
import os
import re
import uuid
from sexp import parse, dump, Q
from pins import get_symbol, pins
from design import C, PROJECT, NAME, POWER_NETS
import lib

U = lambda: str(uuid.uuid4())
STUB = 2.54
SCH = os.path.join(PROJECT, NAME + ".kicad_sch")
ROOT = re.search(r'\(uuid "?([0-9a-f-]+)', open(SCH).read()).group(1)
out = []
pwr_n = [0]


def r(v):
    return round(v * 100) / 100.0


def lib_symbol(lib_id):
    libname, sym = lib_id.split(":")
    s = parse(lib.SYMBOLS[sym]()) if libname == NAME else list(get_symbol(libname, sym))
    s = list(s)
    s[1] = Q(lib_id)
    return s


def rot(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)


def xform(px, py, sx, sy, deg):
    rx, ry = rot(px, -py, deg)
    return r(sx + rx), r(sy + ry)


def outward(angle, deg):
    a = math.radians(angle + 180)
    rx, ry = rot(math.cos(a), -math.sin(a), deg)
    return round(rx), round(ry)


def wire(x1, y1, x2, y2):
    out.append('(wire (pts (xy %g %g) (xy %g %g)) (stroke (width 0) (type default)) (uuid "%s"))' % (x1, y1, x2, y2, U()))


def label(net, x, y, d):
    ang = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[d]
    just = "left" if ang in (0, 90) else "right"
    out.append('(label "%s" (at %g %g %d) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid "%s"))'
               % (net, x, y, ang, just, U()))


def place(lib_id, ref, value, fp, x, y, deg, pin_nums, unit=1, power=False, hide_val=False):
    pin_s = " ".join('(pin "%s" (uuid "%s"))' % (p, U()) for p in pin_nums)
    out.append(
        '(symbol (lib_id "%s") (at %g %g %d) (unit %d) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp no) (uuid "%s")\n'
        '(property "Reference" "%s" (at %g %g 0) (effects (font (size 1.27 1.27))%s))\n'
        '(property "Value" "%s" (at %g %g 0) (effects (font (size 1.27 1.27))%s))\n'
        '(property "Footprint" "%s" (at %g %g 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        '(property "Datasheet" "" (at %g %g 0) (effects (font (size 1.27 1.27)) (hide yes)))\n'
        '%s\n(instances (project "%s" (path "/%s" (reference "%s") (unit %d)))))'
        % (lib_id, x, y, deg, unit, "no" if power else "yes", "no" if power else "yes", U(),
           ref, x, y - 6.35, " (hide yes)" if power else "", value, x, y + 6.35, " (hide yes)" if hide_val else "",
           fp, x, y, x, y, pin_s, NAME, ROOT, ref, unit))


def power(net, x, y, d):
    pwr_n[0] += 1
    if net == "GND":
        deg = {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[d]
    else:
        deg = {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[d]
    place("power:" + net, "#PWR%02d" % pwr_n[0], net, "", x, y, deg, ["1"], power=True)


def text(s, x, y, size=1.8):
    out.append('(text "%s" (exclude_from_sim no) (at %g %g 0) (effects (font (size %g %g) (thickness 0.3) (bold yes)) (justify left bottom)) (uuid "%s"))'
               % (s, x, y, size, size, U()))


def note(s, x, y):
    out.append('(text "%s" (exclude_from_sim no) (at %g %g 0) (effects (font (size 1.27 1.27)) (justify left top)) (uuid "%s"))'
               % (s, x, y, U()))


def hook_pins(c, plist, x, y, deg):
    for num, name, ptype, px, py, ang, unit in plist:
        net = c["nets"][num]
        cx, cy = xform(px, py, x, y, deg)
        if net == "NC":
            out.append('(no_connect (at %g %g) (uuid "%s"))' % (cx, cy, U()))
            continue
        d = outward(ang, deg)
        ex, ey = r(cx + d[0] * STUB), r(cy + d[1] * STUB)
        wire(cx, cy, ex, ey)
        (power if net in POWER_NETS else label)(net, ex, ey, d)


def build(notes):
    used = set()
    for ref, c in C.items():
        used.add(c["lib"])
        plist = pins(lib_symbol(c["lib"]))
        if c["units"]:
            for unit, (x, y, deg) in c["units"].items():
                up = [p for p in plist if p[6] in (0, unit)]
                place(c["lib"], ref, c["value"], c["fp"], x, y, deg, [p[0] for p in up], unit=unit)
                hook_pins(c, up, x, y, deg)
        else:
            x, y, deg = c["sch"]
            place(c["lib"], ref, c["value"], c["fp"], x, y, deg, [p[0] for p in plist])
            hook_pins(c, plist, x, y, deg)
    present = sorted(POWER_NETS)
    for i, net in enumerate(present):
        x, y = 30.48 + 15.24 * i, 25.4
        used.update({"power:PWR_FLAG", "power:" + net})
        place("power:PWR_FLAG", "#FLG%02d" % (i + 1), "PWR_FLAG", "", x, y, 0 if net == "GND" else 180, ["1"],
              power=True, hide_val=True)
        power(net, x, y, (0, 1) if net == "GND" else (0, -1))
    for kind, s, x, y in notes:
        (text if kind == "title" else note)(s, x, y)

    syms = [lib_symbol(l) for l in sorted(used)]
    import design
    hdr = ['(kicad_sch (version 20250114) (generator "eeschema") (generator_version "10.0")',
           '(uuid "%s")' % ROOT, '(paper "A3")',
           '(title_block (title "%s") (date "%s") (rev "%s"))' % (NAME, getattr(design, "DATE", ""), getattr(design, "REV", "")),
           '(lib_symbols']
    body = "\n".join(hdr) + "\n" + "\n".join(dump(s, 1) for s in syms) + "\n)\n" + "\n".join(out)
    body += '\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)\n'
    with open(SCH, "w") as f:
        f.write(body)


if __name__ == "__main__":
    import design
    lib.write_all()
    build(getattr(design, "NOTES", []))
    print("schematic written, root", ROOT)
