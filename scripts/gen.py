"""Gera o hero e o rodape do perfil, com o Clawd (pet do Claude) em pixel art.

Os quadros (assets/sprite/*.png, recortados dos GIFs clawd-laptop) vao
embutidos em base64 e animados com steps().

Uso:  python scripts/gen.py      Saida: assets/hero.svg, assets/footer.svg (+ -static)
SVG puro com animacao CSS (o GitHub mostra SVG como <img>: nada de JS).
"""
import base64, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

BG, CARD, CARD2, LINE = "#16110e", "#1f1814", "#2a201a", "#4a3a30"
ORANGE, ORANGE_D, CREAM, MUTED, AMBER = "#d97757", "#a9553a", "#f5e9dc", "#b8a596", "#f2c46d"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

PIX = {"O": ORANGE, "d": ORANGE_D, "K": "#1a0f0a"}
PET = [
    "..OOOOOOOOOOOO..",
    "..OOOOOOOOOOOO..",
    "OOOOKKOOOOKKOOOO",
    "OOOOKKOOOOKKOOOO",
    "..OOOOOOOOOOOO..",
    "..ddddddddddddd.",
    "..O.O.O..O.O.O..",
    "..O.O.O..O.O.O..",
]
PET = [r[:16].ljust(16, ".") for r in PET]
PET[5] = "..dddddddddddd.."


def rects(grid, only=None, skip=None):
    out = []
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            c = row[x]
            if c == "." or (only and c not in only) or (skip and c in skip):
                x += 1
                continue
            x2 = x
            while x2 + 1 < len(row) and row[x2 + 1] == c:
                x2 += 1
            out.append(f'<rect x="{x}" y="{y}" width="{x2-x+1}" height="1" fill="{PIX[c]}"/>')
            x = x2 + 1
    return "".join(out)


def pet(x, y, s, cls="bob"):
    body = rects(PET[:6], skip="K")
    eyes = rects(PET[:6], only="K")
    legs_a = rects(PET[6:]).replace('y="0"', 'y="6"').replace('y="1"', 'y="7"')
    # segunda pose das perninhas (andando)
    alt = ["...O.O.O..O.O.O.", "...O.O.O..O.O.O."]
    legs_b = rects(alt).replace('y="0"', 'y="6"').replace('y="1"', 'y="7"')
    lids = f'<rect x="4" y="2" width="2" height="2" fill="{ORANGE}"/><rect x="10" y="2" width="2" height="2" fill="{ORANGE}"/>'
    return (f'<g transform="translate({x} {y}) scale({s})" shape-rendering="crispEdges"><g class="{cls}">'
            f'{body}{eyes}<g class="blink">{lids}</g>'
            f'<g class="la">{legs_a}</g><g class="lb">{legs_b}</g></g></g>')


FW, FH = 169, 84
FRAMES = {"idle": (6, 1.08), "run": (8, 1.44), "wave": (4, 1.0), "jump": (5, 1.0)}


def clawd(anim, x, y, h):
    n, dur = FRAMES[anim]
    w = h * FW / FH
    b64 = base64.b64encode((ASSETS / "sprite" / f"{anim}.png").read_bytes()).decode()
    return (f'<svg x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" viewBox="0 0 {FW} {FH}" overflow="hidden">'
            f'<image style="animation:f{anim} {dur}s steps({n}) infinite" width="{FW*n}" height="{FH}" '
            f'image-rendering="pixelated" href="data:image/png;base64,{b64}"/></svg>')


def spinner(cx, cy, r=9, c=ORANGE):
    """O asterisco do Claude, girando."""
    arms = "".join(f'<rect x="{cx-1.5}" y="{cy-r}" width="3" height="{2*r}" rx="1.5" fill="{c}" transform="rotate({a} {cx} {cy})"/>'
                   for a in (0, 45, 90, 135))
    return f'<g class="spin" style="transform-origin:{cx}px {cy}px">{arms}</g>'


MOTION = """
.bob{animation:bob 1.6s steps(2,jump-none) infinite}
.blink{opacity:0;animation:blink 4.5s steps(1) infinite}
.lb{opacity:0}
.walking .la{animation:la .5s steps(1) infinite}.walking .lb{animation:lb .5s steps(1) infinite}
.spin{animation:spin 3s linear infinite}
.tw{animation:tw 3s ease-in-out infinite}.tw2{animation:tw 3s ease-in-out 1.5s infinite}
.cover{animation:type 7s steps(32,end) infinite}
.done{animation:done 7s steps(1) infinite}
.caret{animation:caret 1s steps(1) infinite}
.walk{animation:walk 14s linear infinite}
@keyframes fidle{to{transform:translateX(-1014px)}}@keyframes frun{to{transform:translateX(-1352px)}}@keyframes fwave{to{transform:translateX(-676px)}}@keyframes fjump{to{transform:translateX(-845px)}}
@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-1px)}}
@keyframes blink{0%,92%{opacity:0}93%,97%{opacity:1}98%,100%{opacity:0}}
@keyframes la{0%{opacity:1}50%{opacity:0}}
@keyframes lb{0%{opacity:0}50%{opacity:1}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}
@keyframes type{0%{transform:translateX(0)}45%,100%{transform:translateX(360px)}}
@keyframes done{0%,52%{opacity:0}55%,96%{opacity:1}100%{opacity:0}}
@keyframes caret{0%,49%{opacity:1}50%,100%{opacity:0}}
@keyframes walk{0%{transform:translateX(-80px)}100%{transform:translateX(900px)}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.cover{display:none}.done{opacity:1}}
"""
STATIC = "*{animation:none!important}.cover{display:none}.done{opacity:1}.walk{transform:translateX(400px)}"


def write(name, w, h, body, title):
    for suf, css in (("", MOTION), ("-static", STATIC)):
        (ASSETS / f"{name}{suf}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{title}"><title>{title}</title><style>{css}</style>{body}</svg>', encoding="utf-8")


def dots(w, h, n, seed):
    rnd = random.Random(seed)
    return "".join(f'<rect class="{rnd.choice(["tw","tw2",""])}" x="{rnd.randint(16,w-16)}" y="{rnd.randint(16,h-16)}" '
                   f'width="2" height="2" fill="{rnd.choice([ORANGE, CREAM, AMBER])}" opacity=".5"/>' for _ in range(n))


def hero():
    W, H = 840, 300
    b = [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="18" fill="{CARD}" stroke="{LINE}" stroke-width="1.5"/>',
         dots(W, H, 40, 3),
         f'<text x="420" y="30" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="3" fill="{MUTED}">VILSON / CLAUDE CODE</text>',
         f'<line x1="24" y1="44" x2="816" y2="44" stroke="{LINE}"/>',
         f'<text x="44" y="82" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="{ORANGE}">FIND BE TECH // CEO &amp; COFUNDADOR</text>',
         f'<text x="42" y="124" font-family="{SANS}" font-size="38" font-weight="800" fill="{CREAM}">olá, eu sou o Vilson</text>',
         f'<text x="44" y="152" font-family="{SANS}" font-size="15" fill="{MUTED}">Engenharia de Software com IA · Produtos digitais</text>',
         f'<text x="44" y="180" font-family="{SANS}" font-size="16" fill="{AMBER}">IA como parceira, revisão humana sempre.</text>']
    tx, ty, tw, th = 44, 198, 440, 70
    b += [f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="10" fill="{BG}" stroke="{LINE}"/>',
          f'<text x="{tx+14}" y="{ty+20}" font-family="{MONO}" font-size="11" fill="{MUTED}">vilson@find-be-tech:~</text>',
          f'<text x="{tx+14}" y="{ty+40}" font-family="{MONO}" font-size="13" fill="{ORANGE}">❯ <tspan fill="{CREAM}">claude "especifica, testa e revisa"</tspan></text>',
          f'<clipPath id="t"><rect x="{tx+1}" y="{ty+1}" width="{tw-2}" height="{th-2}" rx="9"/></clipPath>',
          f'<g clip-path="url(#t)"><g class="cover"><rect x="{tx+30}" y="{ty+27}" width="400" height="18" fill="{BG}"/></g></g>',
          f'<text class="done" x="{tx+14}" y="{ty+59}" font-family="{MONO}" font-size="12" fill="{AMBER}">✓ testes passando · pronto pro deploy</text>',
          f'<rect class="caret" x="{tx+tw-26}" y="{ty+30}" width="8" height="14" fill="{ORANGE}"/>']
    cx, cy = 668, 160
    b += [f'<circle cx="{cx}" cy="{cy}" r="100" fill="{CARD2}" stroke="{LINE}"/>',
          clawd("idle", cx - 96, cy - 40, 96),
          spinner(cx, cy - 62, 10),
          f'<text x="{cx}" y="285" text-anchor="middle" font-family="{MONO}" font-size="9.5" letter-spacing="2.5" fill="{ORANGE}">MASCOTE / CLAWD</text>',
          f'<text x="44" y="289" font-family="{MONO}" font-size="9.5" letter-spacing="2" fill="{MUTED}">JAVA · KOTLIN · TYPESCRIPT · ANGULAR</text>']
    write("hero", W, H, "".join(b), "Vilson Souza, CEO da Find Be Tech, com o Clawd, o pet do Claude, em pixel art")


def footer():
    W, H = 840, 100
    b = [dots(W, 70, 20, 9),
         f'<line x1="0" y1="88" x2="{W}" y2="88" stroke="{LINE}" stroke-width="2" stroke-dasharray="4 6"/>',
         f'<g class="walk">{clawd("run", 0, 46, 42)}</g>',
         f'<text x="420" y="34" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{MUTED}">VALEU PELA VISITA · ATÉ A PRÓXIMA</text>']
    write("footer", W, H, "".join(b), "Clawd correndo pelo rodapé")


if __name__ == "__main__":
    hero()
    footer()
    print("ok")
