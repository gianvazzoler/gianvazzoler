# Rebuilds the two link buttons: run `python assets/links.py` from the repo root.
TH = {
    'dark': dict(ink='#e6edf3', acc='#ff8a3d', heat=['#5b21b6', '#d3216f', '#ff6a2b', '#ffc53d']),
    'light': dict(ink='#1f2328', acc='#d9480f', heat=['#5b21b6', '#c2186b', '#f0441f', '#ff8a00']),
}
W, H, L = 150, 48, 9


def button(label, theme, shift, frozen=None):
    c = TH[theme]
    a, b, r, d = 5, 5, W - 5, H - 5
    corners = [(f'M{a} {b+L}V{b}H{a+L}', 3, 3), (f'M{r-L} {b}H{r}V{b+L}', -3, 3),
               (f'M{a} {d-L}V{d}H{a+L}', 3, -3), (f'M{r-L} {d}H{r}V{d-L}', -3, -3)]
    css = ''
    paths = ''
    for i, (p, x, y) in enumerate(corners):
        css += (f'@keyframes c{i}{{0%,52%,100%{{transform:none}}60%,78%{{transform:translate({x}px,{y}px)}}}}'
                f'.c{i}{{animation-name:c{i};animation-timing-function:cubic-bezier(.7,0,.15,1)}}')
        paths += f'<path class="a c{i}" d="{p}"/>'
    css += (f'@keyframes s{{0%,48%{{transform:translate(-{W+20}px,0)}}84%,100%{{transform:translate({W+20}px,0)}}}}'
            f'.s{{animation-name:s;animation-timing-function:ease-in-out;transform:translate(-{W+20}px,0)}}')
    h = c['heat']
    stops = ''.join(f'<stop offset="{o}" stop-color="{k}" stop-opacity="{q}"/>' for o, k, q in
                    [(0, h[0], 0), (.12, h[0], 1), (.3, h[1], 1), (.45, h[2], 1), (.5, h[3], 1), (.55, h[2], 1), (.7, h[1], 1), (.88, h[0], 1), (1, h[0], 0)])
    delay = f'-{frozen}s!important;animation-play-state:paused' if frozen is not None else f'{shift}s'
    text = f'<text x="{W/2:g}" y="{H/2+5:g}" text-anchor="middle"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"><title>{label}</title>'
            f'<style>text{{font:500 15px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}'
            f'.a{{animation-duration:6s;animation-iteration-count:infinite;animation-delay:{delay}}}{css}'
            f'@media(prefers-reduced-motion:reduce){{.a{{animation:none}}}}</style>'
            f'<defs><linearGradient id="g">{stops}</linearGradient><clipPath id="t">{text}>{label}</text></clipPath></defs>'
            f'{text} fill="{c["ink"]}">{label}</text>'
            f'<g clip-path="url(#t)"><rect class="a s" width="{W}" height="{H}" fill="url(#g)"/></g>'
            f'<g fill="none" stroke="{c["acc"]}" stroke-width="1.6">{paths}</g></svg>')


if __name__ == '__main__':
    for theme in TH:
        for label, shift in (('linkedin', 0), ('email', .5)):
            open(f'assets/{label}-{theme}.svg', 'w').write(button(label, theme, shift))
