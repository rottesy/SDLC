#!/usr/bin/env python3
"""Делает наконечники пунктирных стрелок (зависимость «manifest») открытыми, как в UML
и в примерах задания ЛР6: PlantUML в диаграммах развёртывания рисует их закрашенными.
Использование: open_arrows.py file.svg (файл переписывается на месте)."""
import re, sys

p = sys.argv[1]
s = open(p, encoding='utf-8').read()
pat = re.compile(r'<polygon fill="#000000" points="([^"]+)" style="stroke:#000000;stroke-width:([\d.]+);"/>'
                 r'(?=<path [^>]*stroke-dasharray)')


def repl(m):
    v = [float(x) for x in m.group(1).split(',')]
    pts = list(zip(v[0::2], v[1::2]))
    if len(pts) != 5:
        return m.group(0)
    tip, a, _, b, _ = pts
    return ('<polyline fill="none" points="%g,%g %g,%g %g,%g" style="stroke:#000000;stroke-width:%s;"/>'
            % (a[0], a[1], tip[0], tip[1], b[0], b[1], m.group(2)))


s, n = pat.subn(repl, s)
# em-space (U+2003) некоторые растеризаторы рисуют нулевой ширины – заменяем неразрывными пробелами
s = s.replace('&#8195;', '&#160;' * 3)
open(p, 'w', encoding='utf-8').write(s)
print('%s: открытых наконечников %d' % (p, n))
