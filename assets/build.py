"""Rebuilds every SVG in this folder, in the visual language of the portfolio.

    pip install fonttools brotli uharfbuzz
    python assets/build.py path/to/GoogleSansFlex.woff2

Text becomes outlines, so it looks the same everywhere without shipping a font.
"""
import io, os, sys
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = os.path.dirname(os.path.abspath(__file__))
THEMES = {
    'light': dict(ink='#1d1d1f', soft='#6e6e73', line='#e3e3e8', orb='#d97706'),
    'dark': dict(ink='#f5f5f7', soft='#a1a1a6', line='#303034', orb='#f2f1ea'),
}
SPRING = 'linear(0,.009,.037 2.3%,.153 5%,.6 12.6%,.812 17.2%,.975 22.7%,1.03 26%,1.062 30%,1.069 34%,1.059 39%,1.018 51%,1.002 60%,.997 70%,1)'
EASE = 'cubic-bezier(.2,.8,.2,1)'
RISE, FALL = 'cubic-bezier(.333,.667,.667,1)', 'cubic-bezier(.333,0,.667,.333)'  # exact parabola halves
W, LOOP, BYE = 840, 18, 17.2


class Face:
    def __init__(self, path, weight):
        font = TTFont(path)
        if 'fvar' in font:
            axes = {a.axisTag: a.defaultValue for a in font['fvar'].axes}
            font = instantiateVariableFont(font, {**axes, 'wght': weight})
        font.flavor = None
        raw = io.BytesIO()
        font.save(raw)
        self.glyphs, self.names = font.getGlyphSet(), font.getGlyphOrder()
        self.upm, self.hb = font['head'].unitsPerEm, hb.Font(hb.Face(raw.getvalue()))

    def set(self, text, x, y, size, tracking=0):
        """Shape a line. Returns [(path, left, right, cluster)] and the end x."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        k, out = size / self.upm, []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f'{v:.2f}'.rstrip('0').rstrip('.'))
            self.glyphs[self.names[info.codepoint]].draw(
                TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y - pos.y_offset * k)))
            right = x + pos.x_advance * k
            out.append((pen.getCommands(), x, right, info.cluster))
            x = right + tracking * size
        return out, x

    def line(self, *args, **kw):
        return ''.join(g[0] for g in self.set(*args, **kw)[0])


class Film:
    """Collects keyframes written in seconds of one shared loop."""
    def __init__(self):
        self.css, self.n = '', 0

    def cue(self, *frames):
        """frames: (seconds, declarations[, easing towards the next frame]) -> class name"""
        name = f'k{self.n}'
        self.n += 1
        frames = list(frames)
        if frames[0][0] > 0:
            frames.insert(0, (0, frames[0][1]))
        if frames[-1][0] < LOOP:
            frames.append((LOOP, frames[-1][1]))
        body = ''.join(f'{f[0] / LOOP * 100:.4g}%{{{f[1]}' + (f';animation-timing-function:{f[2]}' if len(f) > 2 else '') + '}' for f in frames)
        self.css += f'@keyframes {name}{{{body}}}.{name}{{animation-name:{name}}}'
        return 'a ' + name

    def svg(self, h, title, body, w=W, frozen=None):
        stop = f'.a{{animation-play-state:paused;animation-delay:-{frozen}s}}' if frozen is not None else ''
        anim = f'<style>.a{{animation-duration:{LOOP}s;animation-iteration-count:infinite}}{self.css}{stop}@media(prefers-reduced-motion:reduce){{.a{{animation:none}}}}</style>' if self.css else ''
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{title}</title>{anim}{body}</svg>\n'


def move(x=0, y=0):
    return f'transform:translate({x:.2f}px,{y:.2f}px)'


def glide(p):
    """Position along the name at progress p: soft start, soft landing."""
    return p * p * (3 - 2 * p) * .6 + p * .4


def hero(theme, reg, med, frozen=None):
    c, f = THEMES[theme], Film()
    top, base, mid = 38, 166, 143            # header line, name baseline, centre of its x-height
    think, write, done = .5, 3.7, 5.5        # the orb appears, writes, has written
    body = ''

    # What the agent is doing, one step at a time
    steps = [('Who is Gianluigi?', .15, 1.55), ('Searching memory', 1.7, 2.55), ('Calling tools', 2.7, 3.55)]
    for text, a, b in steps:
        k = f.cue((a, 'opacity:0;' + move(0, 9), EASE), (a + .5, 'opacity:1;' + move()), (b, 'opacity:1;' + move(), 'ease-in'), (b + .2, 'opacity:0;' + move(0, -7)))
        body += f'<path class="{k}" opacity="0" fill="{c["soft"]}" d="{reg.line(text, 0, top, 22)}"/>'
    k = f.cue((done + .3, 'opacity:0;' + move(0, 9), EASE), (done + 1.1, 'opacity:1;' + move()))
    body += f'<path class="{k}" fill="{c["soft"]}" d="{reg.line("Venice", 0, top, 22)}"/>'

    # The name: each letter leaves the light and cools down to ink
    letters, end = med.set('Gianluigi Vazzoler', -3, base, 88, -.045)
    x0, x1 = 13, end + 20
    for d, l, r, _ in letters:
        if not d:
            continue
        want = min(max((r - x0) / (x1 - x0), 0), 1)
        p = next(i / 400 for i in range(401) if glide(i / 400) >= want)
        t = write + p * (done - write)
        k = f.cue((t, f'opacity:0;fill:{c["orb"]};' + move(0, 12), EASE), (t + .35, f'opacity:1;fill:{c["orb"]};' + move(0, 1.2), 'ease-out'), (t + 1.1, f'opacity:1;fill:{c["ink"]};' + move()))
        body += f'<path class="{k}" fill="{c["ink"]}" d="{d}"/>'

    # The sentence follows, word by word
    line, words = 'I build AI agents at Golden Goose, in Venice.', {}
    for d, _, _, i in reg.set(line, 0, 222, 27, -.015)[0]:
        words.setdefault(line[:i].count(' ') + (line[i] == ' '), []).append(d)
    for i, ds in words.items():
        t = done + .35 + i * .07
        k = f.cue((t, 'opacity:0;' + move(0, 10), EASE), (t + .9, 'opacity:1;' + move()))
        body += f'<path class="{k}" fill="{c["ink"]}" d="{"".join(ds)}"/>'

    # The orb: a thought, then a cursor, then the sun or the moon of the portfolio
    hx, hy, size = W - 24, top - 7, 1.9
    fly, land = done + .12, done + .95
    path = [(write + i / 16 * (done - write), move(x0 + glide(i / 16) * (x1 - x0)), 'linear') for i in range(17)]
    ox = f.cue((0, move(x0)), *path[:-1], (done, move(x1)), (fly, move(x1), 'cubic-bezier(.4,0,.2,1)'), (land, move(hx)))
    oy = f.cue((0, move(0, mid)), (fly, move(0, mid), 'cubic-bezier(.5,0,.1,1)'), (land, move(0, hy)))
    s = lambda v: f'transform:scale({v})'
    beat = [(think, s(0), SPRING), (think + .8, s(1), 'ease-in-out')]
    beat += [(1.7 + i * .5, s(.62 if i % 2 == 0 else 1), 'ease-in-out') for i in range(4)] + [(write, s(1))]
    pulse = f.cue(*beat)
    t = land - .12
    night = theme == 'dark'
    small, full = s(.56), s(1 if night else .56)
    disc = f.cue((t, small, SPRING), (t + 1, full))
    bite = f.cue((t, move(15, -13), SPRING), (t + 1, move()))
    art = f'<circle class="{disc}" r="8.6" style="{full}"/>'
    if night:
        art = f'<mask id="m" maskUnits="userSpaceOnUse" x="-16" y="-16" width="32" height="32"><path fill="#fff" d="M-16-16h32v32h-32z"/><circle class="{bite}" cx="4.6" cy="-3.8" r="7.2" fill="#000"/></mask><g mask="url(#m)">{art}</g>'
        for j, (x, y, q) in enumerate([(6.2, -5.7, 2.7), (2.2, -1.5, 1.6)]):
            a = t + .35 + j * .14
            k = f.cue((a, 'transform:scale(0) rotate(-90deg)', SPRING), (a + .9, 'transform:none'))
            n = q / 4.5
            art += f'<g transform="translate({x} {y})"><path class="{k}" d="M0-{q}Q{n:.2f}-{n:.2f} {q} 0Q{n:.2f} {n:.2f} 0 {q}Q-{n:.2f} {n:.2f}-{q} 0Q-{n:.2f}-{n:.2f} 0-{q}z"/></g>'
    else:
        turn = f.cue((t, 'transform:rotate(-75deg)', SPRING), (t + 1.1, 'transform:none'))
        rays = ''
        for i in range(8):
            a = t + .1 + i * .028
            k = f.cue((a, 'stroke-dashoffset:1;opacity:0', EASE), (a + .4, 'stroke-dashoffset:0;opacity:1'))
            rays += f'<path class="{k}" pathLength="1" stroke-dasharray="1 2" transform="rotate({i * 45})" d="M0-8.300V-10.500"/>'
        art += f'<g class="{turn}" fill="none" stroke="{c["orb"]}" stroke-width="1.9" stroke-linecap="round">{rays}</g>'
    body += f'<g class="{ox}" style="{move(hx)}"><g class="{oy}" style="{move(0, hy)}"><g transform="scale({size})"><g class="{pulse}" fill="{c["orb"]}">{art}</g></g></g></g>'

    bye = f.cue((0, 'opacity:1'), (BYE, 'opacity:1', 'ease-in-out'), (LOOP - .1, 'opacity:0'))
    return f.svg(248, 'Gianluigi Vazzoler. I build AI agents at Golden Goose, in Venice.', f'<g class="{bye}">{body}</g>', frozen=frozen)


STOPS = [('Trento', 'AI Systems'), ('Trondheim', 'NTNU'), ('Montréal', 'ÉTS'), ('Venice', 'Golden Goose')]


def route(theme, reg, med, frozen=None):
    """Waits for the hero to settle, then hops from city to city."""
    c, f = THEMES[theme], Film()
    y, r, col, start, air, rest = 58, 6, 224, 8, .72, .75
    body = f'<path stroke="{c["line"]}" d="M0 {y + .5}H{W}"/>'
    legs = [(start + i * (air + rest), start + i * (air + rest) + air) for i in range(3)]
    xs = [r + i * col for i in range(4)]
    fx, fy, fs = [(0, move(xs[0]))], [(0, move())], [(0, 'transform:none')]
    for i, (a, b) in enumerate(legs):
        m = (a + b) / 2
        fx += [(a, move(xs[i]), 'linear'), (b, move(xs[i + 1]))]
        fy += [(a, move(), RISE), (m, move(0, -42), FALL), (b, move())]
        fs += [(a - .16, 'transform:none', 'ease-out'), (a, 'transform:scale(1.14,.84)', 'ease-out'), (a + .14, 'transform:none'),
               (b, 'transform:none', 'ease-out'), (b + .07, 'transform:scale(1.2,.78)', SPRING), (b + .55, 'transform:none')]
    for i, (city, what) in enumerate(STOPS):
        lit, dim = 'opacity:1', 'opacity:.45'
        on = [(0, lit)] if i == 0 else [(legs[i - 1][1] - .12, dim, 'ease-out'), (legs[i - 1][1] + .25, lit)]
        off = [(legs[i][0], lit, 'ease-out'), (legs[i][0] + .35, dim)] if i < 3 else []
        x = i * col
        body += f'<g class="{f.cue(*on, *off)}"><path fill="{c["ink"]}" d="{med.line(city, x, y + 34, 19)}"/><path fill="{c["soft"]}" d="{reg.line(what, x, y + 58, 16)}"/></g>'
    body += (f'<g class="{f.cue(*fx)}" style="{move(xs[3])}"><g class="{f.cue(*fy)}"><g transform="translate(0 {y})">'
             f'<circle class="{f.cue(*fs)}" cy="{-r}" r="{r}" fill="{c["orb"]}"/></g></g></g>')
    bye = f.cue((0, 'opacity:0', 'ease-out'), (.6, 'opacity:1'), (BYE, 'opacity:1', 'ease-in-out'), (LOOP - .1, 'opacity:0'))
    return f.svg(128, 'Trento, Trondheim, Montréal, Venice', f'<g class="{bye}">{body}</g>', frozen=frozen)


def link(label, theme, reg):
    c = THEMES[theme]
    glyphs, end = reg.set(label, 0, 26, 18)
    d = ''.join(g[0] for g in glyphs)
    arrow = f'<path transform="translate({end + 6:.1f} 13)" fill="none" stroke="{c["soft"]}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" d="M2.500 9.500l7-7M4 2.500h5.500V8"/>'
    return Film().svg(40, label, f'<path fill="{c["ink"]}" d="{d}"/>{arrow}', w=round(end + 46))


if __name__ == '__main__':
    reg, med = Face(sys.argv[1], 400), Face(sys.argv[1], 500)
    for t in THEMES:
        files = {'hero': hero(t, reg, med), 'route': route(t, reg, med), 'linkedin': link('LinkedIn', t, reg), 'email': link('Email', t, reg), 'website': link('Website', t, reg)}
        for name, svg in files.items():
            with open(os.path.join(OUT, f'{name}-{t}.svg'), 'w') as fh:
                fh.write(svg)
