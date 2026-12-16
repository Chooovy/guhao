"""Figure 4. Both outputs from t-1 connect only to the control bus at t."""

import math

from drawing import (
    arrow, begin, bend, bold, cfill, circ, control,
    ct, cwire, data, dfill, dot, dt,
    emit, end, fg, g, gate, line, m,
    path, plus, rect, regular, rich, rm, rule, seg,
    sub, tri, txt, white,
)

TITLE = 'Harvard Residuals with Latent Feedback'
DESCRIPTION = (
    'The left token t−1 has collapsed blocks. '
    'Both of its output streams feed only the control bus of token t, with no direct injection into the data bus. '
    'Read upward from each embedding. '
    'At t, Q, K and Gate read control, V and Up read data. '
    'Each sublayer writes to both streams.'
)


def label(x, y, s, size=30, c=fg, k=-0.12):
    txt(x, y, s, size, c, bold, 0.5, k)


def dashed(x, y, u, v, col=fg):
    d = math.hypot(u - x, v - y)
    n = max(1, round(d / 23))
    (dx, dy) = ((u - x) / d, (v - y) / d)
    span = d / (n - 0.42)
    for i in range(n):
        s = i * span
        e = s + span * 0.58
        line(x + s * dx, y + s * dy, x + e * dx, y + e * dy, col, 4.5)


def bb(k, prev=False):
    col = dt if k == 'D' else ct
    return [m('B', 33, col), sub(k, col, 21, 7, 3)] + ([rm('(', 32, col), m('t', 33, col), rm(' − 1)', 32, col)] if prev else [])


def chip(px, y, name, dataPort):
    w = 118 if len(name) == 1 else 148
    (fill, col, bor) = (dfill, dt, '#AEC6FF') if dataPort else (cfill, ct, '#8ED6F8')
    rect(px - w / 2, y - 29, w, 58, 14, fill, bor, 2.3)
    label(px, y + (9 if name == 'Up' else 11), name, 33, col, 0.05)


(W, H) = (1720, 1312)
(pD, pC) = (77, 481)
px = (pD + pC) / 2
(cl, dr) = (943, 1628)
cx = (cl + dr) / 2
y0 = 1235


def title(mx, prev):
    rich(mx, 76, [seg('Token ', 46, fg, bold, 0, -0.32), m('t', 51)] + ([rm(' − 1', 46)] if prev else []))


def heading():
    title(392, True)
    title(cx, False)
    line(40, 115, 769, 115, rule, 2)
    line(850, 115, 1680, 115, rule, 2)


def embedding(mx, prev):
    rect(mx - 152, y0 - 30, 304, 60, 14, '#F6F7F9', '#D5DBE4', 2)
    rich(mx, y0 + 10, [seg('Embedding ', 27.5, fg, bold, 0, -0.15, 3), m('h', 34), sub('0', fg, 22, 6, 3), rm('(', 30), m('t', 31)] + ([rm(' − 1', 30)] if prev else []) + [rm(')', 30)])


def uplink(mx, xx, col, y, side):
    path([['M', mx + side * 152, y0], ['L', xx - side * 23, y0], ['Q', xx, y0, xx, y0 - 23], ['L', xx, y]], col, 8.5)


def previous():
    g('previous-token')
    uplink(px, pD, data, 241, -1)
    uplink(px, pC, control, 347, 1)
    embedding(px, True)
    for (x, c) in [(pD, data), (pC, control)]:
        tri(x, 1137, 'U', c, 24)
        tri(x, 403, 'U', c, 24)
    for (j, y) in enumerate([459, 650, 959]):
        rect(px - 248, y + 4, 496, 107, 18, '#EBEFF4')
        rect(px - 248, y, 496, 107, 18, white, '#C9D4E0', 2.3)
        rich(px, y + 65, [seg('Block ', 34, fg, bold)] + [[m('L', 37)], [m('L', 37), rm(' − 1', 35)], [rm('1', 35)]][j])
    for v in [830, 859, 888]:
        circ(px, v, 5.6, '#8493A9')
    end()


def current():
    g('current-token')
    uplink(cx, cl, control, 234, -1)
    uplink(cx, dr, data, 192, 1)
    tri(cl, 223, 'U', cwire, 18)
    line(dr - 15, 192, dr + 15, 192, data, 7)
    rect(cl - 99, 162, 198, 60, 15, cfill, control, 2.6)
    label(cl, 202, 'LM Head', 29, ct)
    rich(cl + 126, 202, [seg('Control bus ', 28, ct, bold, 0, -0.05, 4)] + bb('C'), 0)
    rich(dr - 36, 202, [seg('Data bus ', 28, dt, bold, 0, -0.05, 4)] + bb('D'), 1)
    embedding(cx, False)
    for (y, att) in [(366, False), (757, True)]:
        g('attention' if att else 'swiglu')
        j = y - 74
        for (xx, c) in [(cl, control), (dr, data)]:
            tri(xx, y + 52, 'U', c, 24)
        rect(cx - 248, y + 4, 496, 145, 19, '#EBEFF4')
        rect(cx - 248, y, 496, 145, 19, white, '#CCD4DF', 2.25)
        label(cx, y + 69, 'Attention' if att else 'SwiGLU', 37.5, fg, -0.1)
        line(cx, y, cx, j, fg, 3.7)
        rich(cx + 18, j + 47, [m('u', 34)], 0)
        arrow(cx, j, cl + 20, j, cwire, 4, 15)
        arrow(cx, j, dr - 20, j, data, 4, 15)
        gate((cx + cl) / 2, j - 16, 'C')
        gate((dr + cx) / 2, j - 16, 'D')
        dot(cx, j, fg)
        plus(cl, j, cwire)
        plus(dr, j, data)
        ports = [(cx - 160, 'Q'), (cx, 'K'), (cx + 160, 'V')] if att else [(cx - 122, 'Gate'), (cx + 122, 'Up')]
        for (pos, name) in ports:
            d = name in ['V', 'Up']
            py = y + 145
            ry = py + 109 + (34 if name == 'K' else 0)
            (rail, col) = (dr, data) if d else (cl, cwire)
            chip(pos, py, name, d)
            bend(rail, ry, pos, py + 31, col, 3.7, 13)
            dot(rail, ry, col)
            rich(pos + 17, py + 80, [m('R', 33, dt if d else ct, 0, 1.35), seg(name, 19.5, dt if d else ct, regular, 6, 0.12)], 0)
        end()
    end()


def feedback():
    g('cross-step-feedback')
    for (k, x, top, mx, yy, clr) in [('D', pD, 211, 761, 1101, data), ('C', pC, 317, 672, 1158, cwire)]:
        path([['M', x, top + 30], ['Q', x, top, x + 30, top], ['L', mx - 30, top], ['Q', mx, top, mx, top + 30]], data if k == 'D' else control, 8.5)
        tri(mx, top + 51, 'D', data if k == 'D' else control, 23)
        dashed(mx, top + 64, mx, 622, clr)
        dashed(mx, 728, mx, yy - 28, clr)
        path([['M', mx, yy - 28], ['Q', mx, yy, mx + 28, yy]], clr, 4.5)
        dashed(mx + 38, yy, cl - 25, yy, clr)
        tri(cl - 5, yy, 'R', clr, 19)
        circ(cl, yy, 7.3, cwire)
        rich((x + mx) / 2, top - 20, bb(k, True))
    label(716, 666, 'Latent', 29, fg)
    label(716, 702, 'feedback', 29, fg)
    end()


if __name__ == '__main__':
    begin(W, H)
    heading()
    previous()
    current()
    feedback()
    emit(W, H, TITLE, DESCRIPTION)
