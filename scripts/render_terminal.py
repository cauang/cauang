#!/usr/bin/env python3
"""Writes the animated terminal of the profile README and its links to assets/.

    python3 scripts/render_terminal.py
"""
from pathlib import Path
from xml.etree import ElementTree
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

BG, LINE = "#0d1117", "#30363d"
BRIGHT, SOFT, TEXT, QUIET = "#e6edf3", "#b7bec6", "#9198a1", "#7d8590"

SIZE = 14      # font size
ADV = 8.4      # width of one character cell
ROW = 20       # height of one row
ROLE = 20      # font size of the profession, the one large line
GAP = 8        # air between a command and its output

COPY = {
    "en": {
        "lang": "en",
        "title": "Cauan Gomes, software engineer",
        "who": ["Cauan Gomes", "Software Engineer",
                "Full stack at ACS Automação"],
        "heads": ["at work", "own projects"],
        "cmds": ["cat about", "cat stack", "cat projects"],
        "team": "team project",
        "panes": ["about", "projects"],
        "place": "Fortaleza, Brazil",
        "wide": [
            "small language with its own compiler, bytecode and VM",
            "answers questions about documents and cites sources",
            "models in plain NumPy, checked against scikit-learn",
            "connects dentistry students with volunteers",
            "tracks sustainable habits",
        ],
        "narrow": [
            "language with its own compiler and VM",
            "answers from documents, citing sources",
            "plain NumPy, checked against scikit-learn",
            "links dentistry students with volunteers",
            "tracks sustainable habits",
        ],
    },
    "pt": {
        "lang": "pt-BR",
        "title": "Cauan Gomes, engenheiro de software",
        "who": ["Cauan Gomes", "Engenheiro de Software",
                "Full stack na ACS Automação"],
        "heads": ["no trabalho", "meus projetos"],
        "cmds": ["cat sobre", "cat stack", "cat projetos"],
        "team": "em equipe",
        "panes": ["sobre", "projetos"],
        "place": "Fortaleza, Brasil",
        "wide": [
            "linguagem com compilador, bytecode e VM próprios",
            "responde perguntas sobre documentos e cita as fontes",
            "modelos em NumPy puro, conferidos com o scikit-learn",
            "conecta estudantes de odontologia a voluntários",
            "acompanha hábitos sustentáveis",
        ],
        "narrow": [
            "linguagem com compilador e VM próprios",
            "responde sobre documentos e cita fontes",
            "NumPy puro, conferido com o scikit-learn",
            "liga alunos de odontologia a voluntários",
            "acompanha hábitos sustentáveis",
        ],
    },
}
WORK = ["Java", "Spring Boot", "Angular", "TypeScript", "PostgreSQL", "Jasper Reports"]
OWN = ["Python", "FastAPI", "Elixir", "Phoenix", "React", "Node.js", "Docker"]
PROJECTS = [("minilang-compiler", False), ("hybrid-rag-api", False),
            ("ml-from-scratch-api", False), ("project-unilink", True),
            ("EcoHabits", True)]

# Timeline, in seconds. The right pane starts typing while the left one settles.
KEY = 0.065                 # one keystroke
T_WHO, T_WHO_OUT = 0.5, 1.5
T_STACK, T_STACK_OUT = 2.0, 3.0
T_PROJ, T_PROJ_OUT = 3.15, 4.3
T_REST = 5.3

LAYOUT = {
    "wide": dict(w=846, pad=28, top=40, right=364, divider=336, col2=17, step=3 * ROW),
    "narrow": dict(w=380, pad=16, top=34, right=16, divider=None, col2=19, step=2.6 * ROW),
}


def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def css():
    return (
        f"text{{font:400 {SIZE}px ui-monospace,SFMono-Regular,Menlo,Consolas,"
        "'Liberation Mono',monospace;white-space:pre}"
        f".b{{fill:{BRIGHT}}}.s{{fill:{SOFT}}}.n{{fill:{BRIGHT};font-size:{ROLE}px;font-weight:600}}.t{{fill:{TEXT}}}"
        f".q{{fill:{QUIET}}}"
        ".i{animation:i .22s ease-out backwards}"
        ".k{animation:i .01s linear backwards}"
        ".x{transform-origin:0 0;animation:x .6s cubic-bezier(.4,0,.1,1) backwards}"
        ".y{animation:y .6s cubic-bezier(.4,0,.1,1) backwards}"
        ".c{opacity:0;animation:c linear backwards}"
        f".r{{animation:r 1.5s {n(T_REST)}s infinite}}"
        f".f{{animation:f {n(T_PROJ)}s}}.g{{animation:g {n(T_PROJ)}s}}"
        "@keyframes i{from{opacity:0}}"
        "@keyframes x{from{transform:scaleX(0)}}"
        "@keyframes y{from{transform:scaleY(0)}}"
        "@keyframes c{from,to{opacity:1}}"
        "@keyframes r{0%,54%{opacity:1}55%,99%{opacity:0}}"
        f"@keyframes f{{from,to{{fill:{SOFT}}}}}"
        f"@keyframes g{{from,to{{fill:{QUIET}}}}}"
    )


class Drawing:
    def __init__(self, limit):
        self.parts, self.types, self.limit = [], [], limit

    def text(self, x, y, s, cls, at=None, end=False, anim=" i", adv=ADV):
        """One run of text on the character grid. `end` right-aligns it at x."""
        width = len(s) * adv
        if end:
            x -= width
        assert x >= 0 and x + width <= self.limit + 0.01, f"overflow: {s!r}"
        c, style = cls, ""
        if at is not None:
            c, style = cls + anim, f' style="animation-delay:{n(at)}s"'
        self.parts.append(
            f'<text class="{c}" x="{n(x)}" y="{n(y)}" textLength="{n(width)}" '
            f'lengthAdjust="spacing"{style}>{escape(s)}</text>')

    def command(self, x, y, s, at):
        """A prompt, then text uncovered one cell at a time behind a cursor."""
        count, width, x0 = len(s), len(s) * ADV, x + 2 * ADV
        typed, begin = count * KEY, at + 0.2
        name = f"m{count}"
        if name not in self.types:
            self.types.append(name)
        self.parts.append(f'<g class="k" style="animation-delay:{n(at)}s">')
        self.text(x, y, "$", "q")
        self.text(x0, y, s, "t")
        self.parts.append(
            f'<g class="c" opacity="0" style="animation-duration:{n(begin + typed + .12)}s">'
            f'<g style="animation:{name} {n(typed)}s {n(begin)}s steps({count}) both">'
            f'<rect x="{n(x0 - .5)}" y="{n(y - 15)}" width="{n(width + 1.5)}" height="{ROW}" fill="{BG}"/>'
            f'<rect x="{n(x0)}" y="{n(y - 12.5)}" width="8" height="16" fill="{TEXT}"/>'
            "</g></g></g>")

    def keyframes(self):
        return "".join(
            f"@keyframes {t}{{from{{transform:none}}to{{transform:translateX({n(int(t[1:]) * ADV)}px)}}}}"
            for t in self.types)


def build(lang, shape):
    c, L = COPY[lang], LAYOUT[shape]
    w, pad, top = L["w"], L["pad"], L["top"]
    edge = w - pad
    d = Drawing(edge)

    # Pane one: who he is, then what he works with.
    y = top
    d.command(pad, y, c["cmds"][0], T_WHO)
    name, role, where = c["who"]
    d.text(pad, y + GAP + ROW, name, "s", T_WHO_OUT)
    d.text(pad, y + GAP + 2.45 * ROW, role, "n", T_WHO_OUT + .08, adv=ROLE * .6)
    d.text(pad, y + GAP + 3.75 * ROW, where, "t", T_WHO_OUT + .16)
    y += GAP + 6 * ROW
    d.command(pad, y, c["cmds"][1], T_STACK)
    x2 = pad + L["col2"] * ADV
    for x, head, items in ((pad, c["heads"][0], WORK), (x2, c["heads"][1], OWN)):
        d.text(x, y + GAP + ROW, head, "q", T_STACK_OUT)
        for i, s in enumerate(items):
            d.text(x, y + GAP + (i + 2) * ROW, s, "s", T_STACK_OUT + (i + 1) * .09)
    left_end = y + GAP + 8 * ROW

    # Pane two: the projects.
    rx = L["right"]
    if L["divider"]:
        y = top
    else:
        mid = left_end + 25.5
        y = mid + 34.5 - .5
    d.command(rx, y, c["cmds"][2], T_PROJ)
    for i, ((name, team), about) in enumerate(zip(PROJECTS, c[shape])):
        at, yy = T_PROJ_OUT + i * .16, y + GAP + ROW + i * L["step"]
        d.text(rx, yy, name, "b", at)
        if team:
            d.text(edge, yy, c["team"], "q", at, end=True)
        d.text(rx, yy + ROW, about, "t", at)
    y += GAP + ROW + 4 * L["step"] + ROW + 2 * ROW

    # Where it rests: an empty prompt with a slow cursor.
    d.parts.append(f'<g class="k" style="animation-delay:{n(T_REST)}s">')
    d.text(rx, y, "$", "q")
    d.parts.append(f'<rect class="r" x="{n(rx + 2 * ADV)}" y="{n(y - 12.5)}" width="8" '
                   f'height="16" fill="{TEXT}"/></g>')

    # Dividers and the status line.
    bar = round(y + 24) + .5
    h = int(bar + 37.5)
    rules = [f'<path class="x" d="M0 {n(bar)}H{w}" stroke="{LINE}"/>']
    if L["divider"]:
        v = L["divider"] + .5
        rules.append(f'<path class="y" style="transform-origin:0 {n(bar)}px;animation-delay:.15s" '
                     f'd="M{v} {n(bar)}V{top - 12}" stroke="{LINE}"/>')
    else:
        rules.append(f'<path class="x" style="animation-delay:.15s" d="M0 {n(mid)}H{w}" stroke="{LINE}"/>')
    sy = bar + 23.5
    d.text(pad, sy, c["panes"][0], "q f")
    # Each label sits under its own pane; stacked panes keep them side by side.
    d.text(rx if L["divider"] else pad + (len(c["panes"][0]) + 3) * ADV, sy, c["panes"][1], "s g")
    d.text(edge, sy, c["place"], "q", end=True)

    desc = ". ".join([*c["who"], c["place"],
                      f'{c["heads"][0]}: {", ".join(WORK)}',
                      f'{c["heads"][1]}: {", ".join(OWN)}']
                     + [f"{p}: {a}" + (f' ({c["team"]})' if t else "")
                        for (p, t), a in zip(PROJECTS, c[shape])]) + "."
    still = "*{animation:none!important}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="t d" xml:lang="{c["lang"]}" '
        f'fill="{TEXT}" font-family="monospace" font-size="{SIZE}">\n'
        f'<title id="t">{escape(c["title"])}</title>\n<desc id="d">{escape(desc)}</desc>\n'
        f'<style>{css()}{d.keyframes()}@media (prefers-reduced-motion:reduce){{{still}}}</style>\n'
        f'<rect width="{w}" height="{h}" fill="{BG}"/>\n'
        + "\n".join(rules + d.parts) + "\n</svg>\n")


def link(name, about, width, pad, end=False):
    """A clickable cell under the terminal, set like one of its projects."""
    d = Drawing(width)
    x, y = (width - pad if end else pad), 22
    d.text(x, y, name, "b", end=end)
    x0 = x - len(name) * ADV if end else x
    d.parts.append(f'<path d="M{n(x0)} {y + 4.5}h{n(len(name) * ADV)}" stroke="{QUIET}"/>')
    if about:
        d.text(x, y + ROW + 2, about, "t", end=end)
    h = 60 if about else 34
    label = f"{name}: {about}" if about else name
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" '
        f'height="{h}" role="img" aria-label="{escape(label)}" font-family="monospace" font-size="{SIZE}">\n'
        f'<style>{css()}</style>\n<rect width="{width}" height="{h}" fill="{BG}"/>\n'
        + "\n".join(d.parts) + "\n</svg>\n")


# The two cells share a row in the README at 40% and 60% of its width.
LINKS = {
    "link-linkedin-wide": ("linkedin", "in/cauang", 338, 28),
    "link-linkedin-narrow": ("linkedin", "in/cauang", 152, 16),
    "link-email-en-wide": ("email", "cauangomes.b@gmail.com", 508, 26),
    "link-email-en-narrow": ("email", "cauangomes.b@gmail.com", 228, 16),
    "link-email-pt-wide": ("e-mail", "cauangomes.b@gmail.com", 508, 26),
    "link-email-pt-narrow": ("e-mail", "cauangomes.b@gmail.com", 228, 16),
    # Language switch: 25% of the width, right-aligned.
    "link-to-pt-wide": ("português", "", 212, 28, True),
    "link-to-pt-narrow": ("português", "", 95, 16, True),
    "link-to-en-wide": ("english", "", 212, 28, True),
    "link-to-en-narrow": ("english", "", 95, 16, True),
}


def main():
    for lang in COPY:
        for shape in LAYOUT:
            name, svg = f"{lang}-{shape}", build(lang, shape)
            ElementTree.fromstring(svg)
            size = len(svg.encode())
            assert size < 20_000, f"{name}: {size} bytes"
            (OUT / f"terminal-{name}.svg").write_text(svg, encoding="utf-8")
            print(f"terminal-{name}.svg  {size} bytes")
    for name, cell in LINKS.items():
        svg = link(*cell)
        ElementTree.fromstring(svg)
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        print(f"{name}.svg  {len(svg.encode())} bytes")


if __name__ == "__main__":
    main()
