"""Draw the lab's figures. Python 3.10+, no packages, files or network inputs."""

from pathlib import Path

HERE = Path(__file__).parent
INK, PAPER, AMBER = "#12202b", "#f4f1e5", "#ffad59"


def svg(title, layers, height, width=960):
    body = "\n".join(layers)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img">\n'
            f'<title>{title}</title>\n{body}\n</svg>\n')


def label(x, y, text, color, size=22):
    return (f'<text x="{x}" y="{y}" text-anchor="middle" fill="{color}" '
            f'font-size="{size}" font-weight="bold" font-family="monospace">{text}</text>')


def pitch(answer=False):
    # The visible path is a line of slope ±0.3. Both hidden paths match
    # position and tangent at the start and end of the missing footage.
    h = 360
    parts = ['<rect width="960" height="360" rx="14" fill="#063d37"/>']
    for x in range(30, 930, 150):
        parts.append(f'<rect x="{x}" y="18" width="75" height="324" fill="#09483f"/>')
    parts += ['<g stroke="#448072" fill="none" stroke-width="2">',
              '<path d="M30 18H930V342H30Z M480 18V342 M30 100H115V260H30 M930 100H845V260H930"/>',
              '<circle cx="480" cy="180" r="82"/></g>']
    if not answer:
        parts += ['<defs><pattern id="blind" width="12" height="12" patternUnits="userSpaceOnUse">'
                  '<path d="M0 12L12 0" stroke="#19423f" stroke-width="3"/></pattern></defs>',
                  '<rect x="340" width="280" height="360" fill="#092d2b"/>',
                  '<rect x="340" width="280" height="360" fill="url(#blind)"/>',
                  '<rect x="366" y="152" width="228" height="56" rx="28" fill="#092d2b"/>',
                  label(480, 188, "NO FOOTAGE", "#c0e2cb", 24)]
    for i, (y, edge, name, end) in enumerate([(54, 138, 7, "A"), (306, 222, 11, "B")]):
        color = AMBER if not i else PAPER
        for x1,x2,y1,y2 in [(60,340,y,edge),(620,900,edge,y)]:
            shade = color if x1 == 60 else PAPER
            parts.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{shade}" stroke-width="3"/>')
            for j in range(1,6):
                x, pos = x1+round(j*280/5), y1+round(j*(y2-y1)/5, 1)
                parts.append(f'<circle cx="{x}" cy="{pos}" r="6" fill="{shade}"/>')
        for x, code, tint in [(60,name,color),(900,end,PAPER)]:
            parts.append(f'<circle cx="{x}" cy="{y}" r="26" fill="{tint}"/>')
            parts.append(label(x, y+9, code, INK, 26))
        if answer:
            # Quadratic with shared tangent lines at the two boundaries.
            path = f'Q480 180 620 {edge}' if answer == 'turn' else f'L620 {h-edge}'
            parts.append(f'<path d="M340 {edge}{path}" stroke="{color}" stroke-width="5" '
                         'stroke-dasharray="10 6" fill="none"/>')
            if not i:
                finish = y if answer == 'turn' else h-y
                parts.append(f'<path d="M620 {edge if answer=="turn" else h-edge}L900 {finish}" '
                             f'stroke="{AMBER}" stroke-width="6"/>')
    if answer:
        # Draw the highlighted path last, above the white markers.
        y = 54 if answer == 'turn' else 306
        parts += [f'<circle cx="900" cy="{y}" r="26" fill="{AMBER}"/>',
                  label(900, y+9, "A" if y == 54 else "B", INK, 26)]
    return svg("Two tracks across a missing interval", parts, h)


def wheel(x, y, angle=0, motion=""):
    parts = [f'<g transform="translate({x} {y})">']
    for i in range(16):
        parts.append(f'<path d="M0 -66V-60" stroke="#838e9b" stroke-width="2" transform="rotate({22.5*i})"/>')
    parts += ['<circle r="53" fill="#192938" stroke="#dde2da" stroke-width="2"/>',
              f'<g transform="rotate({angle})"><g class="{motion}">',
              f'<path d="M0 0V-44" stroke="{AMBER}" stroke-width="4"/>',
              f'<circle cy="-44" r="8" fill="{AMBER}"/></g></g>',
              f'<circle r="5" fill="{PAPER}"/></g>']
    return "".join(parts)


def strip():
    parts = ['<rect width="960" height="280" rx="14" fill="#101820"/>']
    for x in range(23, 940, 36):
        for y in (12, 254):
            parts.append(f'<rect x="{x}" y="{y}" width="14" height="14" rx="3" fill="#dcdcd3"/>')
    for i in range(5):
        x = 108+186*i
        parts += [f'<rect x="{x-86}" y="40" width="172" height="200" rx="6" fill="#253340"/>',
                  wheel(x,123,(-45*i)%360), label(x,222,f"{i*100} ms",PAPER)]
    return svg("Five exposures, 100 milliseconds apart", parts, 280)


def rotors():
    # Slow playback by a factor of 10. The two dots coincide once per second.
    parts = ['''<style>
@keyframes left {to {transform:rotate(-360deg)}}
@keyframes right {to {transform:rotate(2520deg)}}
@keyframes tick {0%,100% {opacity:1} 30%,70% {opacity:.18}}
@media (prefers-reduced-motion: no-preference) {
.slow {animation:left 8s linear infinite}
.fast {animation:right 8s linear infinite}
.sync {animation:tick 1s linear infinite}
}
</style>''', '<rect width="960" height="300" rx="14" fill="#101820"/>',
             '<g transform="scale(1.35)">', wheel(172,94,motion="slow"),
             wheel(539,94,motion="fast"), '</g>',
             label(232,264,"−45° / frame",PAPER,27),label(728,264,"+315° / frame",PAPER,27),
             '<circle class="sync" cx="480" cy="120" r="10" fill="#ffad59"/>',
             label(480,167,"FRAME","#a6b6c5",18)]
    return svg("Two different speeds, identical recorded positions", parts, 300)


# Five bits per row. Each bit selects one of two balanced 4 by 4 tiles.
GLYPHS = {
    "P": [30,17,17,30,16,16,16], "A": [14,17,17,31,17,17,17],
    "S": [15,16,16,14,1,1,30], "H": [17,17,17,31,17,17,17],
    "O": [14,17,17,17,17,17,14], "T": [31,4,4,4,4,4,4],
}


def image(word):
    mask = [[False]*33 for _ in range(11)]
    offset = (33-(6*len(word)-1))//2
    for index, letter in enumerate(word):
        for y, bits in enumerate(GLYPHS[letter]):
            for x in range(5):
                mask[2+y][offset+6*index+x] = bool(bits & (16 >> x))
    return [[int((y%4 if mask[y//4][x//4] else x%4) < 2)
             for x in range(132)] for y in range(44)]


def pool(pixels, size):
    return [[sum(sum(row[x:x+size]) for row in pixels[y:y+size]) / size**2
             for x in range(0,132,size)] for y in range(0,44,size)]


def tiles(size):
    # Collapse adjacent horizontal runs into a path. One intensity channel.
    parts = ['<rect width="960" height="384" rx="12" fill="#eceae3"/>']
    for i, word in enumerate(("PASS","SHOOT")):
        pos = 32 + i*176
        parts.append(label(66,pos+78,chr(65+i),INK,34))
        data = pool(image(word),size)
        parts.append(f'<g transform="translate(130 {pos}) scale({6*size} {3*size})" '
                     'shape-rendering="crispEdges">')
        parts.append(f'<rect width="{132//size}" height="{44//size}" fill="#fff"/>')
        for color,value in [("#000",0),("#808080",0.5)]:
            commands = []
            for y,row in enumerate(data):
                start = None
                for x,shade in enumerate(row+[None]):
                    if shade == value and start is None:
                        start = x
                    elif shade != value and start is not None:
                        commands.append(f'M{start} {y}h{x-start}v1H{start}Z')
                        start = None
            if commands:
                parts.append(f'<path fill="{color}" d="{"".join(commands)}"/>')
        parts.append('</g>')
    return svg(f"Two signals at block size {size}",parts,384)


def build():
    figures = {"pitch": pitch(), "cut": pitch("turn"), "cross": pitch("cross"),
               "film": strip(), "rotors": rotors(), "signals": tiles(1), "pooled": tiles(4)}
    for name, data in figures.items():
        (HERE / f"{name}.svg").write_text(data, encoding="utf-8")


if __name__ == "__main__":
    build()
