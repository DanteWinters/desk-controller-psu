import sys
from sexp import parse, find, find1, walk

LIB = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
_cache = {}


def load_lib(name):
    if name not in _cache:
        _cache[name] = parse(open(LIB + name + ".kicad_sym").read())
    return _cache[name]


def get_symbol(libname, sym):
    for s in find(load_lib(libname), "symbol"):
        if s[1] == sym:
            return s
    raise KeyError(sym)


def pins(s):
    """[(number, name, type, x, y, angle, unit)] ; unit 0 = common to all units."""
    out = []
    for sub in find(s, "symbol"):
        unit = int(str(sub[1]).rsplit("_", 2)[-2])
        for e in walk(sub):
            if isinstance(e, list) and e and e[0] == "pin":
                at = find1(e, "at")
                out.append((str(find1(e, "number")[1]), str(find1(e, "name")[1]), e[1],
                            float(at[1]), float(at[2]), float(at[3]), unit))
    return out


if __name__ == "__main__":
    for spec in sys.argv[1:]:
        l, n = spec.split(":")
        print(spec)
        for p in pins(get_symbol(l, n)):
            print("   ", p)
