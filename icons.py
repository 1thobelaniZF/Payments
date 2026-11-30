"""Browser-tab icon: a realistic scientific calculator on a transparent background.

Kept in code rather than as image files so it is always deployed with the app.
The shapes are listed once (on a 64 x 64 grid) and drawn both as SVG and as PNG,
so the two always match. A fill is a colour, or ("grad", top, bottom) for a
top-to-bottom gradient.
"""
import io
from functools import lru_cache

# 7-segment digits for the display: which of a,b,c,d,e,f,g are lit
SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd",
        "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def _digit(ch, x, y, w=3.2, h=6.4, t=0.8, colour="#1d2418"):
    """Rectangles for one 7-segment digit with its top-left corner at x, y."""
    m = h / 2
    seg = {"a": (x, y, w, t), "g": (x, y + m - t / 2, w, t), "d": (x, y + h - t, w, t),
           "f": (x, y, t, m), "e": (x, y + m, t, m), "b": (x + w - t, y, t, m), "c": (x + w - t, y + m, t, m)}
    return [(*seg[s], 0.2, colour) for s in SEGS[ch]]


def _shapes():
    s = []
    # body: dark plastic with a lighter rim, and a soft shadow underneath
    s.append((13, 3.5, 40, 60, 6.5, "#00000033"))
    s.append((12, 2, 40, 60, 6.5, ("grad", "#4a505a", "#1e2126")))
    s.append((13, 3, 38, 58, 5.5, ("grad", "#353a42", "#23262c")))
    # solar panel with cell lines
    s.append((31, 5, 17, 4, 0.8, "#3a2a20"))
    s += [(31 + 4.25 * i, 5, 0.4, 4, 0, "#1c140f") for i in (1, 2, 3)]
    s.append((16, 6, 10, 1.6, 0.8, "#8a909a"))  # brand stripe
    # display: black bezel, grey-green LCD, a small input line and a big result
    s.append((15, 10.5, 34, 14, 2, "#111316"))
    s.append((16.5, 12, 31, 11, 1.2, ("grad", "#c8d2b4", "#a9b596")))
    s += [(18 + 2.2 * i, 13.5, 1.6, 1.2, 0.2, "#3c4634") for i in range(6)]
    for i, ch in enumerate("250"):
        s += _digit(ch, 34.5 + 4.2 * i, 15.4)
    # function keys: 3 rows x 6, small and dark; SHIFT yellow, ALPHA red
    for r in range(3):
        for c in range(6):
            x, y = 15 + c * 5.9, 27.5 + r * 3.8
            fill = "#d6a72c" if (r, c) == (0, 0) else "#b8443e" if (r, c) == (0, 1) else "#565c66"
            s.append((x, y + 0.6, 4.4, 2.4, 1, "#0d0f12"))
            s.append((x, y, 4.4, 2.4, 1, fill))
    # main keypad: 4 rows x 5; numbers light, DEL / AC orange, operators grey
    for r in range(4):
        for c in range(5):
            x, y = 15 + c * 7.1, 40 + r * 5.4
            fill = "#e8742c" if (r == 0 and c >= 3) else "#a3a8b0" if c >= 3 else ("grad", "#f1f2f4", "#c9ccd1")
            s.append((x, y + 0.8, 5.8, 4, 1.2, "#0d0f12"))
            s.append((x, y, 5.8, 4, 1.2, fill))
    return s


SHAPES = _shapes()


def _svg():
    defs, body = [], []
    for i, (x, y, w, h, rx, fill) in enumerate(SHAPES):
        if isinstance(fill, tuple):
            defs.append(f'<linearGradient id="g{i}" x1="0" y1="0" x2="0" y2="1">'
                        f'<stop offset="0" stop-color="{fill[1]}"/><stop offset="1" stop-color="{fill[2]}"/></linearGradient>')
            fill = f"url(#g{i})"
        body.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
            + "<defs>" + "".join(defs) + "</defs>" + "".join(body) + "</svg>")


SVG = _svg()


def _rgba(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + ((int(c[6:8], 16),) if len(c) == 8 else (255,))


@lru_cache(maxsize=4)
def png(size):
    """The same icon as a PNG (for /favicon.ico and the iPhone home-screen icon)."""
    from PIL import Image, ImageDraw

    k = 8  # draw large, then shrink, for smooth edges
    im = Image.new("RGBA", (64 * k, 64 * k), (0, 0, 0, 0))
    for x, y, w, h, rx, fill in SHAPES:
        box = (round(x * k), round(y * k), round((x + w) * k), round((y + h) * k))
        bw, bh = box[2] - box[0], box[3] - box[1]
        if bw <= 0 or bh <= 0:
            continue
        mask = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw - 1, bh - 1), radius=rx * k, fill=255)
        if isinstance(fill, tuple):
            top, bot = _rgba(fill[1]), _rgba(fill[2])
            tile = Image.new("RGBA", (1, bh))
            for j in range(bh):
                t = j / max(bh - 1, 1)
                tile.putpixel((0, j), tuple(round(a + (b - a) * t) for a, b in zip(top, bot)))
            tile = tile.resize((bw, bh))
        else:
            tile = Image.new("RGBA", (bw, bh), _rgba(fill))
        alpha = Image.composite(tile.getchannel("A"), Image.new("L", (bw, bh), 0), mask)
        tile.putalpha(alpha)
        im.alpha_composite(tile, (box[0], box[1]))
    out = io.BytesIO()
    im.resize((size, size), Image.LANCZOS).save(out, "PNG")
    return out.getvalue()
