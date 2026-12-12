"""Build the inline README diagrams with the standard library, from repo data."""
import csv
from fractions import Fraction
from math import cos, sin, pi, sqrt, log10
from pathlib import Path
from runpy import run_path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
with (ROOT / 'uniqueness/winners.csv').open() as src:
    rows = {int(r['n']): r for r in csv.DictReader(src)}
if list(rows) != list(range(2, 201)):
    raise ValueError('Run the uniqueness check first')
nightsky, muted, sea, coral, pale = '#102d3d', '#445e6b', '#006e68', '#ae4121', '#ccdce0'
bg = '#f6f9fa'
W = 840


def begin(title, description, height):
    global drawing
    drawing = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-labelledby="title desc">',
               f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
               f'<rect width="{W}" height="{height}" rx="18" fill="{bg}"/>',
               '<g font-family="Arial, Helvetica, sans-serif">']
    text(28, 43, title, 28, weight=700)


def end(name):
    (HERE / (name+'.svg')).write_text('\n'.join(drawing+['</g></svg>'])+'\n', encoding='utf-8')


def text(x, y, label, size=19, color=nightsky, anchor='start', weight=400):
    drawing.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(label))}</text>')


def line(x, y, u, v, color=pale, width=1.5):
    drawing.append(f'<path d="M{x:.2f} {y:.2f} L{u:.2f} {v:.2f}" stroke="{color}" stroke-width="{width}"/>')


def dot(x, y, r, color=sea, edge='none'):
    drawing.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{color}" stroke="{edge}" stroke-width="2"/>')


def chain(x1, x2, y, total, radius, color):
    line(x1, y, x2, y, color, 2.6)
    for i in range(total):
        dot(x1 + (x2-x1)*i/(total-1), y, radius, color)


def comet(y):
    chain(114, 550, y, 11, 6.5, sea)
    for x, side in [(114, -1), (550, 1)]:
        for j in range(-2, 3):
            angle = j*pi/4
            a, b = x+side*54*cos(angle), y+54*sin(angle)
            line(x, y, a, b, sea, 2.6)
            dot(a, b, 6.5)
        dot(x, y, 10, coral)


def shapes():
    if int(rows[21]['k']) != 5:
        raise ValueError('21-node result changed')
    # Use exact interval endpoints to verify rounding on the winning row.
    winner = Fraction(rows[21]['winner_upper'])
    runner_lower = Fraction(rows[21]['other_lower'])
    if f'{float(winner):.6f}' != f'{float(runner_lower/Fraction(rows[21]["ratio_upper"])):.6f}':
        raise ValueError('insufficient precision')
    path_gap = 2*(cos(pi/22) - cos(2*pi/22))
    begin('Same 21 dots. Three different gaps.', 'The double comet has two hubs with five leaves each. Its gap is about 1/44 of the path’s.', 460)
    text(28, 78, 'Each tree has 20 links. The smallest gap wins.', 20, muted)
    text(809, 78, 'GAP', 17, muted, 'end', 700)
    for i in range(20):
        t = i*pi/10
        x, y = 190+57*cos(t), 159+57*sin(t)
        line(190, 159, x, y, muted, 1.8)
        dot(x, y, 5, nightsky)
    dot(190, 159, 8, nightsky)
    text(290, 166, 'Star', 23, nightsky, weight=700)
    text(809, 166, f'{sqrt(20):.6f}', 25, nightsky, 'end', 700)
    line(28, 232, 812, 232)
    chain(49, 540, 273, 21, 5.6, nightsky)
    text(569, 280, 'Path', 21, nightsky, weight=700)
    text(809, 280, f'{path_gap:.6f}', 25, nightsky, 'end', 700)
    line(28, 312, 812, 312)
    comet(385)
    text(332, 361, 'Balanced double comet', 22, sea, 'middle', 700)
    text(332, 425, '11 on the path + 5 leaves per end', 18, muted, 'middle')
    text(809, 363, 'SMALLEST', 16, coral, 'end', 700)
    text(809, 397, f'{float(winner):.6f}', 26, sea, 'end', 700)
    end('shapes')


def modes():
    # A reflected 11-vertex path. Set the first hub to 1 for both modes.
    a,b,c,d,q = run_path(str(ROOT/'benchmark.py'))['intervals'](21,5)
    begin('Two patterns almost tie', 'Path coordinates of the first two adjacency eigenvectors of the 21-node winner, normalized at the left hub.', 354)
    text(28, 78, 'Both start at +1. One ends at +1 and the other at −1.', 20, muted)
    for col, (name, lam, sign, color) in enumerate([
            ('Same sign at both ends', (a+b)/(2*q), 1, sea),
            ('Opposite signs at the ends', (c+d)/(2*q), -1, coral)]):
        x0 = 56+col*413
        text(x0+155, 119, name, 21, color, 'middle', 700)
        vals = [1, lam-5/lam]
        for _ in range(4):
            vals.append(lam*vals[-1]-vals[-2])
        vals += [sign*v for v in vals[4::-1]]
        line(x0-9, 214, x0+319, 214, muted)
        for i, v in enumerate(vals):
            x, y = x0+31*i, 214-70*v
            line(x, 214, x, y, color, 3)
            dot(x,y,5.8 if i in (0,10) else 4.6,color)
        text(x0-10, 151, '+1', 16, muted, 'end')
        text(x0-10, 220, '0', 16, muted, 'end')
        text(x0-10, 289, '−1', 16, muted, 'end')
        text(x0+155, 285, f'Eigenvalue  {lam:.8f}', 18, nightsky, 'middle', 700)
    line(418, 106, 418, 300)
    text(420, 333, 'Each dot shows the value at one of the 11 path vertices. Leaves omitted.', 18, muted, 'middle')
    end('modes')


def chart(leaves):
    if leaves:
        title = 'How many leaves go on each end?'
        caption = 'Each step adds one leaf per hub, except the first jump from the path.'
        yticks = [(i,str(i)) for i in range(0,26,5)]
        span = 25
        values = {n:int(r['k']) for n,r in rows.items()}
        color = sea
    else:
        title = 'How small does the winning gap get?'
        caption = 'Moving down one gridline divides the gap by 10²⁰.'
        yticks = list(enumerate(['1','10⁻²⁰','10⁻⁴⁰','10⁻⁶⁰','10⁻⁸⁰','10⁻¹⁰⁰']))
        yticks = [(20*i, label) for i,label in yticks]
        span = 104
        # Upper endpoints suffice for plotting. The decisions use exact fractions.
        values = {n:-log10(float(Fraction(r['winner_upper']))) for n,r in rows.items() if n>=6}
        color = coral
    begin(title,caption,444)
    text(28, 77, caption, 19, muted)
    def X(n): return 90 + (n-2)*708/198
    def Y(v): return 363-245*v/span if leaves else 118+245*v/span
    for v, label in yticks:
        line(90,Y(v),798,Y(v))
        text(74,Y(v)+6,label,18,muted,'end')
    for n in [2 if leaves else 6, 40,80,120,160,200]:
        text(X(n),394,n,18,muted,'middle')
    text(444,428,'Number of vertices',19,nightsky,'middle',700)
    commands=[]
    for n, v in values.items():
        if not commands:
            commands.append(f'M{X(n):.2f} {Y(v):.2f}')
        elif leaves:
            if v!=values[n-1]:
                commands.append(f'H{X(n):.2f} V{Y(v):.2f}')
        else:
            commands.append(f'L{X(n):.2f} {Y(v):.2f}')
    drawing.append(f'<path d="{" ".join(commands)}" stroke="{color}" stroke-width="4" fill="none" stroke-linejoin="round"/>')
    labels = [(21,'21 → 5',10,-27,'start'), (100,'100 → 14',0,-31,'middle'),(179,'179 → 23',-8,52,'middle')] if leaves else [(60,'60 vertices',16,-21,'start'),(100,'100 vertices',22,-16,'start'),(200,'200 vertices',-5,-62,'end')]
    for n, label, dx, dy, align in labels:
        x,y=X(n),Y(values[n])
        dot(x,y,7,color,bg)
        text(x+dx,y+dy,label,19,nightsky,align,700)
    end('leaves' if leaves else 'gaps')


if __name__ == '__main__':
    shapes()
    modes()
    chart(True)
    chart(False)
