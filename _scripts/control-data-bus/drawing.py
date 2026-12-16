"""Shared vector commands. Coordinates start at the top left. Text uses baseline y."""

import json
import math
commands = []
fg = '#202632'
grey = '#596577'
sbus = '#858F9D'
rule = '#D9DFE7'
white = '#FFFFFF'
data = '#2454C6'
dt = '#1844B2'
control = '#53B8EA'
ct = '#0876A7'
cwire = '#209FD8'
dfill = '#E9EFFF'
cfill = '#E5F6FF'
reg = 'HelveticaNeue'
bold = 'KaTeX_Main-Bold'
regular = 'KaTeX_Main-Regular'
mathf = 'STIXGeneral-Italic'
rom = 'STIXGeneral-Regular'


def begin(width, height):
    commands.clear()
    rect(0, 0, width, height, 0)


def emit(width, height, title, description):
    print(json.dumps(dict(width=width, height=height, title=title, description=description, commands=commands)))


def g(name, offset=None):
    commands.append(['g', name, offset])


def end():
    commands.append(['end'])


def rect(x, y, w, h, r, fill=white, stroke='none', stroke_width=0):
    commands.append(['r', x, y, w, h, r, fill, stroke, stroke_width])


def circ(x, y, r, fill=white, stroke='none', stroke_width=0):
    commands.append(['o', x - r, y - r, 2 * r, 2 * r, 0, fill, stroke, stroke_width])


def path(p, c=fg, w=3, fill='none'):
    commands.append(['p', p, fill, c, w])


def line(x, y, u, v, c=fg, w=3):
    path([['M', x, y], ['L', u, v]], c, w)


def tri(x, y, di, c=fg, r=12):
    (dx, dy) = {'R': (1, 0), 'L': (-1, 0), 'U': (0, -1), 'D': (0, 1)}[di]
    path([['M', x, y], ['L', x - dx * r + dy * r * 0.54, y - dy * r - dx * r * 0.54], ['L', x - dx * r - dy * r * 0.54, y - dy * r + dx * r * 0.54], ['Z']], 'none', 0, c)


def seg(t, s=28, c=fg, font=reg, dy=0, k=0, extra=0):
    return [t, font, s, c, dy, k, extra]


def rich(x, y, ls, align=0.5):
    commands.append(['t', x, y, align, ls])


def txt(x, y, t, s=28, c=fg, font=reg, align=0.5, k=0):
    rich(x, y, [seg(t, s, c, font, 0, k)], align)


def m(t, s=34, c=fg, dy=0, ex=0):
    return seg(t, s, c, mathf, dy, 0, ex)


def rm(t, s=34, c=fg, dy=0, ex=0):
    return seg(t, s, c, rom, dy, 0, ex)


def sub(t, c=fg, s=22, dy=8, ex=0, it=False):
    return seg(t, s, c, mathf if it else rom, dy, 0, ex)


def arrow(x, y, u, v, c=fg, w=3.5, r=13):
    d = 'U' if v < y else 'D' if v > y else 'L' if u < x else 'R'
    length = math.dist((x, y), (u, v))
    line(x, y, u - (u - x) / length * r * 0.56, v - (v - y) / length * r * 0.56, c, w)
    tri(u, v, d, c, r)


def bend(x, y, u, v, c=fg, w=3.5, r=13):
    d = 1 if u > x else -1
    path([['M', x, y], ['L', u - d * r, y], ['Q', u, y, u, y - r], ['L', u, v + 8]], c, w)
    tri(u, v, 'U', c, 13)


def plus(x, y, c):
    circ(x, y, 19, white, c, 4)
    line(x - 8, y, x + 8, y, c, 3.7)
    line(x, y - 8, x, y + 8, c, 3.7)


def dot(x, y, c):
    circ(x, y, 7.5, c)


def gate(x, y, k):
    clr = dt if k == 'D' else ct
    rich(x, y, [m('w', 35, clr), sub(k, clr, 22, 8), rm(' ⊙ ', 30, clr), m('u', 35, fg)])
