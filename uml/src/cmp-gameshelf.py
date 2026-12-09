#!/usr/bin/env python3
"""CMP-01 – диаграмма компонентов GameShelf в нотации примера задания ЛР6.

PlantUML не рисует порты на частях подсистемы и зависимость «полукруг → пунктир → кружок»,
поэтому диаграмма задаётся координатами (решение ADR-0008). Запуск: cmp-gameshelf.py out.svg
"""
import sys
from xml.sax.saxutils import escape

FONT = 'Times New Roman'
FS = 13            # размер шрифта, px
W, H = 1350, 610   # размер листа
out = []


def text(x, y, s, anchor='middle', bold=False, size=FS):
    out.append('<text x="%g" y="%g" font-family="%s" font-size="%d" text-anchor="%s"%s>%s</text>'
               % (x, y, FONT, size, anchor, ' font-weight="bold"' if bold else '', escape(s)))


def line(pts, dashed=False):
    out.append('<polyline points="%s" fill="none" stroke="black" stroke-width="1.2"%s/>'
               % (' '.join('%g,%g' % p for p in pts), ' stroke-dasharray="6,4"' if dashed else ''))


def rect(x, y, w, h, sw=1.2):
    out.append('<rect x="%g" y="%g" width="%g" height="%g" fill="white" stroke="black" stroke-width="%g"/>'
               % (x, y, w, h, sw))


def icon(x, y):
    """Значок компонента: прямоугольник с двумя «зубцами» слева."""
    rect(x + 4, y, 14, 12, 1)
    rect(x, y + 2, 8, 3, 1)
    rect(x, y + 7, 8, 3, 1)


def component(x, y, w, h, name):
    rect(x, y, w, h)
    icon(x + w - 34, y + 6)
    cy = y + h / 2
    text(x + w / 2, cy - 3, '«component»')
    text(x + w / 2, cy + 14, name, bold=True)


def port(x, y):
    rect(x - 5, y - 5, 10, 10, 1.2)


def ball(x, y):
    out.append('<circle cx="%g" cy="%g" r="7" fill="white" stroke="black" stroke-width="1.2"/>' % (x, y))


def socket(x, y, toward):
    """Полукруг радиуса 11 с центром (x, y), открыт в сторону toward (r, l, u, d)."""
    a = {'r': (0, -11, 0, 11, 0), 'l': (0, 11, 0, -11, 0), 'd': (-11, 0, 11, 0, 0), 'u': (11, 0, -11, 0, 0)}[toward]
    sx, sy, ex, ey, _ = a
    sweep = 0 if toward in 'rl' else 1
    out.append('<path d="M%g,%g A11,11 0 0,%d %g,%g" fill="none" stroke="black" stroke-width="1.2"/>'
               % (x + sx, y + sy, sweep, x + ex, y + ey))


def assembly(x, y, toward):
    """Сборочный соединитель: шар поставщика в гнезде потребителя; toward – куда смотрит поставщик."""
    # скрыть линию только в зазоре между полукругом и шаром (со стороны потребителя)
    gx, gy, gw, gh = {'r': (x - 11, y - 2, 4.5, 4), 'l': (x + 6.5, y - 2, 4.5, 4),
                      'd': (x - 2, y - 11, 4, 4.5), 'u': (x - 2, y + 6.5, 4, 4.5)}[toward]
    out.append('<rect x="%g" y="%g" width="%g" height="%g" fill="white" stroke="none"/>' % (gx, gy, gw, gh))
    socket(x, y, toward)
    ball(x, y)


def arrow_open(x, y, toward):
    d = {'r': ((-9, -5), (-9, 5)), 'l': ((9, -5), (9, 5))}[toward]
    line([(x + d[0][0], y + d[0][1]), (x, y), (x + d[1][0], y + d[1][1])])


# ---------------------------------------------------------------- подсистема
SX, SY, SW, SH = 20, 15, 1020, 565
rect(SX, SY, SW, SH, 1.5)
text(SX + SW / 2 - 40, SY + 22, '«subsystem»', anchor='end')
text(SX + SW / 2 - 36, SY + 22, 'GameShelf', anchor='start', bold=True)
icon(SX + SW - 30, SY + 10)
line([(SX, SY + 34), (SX + SW, SY + 34)])
text(SX + SW / 2, SY + 54, 'внутренняя структура')

# ---------------------------------------------------------------- компоненты
component(60, 290, 150, 56, 'UI (JavaFX)')       # порты справа: 303, 318, 333
component(330, 200, 150, 56, 'Timetracking')     # слева 228; справа 213, 243; сверху 405
component(330, 390, 150, 80, 'Library')          # слева 430; справа 405, 430, 455
component(630, 120, 150, 56, 'Platform')         # слева 148
component(630, 290, 150, 56, 'Progress')         # сверху и снизу 705; слева и справа 318
component(630, 480, 150, 56, 'Integration')      # слева и справа 508
component(860, 230, 130, 210, 'Storage')         # сверху 925; слева 318, 430; справа 318

# ---------------------------------------------------------------- соединения внутри
def conn(pts, gx, gy, toward, label, lx, ly, anchor='middle'):
    line(pts)
    assembly(gx, gy, toward)
    text(lx, ly, label, anchor=anchor)


conn([(210, 303), (262, 303), (262, 228), (330, 228)], 297, 228, 'r', 'ISessions', 297, 211)
conn([(210, 333), (262, 333), (262, 430), (330, 430)], 297, 430, 'r', 'ILibrary', 297, 458)
conn([(480, 213), (555, 213), (555, 148), (630, 148)], 594, 148, 'r', 'IProcesses', 594, 131)
conn([(480, 243), (705, 243), (705, 290)], 600, 243, 'r', 'IStatuses', 600, 226)
conn([(480, 405), (705, 405), (705, 346)], 600, 405, 'r', 'IStatuses', 600, 388)
conn([(210, 318), (630, 318)], 560, 318, 'r', 'IStatuses', 560, 301)
conn([(480, 455), (560, 455), (560, 508), (630, 508)], 597, 508, 'r', 'IMetadata', 597, 491)
conn([(405, 200), (405, 100), (925, 100), (925, 230)], 925, 160, 'd', 'IStorage', 943, 165, 'start')
conn([(780, 318), (860, 318)], 820, 318, 'r', 'IStorage', 820, 301)
conn([(480, 430), (860, 430)], 820, 430, 'r', 'IStorage', 820, 413)

# делегирующие соединители: порт модуля – порт подсистемы
line([(990, 318), (SX + SW, 318)])
line([(780, 508), (SX + SW, 508)])

for p in [(210, 303), (210, 318), (210, 333), (630, 318), (330, 228), (480, 213), (480, 243), (405, 200), (330, 430), (480, 405),
          (480, 430), (480, 455), (630, 148), (705, 290), (705, 346), (780, 318), (630, 508), (780, 508),
          (925, 230), (860, 318), (860, 430), (990, 318), (SX + SW, 318), (SX + SW, 508)]:
    port(*p)

# ---------------------------------------------------------------- внешние компоненты и зависимости
def dependency(y, x_from, name, iface, box_y):
    """Требуемый интерфейс (полукруг) GameShelf – пунктирная зависимость – предоставляемый (шар) внешнего."""
    socket(x_from + 11, y, 'r')
    line([(x_from + 11, y), (1148, y)], dashed=True)
    arrow_open(1150, y, 'r')
    ball(1157, y)
    line([(1164, y), (1190, y)])
    text(1157, y - 16, iface)
    component(1190, box_y, 150, 56, name)
    port(1190, y)


line([(SX + SW, 318), (1060, 318)])
dependency(318, 1060, 'SQLite', 'SQL', 290)
line([(SX + SW, 508), (1050, 508), (1050, 468), (1060, 468)])
line([(1050, 508), (1050, 558), (1060, 558)])
dependency(468, 1060, 'Steam Web API', 'Web API', 440)
dependency(558, 1060, 'RAWG API', 'Web API', 530)
port(SX + SW, 318)
port(SX + SW, 508)

svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%dpx" height="%dpx" viewBox="0 0 %d %d">'
       '<rect width="100%%" height="100%%" fill="white"/>%s</svg>' % (W, H, W, H, ''.join(out)))
open(sys.argv[1], 'w', encoding='utf-8').write(svg)
