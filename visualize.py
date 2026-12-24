#!/usr/bin/env python3
"""Draw a keymap as a web page, reading it straight from keymap.c.

usage: python3 visualize.py [keymap name]     writes keymap.html
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
NAME = sys.argv[1] if len(sys.argv) > 1 else "lily-qwerty-code"
SRC = (ROOT / "keymaps" / NAME / "keymap.c").read_text()

U = 60  # pixels per key unit
W, H = 9.7, 7.6  # size of one half, in units

# Label, or (label, shifted label).
LABELS = {
    "GRV": ("`", "~"), "MINS": ("-", "_"), "EQL": ("=", "+"), "BSLS": ("\\", "|"),
    "LBRC": ("[", "{"), "RBRC": ("]", "}"), "SCLN": (";", ":"), "QUOT": ("'", '"'),
    "COMM": (",", "<"), "DOT": (".", ">"), "SLSH": ("/", "?"),
    "EXLM": "!", "AT": "@", "HASH": "#", "DLR": "$", "PERC": "%", "CIRC": "^",
    "AMPR": "&", "ASTR": "*", "LCBR": "{", "RCBR": "}", "LPRN": "(", "RPRN": ")",
    "TAB": "Tab", "ESC": "Esc", "SPC": "Space", "ENT": "Enter", "BSPC": "Bksp",
    "DEL": "Del", "INS": "Ins", "CAPS": "Caps", "HOME": "Home", "END": "End",
    "PGUP": "PgUp", "PGDN": "PgDn", "LEFT": "←", "RGHT": "→", "UP": "↑", "DOWN": "↓",
    "LSFT": "Shift", "RSFT": "Shift", "LCTL": "Ctrl", "LALT": "Alt", "LGUI": "Super",
    "APP": "Menu", "NLCK": "Num", "KP_SLASH": "/", "KP_ASTERISK": "*",
    "KP_MINUS": "-", "KP_PLUS": "+", "KP_ENTER": "Enter", "KP_DOT": ".",
    "MUTE": "Mute", "VOLU": "Vol+", "VOLD": "Vol-", "MRWD": "Rew", "MFFD": "Fwd",
    "MPRV": "Prev", "MNXT": "Next", "MPLY": "Play", "BRIU": "Bri+", "BRID": "Bri-",
    "MS_U": "Ms ↑", "MS_D": "Ms ↓", "MS_L": "Ms ←", "MS_R": "Ms →",
    "BTN1": "L clk", "BTN2": "R clk", "BTN3": "M clk", "WH_U": "Whl ↑", "WH_D": "Whl ↓",
}
LABELS.update({d: (d, s) for d, s in zip("1234567890", "!@#$%^&*()")})
LABELS.update({c: c for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"})
LABELS.update({f"F{n}": f"F{n}" for n in range(1, 13)})
LABELS.update({f"KP_{n}": str(n) for n in range(10)})
MACROS = {
    "M_BRACKET_IN_CBR": "{}", "M_BRACKET_IN_PRN": "()", "M_BRACKET_IN_BRC": "[]",
    "M_BRACKET_IN_ANG": "<>", "M_BRACKET_OUT_CBR": "}{", "M_BRACKET_OUT_PRN": ")(",
    "M_BRACKET_OUT_BRC": "][", "M_BRACKET_OUT_ANG": "><", "M_ARROW_RMINUS": "->",
    "M_ARROW_LMINUS": "<-", "M_ARROW_REQL": "=>", "M_ARROW_LEQL": "<=",
    "DYN_REC_START1": "Rec 1", "DYN_REC_START2": "Rec 2", "DYN_REC_STOP": "Stop",
    "DYN_MACRO_PLAY1": "Play 1", "DYN_MACRO_PLAY2": "Play 2",
    "CFQ_KC_FN1": "Pad", "CFQ_KC_FN2": "Fn", "QK_BOOT": "Reset",
}
SYSTEM = {
    "TAB", "ESC", "SPC", "ENT", "BSPC", "DEL", "INS", "CAPS", "HOME", "END", "PGUP",
    "PGDN", "LEFT", "RGHT", "UP", "DOWN", "LSFT", "RSFT", "LCTL", "LALT", "LGUI", "APP",
}

# Key positions (x, y, w, h) in keymap.c order. Thumb keys are relative to their pivot.
STAGGER = [0.375, 0.375, 0.125, 0, 0.125, 0.25, 0.25]
COLX = [0, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5]
PIVOT = (6.5, 4.4)


def main_key(row, col):
    if row == 4:
        return (col + 0.5, 4 + STAGGER[col], 1, 1)
    y, h = row, 1
    if col == 6 and row == 1:
        h = 1.5
    if col == 6 and row == 3:
        y, h = 2.5, 1.5
    return (COLX[col], y + STAGGER[col], 1.5 if col == 0 else 1, h)


ROWS = [(0, range(7)), (1, range(7)), (2, range(6)), (3, range(7)), (4, range(5))]
LEFT = [main_key(r, c) for r, cs in ROWS for c in cs]
RIGHT = [main_key(r, c) for r, cs in ROWS for c in reversed(cs)]
LEFT_THUMB = [(1, -1, 1, 1), (2, -1, 1, 1), (2, 0, 1, 1), (0, 0, 1, 2), (1, 0, 1, 2), (2, 1, 1, 1)]
RIGHT_THUMB = [(2, -1, 1, 1), (1, -1, 1, 1), (2, 0, 1, 1), (2, 1, 1, 1), (1, 0, 1, 2), (0, 0, 1, 2)]


def parse():
    defs = dict(re.findall(r"#\s*define (CFQ_USER_KEY\d) (\w+)", SRC))
    layers = {}
    for name, body in re.findall(r"\[(LAYER_\w+)\] = LAYOUT_\w+\((.*?)\n\)", SRC, re.S):
        body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
        codes = [c.strip() for c in body.split(",")]
        codes = [defs.get(c, c) for c in codes if not c.startswith("K80(")]
        assert len(codes) == 76, (name, len(codes))
        layers[name] = codes
    return layers


def look(code):
    """keycode -> (label, shifted label, css class)"""
    if code in MACROS:
        return MACROS[code], "", "layer" if code.startswith("CFQ") else "key"
    if m := re.fullmatch(r"M_WORD_([A-Z])", code):
        word = re.search(rf'#define CFQ_WORD_{m[1]} "(.*)"', SRC)[1]
        return word, "", "key" if word else "none"
    short = code.removeprefix("KC_")
    label = LABELS[short]
    main, shift = label if isinstance(label, tuple) else (label, "")
    return main, shift, "sys" if short in SYSTEM else "key"


def cap(pos, code, below, held, mirror):
    x, y, w, h = pos
    if mirror is not None:
        x = mirror - x - w
    through = code == "KC_TRNS"
    main, shift, cls = look(below if through else code)
    if through:
        cls = "held" if below in held else "thru"
    x, y, w, h = (v * U for v in (x, y, w, h))
    cx, cy = x + w / 2, y + h / 2
    size = 26 if len(main) == 1 else 22 if len(main) == 2 else 16
    out = f'<g class="{cls}"><rect x="{x+2:.1f}" y="{y+2:.1f}" width="{w-4:.1f}" height="{h-4:.1f}" rx="8"/>'
    if shift:
        out += f'<text x="{cx:.1f}" y="{cy-13:.1f}" font-size="17" class="up">{html.escape(shift)}</text>'
        cy += 11
    return out + f'<text x="{cx:.1f}" y="{cy:.1f}" font-size="{size}">{html.escape(main)}</text></g>'


def half(codes, base, held, right):
    keys, thumb = (RIGHT, RIGHT_THUMB) if right else (LEFT, LEFT_THUMB)
    m, tm = (W, 0) if right else (None, None)
    n = len(keys)
    px = (W - PIVOT[0] if right else PIVOT[0]) * U
    main = "".join(cap(p, c, b, held, m) for p, c, b in zip(keys, codes, base))
    thumbs = "".join(cap(p, c, b, held, tm) for p, c, b in zip(thumb, codes[n:], base[n:]))
    side = "Right" if right else "Left"
    return (
        f'<svg viewBox="0 0 {W*U:.0f} {H*U:.0f}" role="img" aria-label="{side} half">{main}'
        f'<g transform="translate({px:.0f} {PIVOT[1]*U:.0f}) rotate({-30 if right else 30})">{thumbs}</g></svg>'
    )


INFO = [
    ("LAYER_BASE", "Base", "What you get with no layer key held.", ()),
    ("LAYER_KPAD", "Keypad and brackets",
     "Hold the left thumb’s Pad key, or tap it to stay here and tap again to leave. Bracket pairs leave the cursor between the two. "
     "The left thumb cluster records and plays macros.", ("CFQ_KC_FN1",)),
    ("LAYER_FKEY", "Function, media and mouse", "Hold the right thumb’s Fn key, or tap it to stay here and tap again to leave.", ("CFQ_KC_FN2",)),
    ("LAYER_WORD", "Numbers and words",
     "Hold both layer keys. The dashed letter keys are word macros with no words set, so they type nothing.",
     ("CFQ_KC_FN1", "CFQ_KC_FN2")),
]

layers = parse()
base = layers["LAYER_BASE"]
sections = ""
for i, (key, title, text, held) in enumerate(INFO):
    codes = layers[key]
    sections += (
        f'<section><header><h2>{title}</h2><p>{text}</p></header><div class="board">'
        f"{half(codes[:38], base[:38], held, False)}{half(codes[38:], base[38:], held, True)}</div></section>\n"
    )

page = (ROOT / "visualize.template.html").read_text()
(ROOT / "keymap.html").write_text(page.replace("{{name}}", html.escape(NAME)).replace("{{sections}}", sections))
print("wrote keymap.html")
