"""Builds the .kicad_pcb from design.py + exported netlist (run with KiCad's python)."""
import os
import sys
import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I
from sexp import parse, find, find1
import design as D

OX, OY = 30.0, 30.0
SYS_FP = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints/"
PCB = os.path.join(D.PROJECT, D.NAME + ".kicad_pcb")
LAYER = {"F": pcbnew.F_Cu, "B": pcbnew.B_Cu}


def P(x, y):
    return VECTOR2I(FromMM(OX + x), FromMM(OY + y))


with open(PCB, "w") as f:
    f.write('(kicad_pcb (version 20260206) (generator "pcbnew") (generator_version "10.0")\n)')
board = pcbnew.LoadBoard(PCB)
board.SetCopperLayerCount(2)

nl = parse(open(sys.argv[1]).read())
comp_uuid = {str(find1(c, "ref")[1]): str(find1(c, "tstamps")[1]) for c in find(find1(nl, "components"), "comp")}
pad_net, nets = {}, {}
for net in find(find1(nl, "nets"), "net"):
    name = str(find1(net, "name")[1])
    ni = pcbnew.NETINFO_ITEM(board, name)
    board.Add(ni)
    nets[name] = ni
    for node in find(net, "node"):
        pad_net[(str(find1(node, "ref")[1]), str(find1(node, "pin")[1]))] = ni


def N(name):
    return nets.get(name) or nets["/" + name]


def load_fp(fpid):
    nick, name = fpid.split(":")
    path = os.path.join(D.PROJECT, D.NAME + ".pretty") if nick == D.NAME else SYS_FP + nick + ".pretty"
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise RuntimeError("footprint not found " + fpid)
    fp.SetFPID(pcbnew.LIB_ID(nick, name))
    return fp


def place(ref, fpid, value, x, y, rot, side="F"):
    fp = load_fp(fpid)
    fp.SetReference(ref)
    fp.SetValue(value)
    board.Add(fp)
    fp.SetPosition(P(x, y))
    if side == "B":
        fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    fp.SetOrientationDegrees(rot)
    return fp


fps = {}
for ref, c in D.C.items():
    fp = place(ref, c["fp"], c["value"], *c["pcb"])
    fp.SetPath(pcbnew.KIID_PATH("/" + comp_uuid[ref]))
    fp.SetSheetname("/")
    fp.SetSheetfile(D.NAME + ".kicad_sch")
    for pad in fp.Pads():
        ni = pad_net.get((ref, pad.GetNumber()))
        if ni is not None:
            pad.SetNet(ni)
    fps[ref] = fp
for ref, fpid, value, (x, y, rot) in D.MECH:
    fp = place(ref, fpid, value, x, y, rot)
    fp.SetBoardOnly(True)
    fps[ref] = fp

edge = pcbnew.PCB_SHAPE(board)
edge.SetShape(pcbnew.SHAPE_T_RECT)
edge.SetStart(P(0, 0))
edge.SetEnd(P(D.BOARD_W, D.BOARD_H))
edge.SetLayer(pcbnew.Edge_Cuts)
edge.SetWidth(FromMM(0.1))
board.Add(edge)


def resolve(p):
    if isinstance(p, tuple) and isinstance(p[0], str):   # ("REF.PAD", dx, dy)
        base = resolve(p[0])
        return VECTOR2I(base.x + FromMM(p[1]), base.y + FromMM(p[2]))
    if isinstance(p, str):
        ref, num = p.split(".")
        for pad in fps[ref].Pads():
            if pad.GetNumber() == num:
                return pad.GetPosition()
        raise KeyError(p)
    return P(*p)


for net, w, layer, pts in D.TRACKS:
    pts = [resolve(p) for p in pts]
    for a, b in zip(pts, pts[1:]):
        if a == b:
            continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(a)
        t.SetEnd(b)
        t.SetWidth(FromMM(w))
        t.SetLayer(LAYER[layer])
        t.SetNet(N(net))
        board.Add(t)
for net, pt in D.VIAS:
    v = pcbnew.PCB_VIA(board)
    v.SetPosition(resolve(pt))
    v.SetWidth(FromMM(1.8))
    v.SetDrill(FromMM(0.9))
    v.SetNet(N(net))
    board.Add(v)


def poly(z, x1, y1, x2, y2):
    o = z.Outline()
    o.NewOutline()
    for x, y in ((x1, y1), (x2, y1), (x2, y2), (x1, y2)):
        o.Append(P(x, y))


for name, layers, (x1, y1, x2, y2), pour_only in D.KEEPOUTS:
    z = pcbnew.ZONE(board)
    z.SetIsRuleArea(True)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(LAYER[l])
    z.SetLayerSet(ls)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowTracks(not pour_only)
    z.SetDoNotAllowVias(not pour_only)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    z.SetZoneName(name)
    poly(z, x1, y1, x2, y2)
    board.Add(z)

for layer in [LAYER[l] for l in getattr(D, "POUR_LAYERS", ["B", "F"])]:
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(N("GND"))
    z.SetLocalClearance(FromMM(0.5))
    z.SetMinThickness(FromMM(0.5))
    z.SetThermalReliefGap(FromMM(0.5))
    z.SetThermalReliefSpokeWidth(FromMM(0.8))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    poly(z, 0, 0, D.BOARD_W, D.BOARD_H)
    board.Add(z)


def txt(s, x, y, layer=pcbnew.F_SilkS, size=1.0, angle=0, mirror=False, thick=0.15):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(VECTOR2I(FromMM(size), FromMM(size)))
    t.SetTextThickness(FromMM(thick))
    t.SetTextAngleDegrees(angle)
    t.SetMirrored(mirror)
    board.Add(t)


for s, x, y, size, ang in D.SILK:
    txt(s, x, y, size=size, angle=ang)
for s, pt, size in getattr(D, "BOTTOM_SILK", []):
    q = resolve(pt)
    txt(s, ToMM(q.x) - OX, ToMM(q.y) - OY, layer=pcbnew.B_SilkS, size=size, mirror=True, thick=0.12)
bt = getattr(D, "BOTTOM_TEXT", None)
if bt:
    txt(bt[0], bt[1], bt[2], layer=pcbnew.B_Cu, size=2.0, mirror=True, thick=0.4)

pcbnew.ZONE_FILLER(board).Fill(board.Zones())
board.Save(PCB)
print("pcb saved")
