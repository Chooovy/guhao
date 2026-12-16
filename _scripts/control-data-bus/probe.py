"""Figure 2. Use the same two panels for the wide and stacked charts."""

import json
import math
from pathlib import Path
import sys


from drawing import (
    begin, circ, emit, end, fg, g,
    grey, line, rect, reg, rich, seg, txt,
    white,
)

d = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))['fig1_probe']
A = d['panel_a_attention_linear_cka_with_h0']
B = d['panel_b_swiglu_ffn_h0_weight_pct']
(V, baseV, K, Q) = [A[s] for s in ('V_attnres_data_bus', 'V_std_single_stream', 'K_attnres_bridge', 'Q_attnres_control_bus')]
(up, gate) = [B['W_' + branch + '_free_symmetric_pct'] for branch in ('up', 'gate')]
if not (len(up) == len(gate) == 12 and all((len(s) == 3 for s in (V, Q, K, baseV)))):
    raise ValueError('Expected 12 layers and three depth bands')
count = sum((u > v for (u, v) in zip(up, gate)))
mobile = '--mobile' in sys.argv[2:]
(W, H) = (900, 1500) if mobile else (1800, 724)
begin(W, H)
cn = 'PingFangSC-Regular'
cnm = 'PingFangSC-Medium'
cnb = 'PingFangSC-Semibold'
kb = 'KaTeX_Main-Bold'
number_font = 'HelveticaNeue-Bold'
blue = '#2454C6'
sky = '#54B9E6'
cyan = '#149FD8'
darksky = '#087AA9'
slate = '#74899D'
t = 186
b = 594
h = b - t


def Y(v):
    return b - v * h


def zh(s, sz=30, c=grey, f=cn, ex=0):
    return seg(s, sz, c, f, 0, 0, ex)


def dash(x, y, u, v, c, w=2, dd=10, gap=9):
    length = math.hypot(u - x, v - y)
    n = max(1, round(length / (dd + gap)))
    p = length / (n * (dd + gap) - gap)
    for i in range(n):
        f = i * (dd + gap) * p / length
        z = f + dd * p / length
        line(x + (u - x) * f, y + (v - y) * f, x + (u - x) * z, y + (v - y) * z, c, w)


def title(x, name, what):
    rich(x, 56, [seg(name, 43, fg, kb, 0, 0, 20), zh(what, 39, fg, cnb)], 0)


def axes(x, e, pct=False):
    for i in range(5):
        val = i / 4
        y = Y(val)
        if i:
            dash(x, y, e, y, '#DFE4EB', 1.9, 8, 9)
        txt(x - 20, y + 10, '%d%%' % (val * 100) if pct else '%.2f' % val if i else '0', 27, grey, reg, 1)
    line(x, t, x, b, '#C6CFDA', 2)
    line(x, b, e, b, '#BAC6D4', 2)


def tag(x, y, v, c, what, extra=''):
    obj = ([zh(extra, 26, grey, cnm, 7)] if extra else []) + [seg(what, 33, c, kb, 0, 0, 13), seg('%.2f' % v, 30, c, number_font)]
    rich(x, y + 10, obj, 0)


g('attention')
title(18, 'Attention', '谁更像原始词向量？')
rich(19, 119, [seg('V', 34, blue, kb, 0, 0, 8), zh('的相似度在深层回升，', 31, fg, cn, 7), seg('Q', 34, darksky, kb, 0, 0, 8), zh('则持续下降。', 31, fg)], 0)
axes(103, 655)
xs = [153, 385, 617]
for (i, x) in enumerate(xs):
    txt(x, b + 49, ['浅层', '中层', '深层'][i], 31, fg, cnm)
    txt(x, b + 90, ['L0–L3', 'L4–L7', 'L8–L11'][i], 27, grey, reg)
for (i, vals) in enumerate([baseV, K, Q, V]):
    c = [slate, cyan, cyan, blue][i]
    for j in (0, 1):
        params = [xs[j], Y(vals[j]), xs[j + 1], Y(vals[j + 1]), c]
        if i in (0, 1):
            dash(*params, 4.6, 15 if not i else 3, 13)
        else:
            line(*params, 6.4)
for (i, vals) in enumerate([baseV, K, Q, V]):
    c = [slate, cyan, cyan, blue][i]
    for (j, x) in enumerate(xs):
        y = Y(vals[j])
        if i == 1:
            circ(x, y, 13 if j == 0 else 8.2, white, c, 3.7)
        elif i == 2:
            z = 7.5 if j == 0 else 9
            rect(x - z, y - z, 2 * z, 2 * z, 1, c, white, 2.3)
        else:
            circ(x, y, 10.8 if i == 3 else 9, c, white, 2.8)
txt(xs[0], Y(V[0]) - 24, '%.2f' % V[0], 29, blue, number_font)
line(xs[1] + 17, Y(V[1]) + 1, xs[1] + 59, Y(V[1]) + 1, '#839FDD', 2)
txt(xs[1] + 72, Y(V[1]) + 11, '%.2f' % V[1], 29, blue, number_font, 0)
tag(648, Y(V[-1]), V[-1], blue, 'V')
tag(648, Y(baseV[-1]) - 6, baseV[-1], grey, 'V', '标准模型')
tag(648, Y(K[-1]) + 8, K[-1], darksky, 'K')
tag(648, Y(Q[-1]), Q[-1], darksky, 'Q')
end()
g('swiglu', (-910, 776) if mobile else None)
title(925, 'SwiGLU', '谁给原始词向量分配了更多权重？')
rich(926, 119, [zh('12 层中有 ', 31, fg), seg(str(count), 31, fg, number_font), zh(' 层的', 31, fg)], 0)
rect(1192, 95, 24, 24, 3, blue)
rich(1228, 119, [seg('Up', 34, blue, kb, 0, 0, 10), zh('权重高于', 31, fg)], 0)
rect(1434, 95, 24, 24, 3, sky)
rich(1470, 119, [seg('Gate', 34, darksky, kb), zh('。', 31, fg)], 0)
(left, right) = (1027, 1783)
axes(left, right, True)
for (j, (u, v)) in enumerate(zip(up, gate)):
    x = left + (right - left) / 12 * (j + 0.5)
    for (x1, y, c) in [(x - 22, Y(u / 100), blue), (x + 2, Y(v / 100), sky)]:
        rect(x1, y, 20, b - y, 0, c)
    txt(x, b + 49, str(j), 28, fg, reg)
txt((left + right) / 2, b + 90, '层编号', 27, grey, cn)
end()
desc = f'允许各投影自行选择输入后，V 与原始词向量的相似度从浅层的 {V[0]:.2f} 降到中层的 {V[1]:.2f}，在深层回升到 {V[2]:.2f}。Q 从 {Q[0]:.2f} 降到 {Q[2]:.2f}。'
exceptions = [str(i) for (i, (u, v)) in enumerate(zip(up, gate)) if u <= v]
if exceptions:
    desc += '在 12 层中，除第 ' + ' 层和第 '.join(exceptions) + ' 层（从 0 编号）外，Up 分给原始词向量的权重都比 Gate 高。'
emit(W, H, '不同层如何使用原始词向量', desc)
