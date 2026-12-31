"""Draw the two article figures from the measured CSVs, using the standard library."""
import csv
from pathlib import Path
from statistics import mean
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
INK, MUTED, GRID = '#15253c', '#455873', '#d6deea'
TEAL, RED = '#007363', '#b63d1c'


def read(name):
    with (ROOT / 'results' / name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def label(x, y, text, fill=INK, size=21, align='start', bold=False):
    weight = 700 if bold else 400
    return (f'<text x="{x}" y="{y}" fill="{fill}" text-anchor="{align}" '
            f'font-weight="{weight}" font-size="{size}">{escape(text)}</text>')


def line(x, y, x2, y2, color=GRID, width=1):
    return (f'<path d="M{x} {y}L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>')


def write(filename, title, height, parts):
    body = '\n'.join(parts)
    (ROOT / filename).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 {height}" '
        f'width="920" height="{height}" role="img">\n<title>{title}</title>\n'
        f'<rect width="920" height="{height}" fill="#f8fafc" rx="14"/>\n'
        f'<g font-family="Arial, sans-serif">{body}</g>\n</svg>\n', encoding='utf8')


def stress():
    rows = read('stress.csv')
    title = 'Accuracy on the final write'
    items = [label(38, 52, title, size=32, bold=True),
             label(38, 88, 'Eight seeds per point. Vertical lines span the lowest to highest seed.', MUTED)]
    for x, color, desc in [(42, RED, 'Trained on one overwrite'), (417, TEAL, 'Trained with stale copies')]:
        items += [line(x, 132, x+35, 132, color, 5),
                  label(x+48, 139, desc, color, 22, bold=True)]

    def y(pct):
        return round(518 - 3.24*pct, 2)

    for pct in range(0, 101, 25):
        items += [line(107, y(pct), 855, y(pct)),
                  label(88, y(pct)+7, f'{pct}%', MUTED, 20, 'end')]
    for k in range(1, 8):
        items.append(label(18 + 116*k, 555, str(k), align='middle', bold=True))
    for mode, color, dx in [('repeat', TEAL, 5), ('update', RED, -5)]:
        points = []
        for k in range(1, 8):
            vals = [100*int(r['correct'])/int(r['total']) for r in rows
                    if r['training'] == mode and r['key'] == 'target' and int(r['copies']) == k]
            assert len(vals) == 8
            x = 18 + 116*k + dx
            points.append((x, y(mean(vals))))
            items.append(line(x, y(min(vals)), x, y(max(vals)), color, 2))
            if k == 7 or (mode == 'update' and k == 3):
                items.append(label(x+18, y(mean(vals))+6, f'{mean(vals):.1f}%', color, 22, bold=True))
        path = ' '.join(f'{x},{v}' for x,v in points)
        items.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="4"/>')
        for x, v in points:
            items.append(f'<circle cx="{x}" cy="{v}" r="7" fill="{color}" stroke="white" stroke-width="2"/>')
    items.append(label(480, 597, 'Identical stale writes immediately before the update', INK, 22, 'middle'))
    write('stress.svg', title, 630, items)


def tradeoff():
    title = 'What stronger recency costs'
    rows = read('trials.csv')
    items = [label(38, 52, title, size=32, bold=True),
             label(38, 88, 'Single write, no conflict. Accuracy by position of the requested record.', MUTED)]
    for start, color, name in [(40, TEAL, 'Learned bias'), (315, RED, 'Doubled bias')]:
        items.append(f'<rect x="{start}" y="123" width="20" height="20" fill="{color}"/>')
        items.append(label(start+32, 141, name, color, 21, bold=True))
    for i in range(1, 9):
        x = 77 + (i-1)*109
        group = [r for r in rows if r['training']=='update' and r['case']=='single'
                 and int(r['latest']) == i]
        for f, dx, color in [(1,-26,TEAL),(2,2,RED)]:
            pct = mean(100*int(r['correct'])/int(r['total']) for r in group if int(r['factor']) == f)
            h = round(2*pct, 2)
            items.append(f'<rect x="{x+dx}" y="{396-h}" width="24" height="{h}" fill="{color}"/>')
            if f == 2:
                items.append(label(x, 177, f'{pct:.1f}%', RED, 19, 'middle', True))
        items.append(label(x, 429, str(i), align='middle'))
    items += [line(36,396,883,396), label(460,469,'Position in the eight-record history', align='middle')]
    write('cost.svg', title, 500, items)


if __name__ == '__main__':
    stress()
    tradeoff()
