"""Figure 1. Compare the shared residual stream with separate data and control buses."""

from drawing import (
    arrow, begin, bend, bold, cfill, circ, control, ct,
    cwire, data, dfill, dot, dt, emit, end, fg,
    g, gate, grey, line, m, path, plus, rect,
    regular, rich, rule, sbus, seg, sub, tri, txt,
    white,
)

TITLE = 'Standard Residuals and Harvard Residuals'
DESCRIPTION = (
    'Read from bottom to top. '
    'The standard model shares one input across projections. '
    'In the role-separated Harvard AttnRes schematic, V and Up read the data bus. '
    'Q, K and Gate have independent control reads. '
    'Each sublayer produces one update. '
    'Two learned channel-wise weights write that update back to the two buses. '
    'Only the control bus feeds the LM head in the illustrated variant.'
)


(W, H) = (1600, 1312)


def core(x, y, att, separate):
    w = 466 if not separate else 480
    rect(x - w / 2, y + 4, w, 145, 19, '#EBEFF4')
    rect(x - w / 2, y, w, 145, 19, white, '#CCD4DF', 2.25)
    txt(x, y + 69, 'Attention' if att else 'SwiGLU', 37.5, fg, bold, k=-0.1)


def proj(x, y, name, code):
    (f, c, bd) = {'d': (dfill, dt, '#AEC6FF'), 'c': (cfill, ct, '#8ED6F8'), 's': ('#F2F4F7', grey, '#CDD5E0')}[code]
    w = 116 if name in ('Q', 'K', 'V') else 142
    rect(x - w / 2, y, w, 58, 14, f, bd, 2.3)
    txt(x, y + (38.8 if name == 'Up' else 40), name, 33, c, bold, k=0.05)


def head(x, y, separate):
    rect(x - 99, y - 30, 198, 60, 15, cfill if separate else '#F1F3F6', control if separate else '#B7BEC9', 2.6)
    txt(x, y + 10, 'LM Head', 29, ct if separate else fg, bold, k=-0.12)


def emb(x, y):
    rect(x - 128, y - 30, 256, 60, 14, '#F6F7F9', '#D5DBE4', 2)
    rich(x, y + 10, [seg('Embedding ', 27.5, fg, bold, 0, -0.15, 3), m('h', 34), sub('0', fg, 22, 6)])


def top():
    begin(W, H)
    line(708, 36, 708, 1267, rule, 2)
    for (x, lab) in [(345, 'Standard Residuals'), (1140, 'Harvard Residuals')]:
        txt(x, 77, lab, 46, fg, bold, k=-0.32)
    line(42, 116, 665, 116, rule, 2)
    line(751, 116, 1558, 116, rule, 2)


def block(separate):
    x = 1140 if separate else 405
    left = 815 if separate else 136
    right = 1465
    w = 8.5
    bus = data if separate else sbus
    g('harvard-residuals' if separate else 'standard-residuals')
    y0 = 1237
    if separate:
        for (col, xx, sign) in [(data, left, -1), (control, right, 1)]:
            path([['M', x + sign * 128, y0], ['L', xx - sign * 23, y0], ['Q', xx, y0, xx, y0 - 23], ['L', xx, 192 if sign == -1 else 234]], col, w)
        line(left - 15, 192, left + 15, 192, data, 7)
        tri(right, 223, 'U', cwire, 18)
        rich(left + 35, 202, [seg('Data bus ', 28, dt, bold, 0, -0.05, 4), m('B', 32, dt), sub('D', dt, 20, 7)], 0)
        rich(right - 131, 202, [seg('Control bus ', 28, ct, bold, 0, -0.05, 4), m('B', 32, ct), sub('C', ct, 20, 7)], 1)
    else:
        path([['M', x - 128, y0], ['L', left + 23, y0], ['Q', left, y0, left, y0 - 23], ['L', left, 234]], bus, w)
        tri(left, 223, 'U', grey, 18)
        txt(left + 131, 202, 'Shared bus', 28, grey, bold, 0, -0.05)
    head(right if separate else left, 192, separate)
    emb(x, y0)
    for (att, y) in [(False, 393), (True, 839)]:
        for (side, co) in [(left, data), (right, control)] if separate else [(left, sbus)]:
            tri(side, y + 51, 'U', co, 24)
        g(('attention' if att else 'swiglu') + ('-separate' if separate else '-shared'))
        j = y - 84
        core(x, y, att, separate)
        if separate:
            line(x, y, x, j, fg, 3.7)
        rich(x + 18, j + 53, [m('u', 34)], 0)
        if separate:
            arrow(x, j, left + 20, j, data, 4, 15)
            arrow(x, j, right - 20, j, cwire, 4, 15)
            gate((left + x) / 2, j - 18, 'D')
            gate((x + right) / 2, j - 18, 'C')
            dot(x, j, fg)
            plus(left, j, data)
            plus(right, j, cwire)
        else:
            path([['M', x, y], ['L', x, j + 16], ['Q', x, j, x - 16, j], ['L', left + 28, j]], fg, 3.8)
            tri(left + 20, j, 'L', fg, 15)
            plus(left, j, grey)
        py = y + 116
        ry = py + 148
        ports = [('V', x - 150), ('Q', x), ('K', x + 150)] if att else [('Up', x - 122), ('Gate', x + 122)]
        if separate:
            for (k, (name, px)) in enumerate(ports):
                z = ry + (34 if att and name == 'Q' else 0)
                co = data if k == 0 else cwire
                xx = left if k == 0 else right
                bend(xx, z, px, py + 60, co, 3.7, 13)
                dot(xx, z, co)
                proj(px, py, name, 'd' if k == 0 else 'c')
                co = dt if k == 0 else ct
                rich(px + 19, py + 118, [m('R', 33, co, 0, 1.35), seg(name, 19.5, co, regular, 6, 0.12)], 0)
        else:
            bend(left, ry, ports[-1][1], py + 60, grey, 3.4, 13)
            dot(left, ry, grey)
            for (name, px) in ports[:-1]:
                arrow(px, ry, px, py + 60, grey, 3.4, 13)
                circ(px, ry, 5, grey)
            for (name, px) in ports:
                proj(px, py, name, 's')
            rich(left + 43, ry - 15, [m('x', 34, fg)])
        end()
    end()


if __name__ == '__main__':
    top()
    block(False)
    block(True)
    emit(W, H, TITLE, DESCRIPTION)
