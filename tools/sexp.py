"""Minimal KiCad s-expression parser/serializer."""
import re


class Q(str):
    """Quoted string atom."""


_tok = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')


def parse(text):
    pos, stack, n = 0, [[]], len(text)
    while pos < n:
        m = _tok.match(text, pos)
        if not m:
            if text[pos:].strip() == "":
                break
            raise ValueError("parse error at %d" % pos)
        pos = m.end()
        if m.group(1):
            stack.append([])
        elif m.group(2):
            item = stack.pop()
            stack[-1].append(item)
        elif m.group(3) is not None:
            stack[-1].append(Q(m.group(3).replace('\\"', '"').replace("\\\\", "\\")))
        elif m.group(4):
            stack[-1].append(m.group(4))
    return stack[0][0] if len(stack[0]) == 1 else stack[0]


def _atom(a):
    if isinstance(a, Q):
        return '"' + a.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return str(a)


def dump(e, indent=0):
    if not isinstance(e, list):
        return _atom(e)
    if all(not isinstance(x, list) for x in e) and len(e) < 12:
        return "(" + " ".join(_atom(x) for x in e) + ")"
    pad = "\t" * (indent + 1)
    head, i = [], 0
    while i < len(e) and not isinstance(e[i], list):
        head.append(_atom(e[i]))
        i += 1
    out = "(" + " ".join(head)
    for x in e[i:]:
        out += "\n" + pad + dump(x, indent + 1)
    return out + "\n" + "\t" * indent + ")"


def find(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]


def find1(e, key):
    r = find(e, key)
    return r[0] if r else None


def walk(e):
    yield e
    for x in e:
        if isinstance(x, list):
            yield from walk(x)
