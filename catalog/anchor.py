"""O.A.S. anchor screw drawings: the front render of one model with its own dimensions around it.

The numbers printed are the values of the product drawing. The 3D sizes (MODEL) only place the lines on the render.
All models of a type share one scale, so a 6 mm screw is drawn shorter than a 10 mm one.
"""
from __future__ import annotations

import re

from markupsafe import Markup

from .assets import asset, view

HEAD = {"GS1": ("2.48", "2.15"), "GS2": ("2.98", "2.52"), "GS3": ("2.98", "2.6"), "GS4": ("2.48", "2.3")}  # drawing: width, height
MODEL = {"GS1": 2.48, "GS2": 2.98, "GS3": 2.98, "GS4": 2.72}  # 3D: head width, mm (GS4: over the corners)
W, H, CX, TOP, LONGEST = 440, 640, 214, 62, 488


def _spec(desc: str) -> tuple[list[str], str]:
    *dia, length = re.findall(r"([\d.]+)mm", desc)
    return dia, length


def _scale(kind: str, parts: list[str]) -> float:
    """Pixels per mm that make the longest model of the type LONGEST pixels tall."""
    return min(LONGEST / (MODEL[kind] * v["h"] / v["w"]) for v in (view(p, "Front") for p in parts))


def _across_flats(value: str, s: float, line, tri, text) -> tuple[str, str, str, str]:
    """GS4: small top view of the hexagonal head; its width is measured between two flat sides."""
    x, y, r = 330, 62, 1.24 * s * .7           # centre, half of the width across the flats
    c, xd = r * 2 / 3 ** .5, 330 + r * 1.155 + 14
    pts = "L".join(f"{px:.2f} {py:.2f}" for px, py in
                   ((x - c, y), (x - c / 2, y - r), (x + c / 2, y - r), (x + c, y), (x + c / 2, y + r), (x - c / 2, y + r)))
    return (f'<path class="hx" d="M{pts}Z"/><circle class="hx" cx="{x}" cy="{y}" r="{r * .79:.1f}"/>',
            line(x + c / 2 + 6, y - r, xd + 8, y - r) + line(x + c / 2 + 6, y + r, xd + 8, y + r) + line(xd, y - r, xd, y + r),
            tri(xd, y - r, 0, 8) + tri(xd, y + r, 0, -8),
            text(xd + 9, y + 7, "start", value) + text(x + 24, y + r + 24, "middle", "across flats", ' class="un"'))


def anchor_figure(part: str, desc: str, parts: list[str], shown: bool) -> Markup:
    kind = part[4:7]
    v, s, (dia, length) = view(part, "Front"), _scale(kind, parts), _spec(desc)
    w = MODEL[kind] * s
    h = w * v["h"] / v["w"]
    x0, x1, tip = CX - w / 2, CX + w / 2, TOP + h
    neck = tip - float(length) * s             # under the head, where the length starts
    t = float(dia[-1]) * s / 2                 # half of the thread diameter
    xl, xr, yw, yd = x0 - 34, x1 + 40, TOP - 22, tip + 34
    f = "{:.1f}".format

    def line(*p): return f"M{f(p[0])} {f(p[1])}L{f(p[2])} {f(p[3])}"
    def tri(x, y, dx, dy):                     # arrow head with its tip at x, y
        px, py = (0, 3.5) if dx else (3.5, 0)
        return f"M{f(x + dx + px)} {f(y + dy + py)}L{f(x)} {f(y)}L{f(x + dx - px)} {f(y + dy - py)}Z"
    def text(x, y, anchor, value, cls=""):
        return f'<text{cls} text-anchor="{anchor}" x="{f(x)}" y="{f(y)}">{value}</text>'

    lines = (line(xl - 10, TOP, x0 - 6, TOP) + line(xl - 10, neck, x0 - 6, neck) + line(xl, TOP, xl, neck)
             + line(x1 + 6, neck, xr + 10, neck) + line(CX + 6, tip, xr + 10, tip) + line(xr, neck, xr, tip)
             + line(CX - t, yd, CX + t, yd))
    dashes = line(CX - t, neck + (tip - neck) * .55, CX - t, yd + 8) + line(CX + t, neck + (tip - neck) * .55, CX + t, yd + 8)
    arrows = (tri(xl, TOP, 0, 8) + tri(xl, neck, 0, -8)
              + tri(xr, neck, 0, 8) + tri(xr, tip, 0, -8) + tri(CX - t, yd, 8, 0) + tri(CX + t, yd, -8, 0))
    hw, hh = HEAD[kind]
    hexagon = ""
    if kind == "GS4":
        hexagon, more, heads, width = _across_flats(hw, s, line, tri, text)
    else:
        more = line(x0, yw - 10, x0, TOP - 6) + line(x1, yw - 10, x1, TOP - 6) + line(x0, yw, x1, yw)
        heads, width = tri(x0, yw, 8, 0) + tri(x1, yw, -8, 0), text(CX, yw - 14, "middle", hw)
    lines, arrows = lines + more, arrows + heads
    texts = [width, text(xl - 10, (TOP + neck) / 2 + 7, "end", hh),
             text(xr + 10, (neck + tip) / 2 + 7, "start", length)]
    if len(dia) == 1:
        texts.append(text(CX, yd + 32, "middle", f"Ø {dia[0]}"))
    else:                                      # GS Ⅳ: a = upper thread, b = lower thread
        a = float(dia[0]) * s / 2
        texts += [text(CX, yd + 32, "middle", f"a Ø {dia[0]} · b Ø {dia[1]}"),
                  text(CX + a + 9, neck + (tip - neck) * .30, "start", "a"), text(CX + a + 9, neck + (tip - neck) * .72, "start", "b")]
    texts += [text(12, 24, "start", part, ' class="nm"'), text(W - 12, H - 12, "end", "unit: mm", ' class="un"')]
    src = asset(v["f"])
    return Markup(
        f'<svg class="dimv" data-dim="{part}" role="img" aria-label="{part} dimensions, mm" viewBox="0 0 {W} {H}"{"" if shown else " hidden"}>'
        f'<image {"" if shown else "data-"}href="{src}" x="{f(x0)}" y="{TOP}" width="{f(w)}" height="{f(h)}"/>'
        f'{hexagon}<path class="ds" d="{dashes}"/><path class="ln" d="{lines}"/><path class="ar" d="{arrows}"/>{"".join(texts)}</svg>')


def anchor_figures(models: list[tuple[str, str]], default: str) -> Markup:
    """One drawing per (part, description); `default` is visible, the page script shows the chosen one."""
    parts = [p for p, _ in models]
    return Markup("").join(anchor_figure(p, d, parts, p == default) for p, d in models)
