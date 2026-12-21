"""Render UML conceptual class diagrams from domain_model.py using Pillow."""

import argparse
from collections import Counter
from dataclasses import dataclass
from heapq import heappop, heappush
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from domain_model import CLASSES, DIAGRAMS

ROOT = Path(__file__).resolve().parent
SCALE, STEP = 3, 8
WIDTH, ROW_STEP = 1200, 256
LINE, INK, HEADER = '#46505b', '#1b232a', '#eef1f4'
DIRECTION = {'N': (0, -1), 'E': (1, 0), 'S': (0, 1), 'W': (-1, 0)}


@dataclass(frozen=True)
class Box:
    left: int
    top: int
    right: int
    bottom: int

    def inflated(self, gap):
        return Box(self.left-gap, self.top-gap, self.right+gap, self.bottom+gap)

    def overlaps(self, other):
        return self.left < other.right and self.right > other.left and self.top < other.bottom and self.bottom > other.top

    def center(self):
        return (self.left+self.right)//2, (self.top+self.bottom)//2

    def coords(self):
        return self.left, self.top, self.right, self.bottom


def snapped(x):
    return round(x / STEP) * STEP


def expand(point, direction, distance):
    dx, dy = DIRECTION[direction]
    return point[0] + distance*dx, point[1] + distance*dy


def anchor(box, side, fraction):
    x = snapped(box.left + (box.right-box.left)*fraction)
    y = snapped(box.top + (box.bottom-box.top)*fraction)
    return {'N': (x, box.top), 'S': (x, box.bottom), 'E': (box.right, y), 'W': (box.left, y)}[side]


def grid_point(point):
    return point[0]//STEP, point[1]//STEP


def planar(point):
    return point[0]*STEP, point[1]*STEP


def search(start, target, blocked, taken, shape):
    """Route a shared orthogonal grid while preferring fewer bends and crossings."""
    size_x, size_y = shape
    if start in blocked or target in blocked:
        return None
    goal_x, goal_y = target
    order = list(DIRECTION.values())
    initial = (start[0], start[1], -1)
    pending = [(0, 0, initial)]
    cost = {initial: 0}
    prev = {}
    while pending:
        _, used, state = heappop(pending)
        if used != cost[state]:
            continue
        x, y, direction = state
        if (x, y) == target:
            path = [(x, y)]
            while state in prev:
                state = prev[state]
                path.append((state[0], state[1]))
            return used, path[::-1]
        for idx, (dx, dy) in enumerate(order):
            nx, ny = x+dx, y+dy
            if not (2 <= nx < size_x-2 and 2 <= ny < size_y-2) or (nx, ny) in blocked:
                continue
            extension = (nx, ny, idx)
            next_cost = used + 1 + 4*(direction not in (-1, idx)) + 13*taken.get((nx, ny), 0)
            if next_cost >= cost.get(extension, float('inf')):
                continue
            cost[extension] = next_cost
            prev[extension] = state
            distance = abs(nx-goal_x) + abs(ny-goal_y)
            heappush(pending, (next_cost+distance, next_cost, extension))
    return None


def simplify(points):
    if len(points) < 3:
        return points
    result = [points[0]]
    for p, m, n in zip(points, points[1:], points[2:]):
        if not (p[0] == m[0] == n[0] or p[1] == m[1] == n[1]):
            result.append(m)
    result.append(points[-1])
    return result


def directions(first, last):
    dx, dy = last[0]-first[0], last[1]-first[1]
    east, west = ('E', 'W') if dx >= 0 else ('W', 'E')
    south, north = ('S', 'N') if dy >= 0 else ('N', 'S')
    if abs(dy) < STEP:
        return [(east, west), ('N', 'N'), ('S', 'S'), (east, 'N'), (east, 'S')]
    if abs(dx) < STEP:
        return [(south, north), ('W', 'W'), ('E', 'E'), ('W', north), ('E', north)]
    return [(south, north), (east, west), (south, west), (east, north), (south, east)]


def route(edge, boxes, blocked, taken, ports, height):
    source, _, _, _, target, *_ = edge
    a, b = boxes[source], boxes[target]
    fractions = (.5, .33, .67, .19, .81)
    possibilities = []
    for order, (sa, sb) in enumerate(directions(a.center(), b.center())):
        ca = next((anchor(a, sa, f) for f in fractions if (source, anchor(a, sa, f)) not in ports), None)
        cb = next((anchor(b, sb, f) for f in fractions if (target, anchor(b, sb, f)) not in ports), None)
        if ca is None or cb is None:
            continue
        start, end = grid_point(expand(ca, sa, 24)), grid_point(expand(cb, sb, 24))
        found = search(start, end, blocked, taken, (WIDTH//STEP, height//STEP))
        if found:
            cost, track = found
            possibilities.append((cost+4*order, ca, cb, sa, sb, track))
    if not possibilities:
        raise ValueError(f'No route for {source} to {target}')
    _, ca, cb, sa, sb, track = min(possibilities, key=lambda item: item[0])
    ports.update(((source, ca), (target, cb)))
    taken.update(track)
    return simplify([ca, *(planar(p) for p in track), cb]), sa, sb


class Renderer:
    def __init__(self, figure, regular, bold):
        self.figure = figure
        self.fonts = {
            'title': ImageFont.truetype(bold, 27*SCALE),
            'attr': ImageFont.truetype(regular, 21*SCALE),
            'name': ImageFont.truetype(regular, 18*SCALE),
            'mult': ImageFont.truetype(regular, 17*SCALE),
        }
        self.height = snapped(32 + ROW_STEP*(len(figure['rows'])-1) + 186)
        self.image = Image.new('RGB', (WIDTH*SCALE, self.height*SCALE), 'white')
        self.draw = ImageDraw.Draw(self.image)
        self.boxes = self.arrange()
        self.labels = []
        self.collision_boxes = [b.inflated(4) for b in self.boxes.values()]

    def size(self, text, kind):
        font = self.fonts[kind]
        return max(round(font.getlength(line)/SCALE) for line in text.split('\n')), len(text.split('\n'))*(21 if kind == 'name' else 20)

    def arrange(self):
        result = {}
        for row, nodes in enumerate(self.figure['rows']):
            step = 376
            for col, identifier in enumerate(nodes):
                name, attrs = CLASSES[identifier]
                widest = max(self.size(name,'title')[0], *(self.size(v,'attr')[0] for v in attrs))
                width = max(232, snapped(widest+36))
                height = snapped(57 + 25*len(attrs))
                x = snapped(WIDTH/2 + (col - (len(nodes)-1)/2)*step)
                top = 32 + row*ROW_STEP
                left = snapped(x-width/2)
                result[identifier] = Box(left, top, left+width, top+height)
        return result

    def text(self, v, x, y, kind, align='lt', fill=INK):
        self.draw.text((x*SCALE,y*SCALE), v, fill=fill, font=self.fonts[kind], anchor=align)

    def label_box(self, text, mid_x, mid_y, kind):
        w, h = self.size(text, kind)
        left, top = round(mid_x-w/2)-3, round(mid_y-h/2)-2
        return Box(left,top,left+w+6,top+h+4)

    def clear(self, box):
        return (box.left >= 5 and box.top >= 5 and box.right < WIDTH-5 and box.bottom < self.height-4
                and not any(box.overlaps(other) for other in self.collision_boxes))

    def place(self, label, box, kind):
        self.labels.append((label, box, kind))
        self.collision_boxes.append(box)

    def multiplicity(self, label, anchor_point, side):
        dx, dy = DIRECTION[side]
        for distance in (19, 27, 34, 43, 52, 64):
            for shift in (15, -15, 24, -24, 34, -34, 44, -44):
                cx = anchor_point[0]+dx*distance-dy*shift
                cy = anchor_point[1]+dy*distance+dx*shift
                box = self.label_box(label,cx,cy,'mult')
                if self.clear(box):
                    self.place(label,box,'mult')
                    return
        raise ValueError(f'Multiplicity label {label} at {anchor_point} does not fit')

    def association(self, label, points):
        segments = sorted(zip(points, points[1:]), key=lambda s: -(abs(s[0][0]-s[1][0])+abs(s[0][1]-s[1][1])))
        for max_chars in (len(label), 5, 4, 3):
            text = '\n'.join(label[i:i+max_chars] for i in range(0,len(label),max_chars))
            width, height = self.size(text, 'name')
            for (x,y),(x2,y2) in segments:
                for frac in (.5,.36,.64,.24,.76,.12,.88):
                    loc_x,loc_y = x+(x2-x)*frac,y+(y2-y)*frac
                    for sign in (-1,1):
                        for gap in (7, 15, 26, 38, 50):
                            cx = loc_x if y == y2 else loc_x + sign*(width/2+gap)
                            cy = loc_y + sign*(height/2+gap) if y == y2 else loc_y
                            box = self.label_box(text,cx,cy,'name')
                            if self.clear(box):
                                self.place(text,box,'name')
                                return
        raise ValueError(f'Association label {label} does not fit')

    def draw_class(self, identifier, box):
        name, attrs = CLASSES[identifier]
        self.draw.rectangle(tuple(c*SCALE for c in box.coords()), fill='white', outline=LINE, width=2*SCALE)
        self.draw.rectangle((box.left*SCALE+2*SCALE,box.top*SCALE+2*SCALE,box.right*SCALE-2*SCALE,(box.top+42)*SCALE), fill=HEADER)
        self.draw.line((box.left*SCALE,(box.top+42)*SCALE,box.right*SCALE,(box.top+42)*SCALE),fill=LINE,width=2*SCALE)
        center, _ = box.center()
        self.draw.text((center*SCALE,(box.top+20)*SCALE),name,fill=INK,font=self.fonts['title'],anchor='mm')
        for i, attribute in enumerate(attrs):
            self.text(attribute, box.left+11, box.top+49+25*i, 'attr')

    def compose(self):
        blocked = set()
        for box in self.boxes.values():
            extended = box.inflated(10)
            blocked.update((x,y) for x in range(extended.left//STEP,extended.right//STEP+1)
                           for y in range(extended.top//STEP,extended.bottom//STEP+1))
        taken, ports, routed = Counter(), set(), []
        for edge in self.figure['edges']:
            points, start, end = route(edge,self.boxes,blocked,taken,ports,self.height)
            routed.append((edge,points,start,end))
            self.draw.line([(x*SCALE,y*SCALE) for x,y in points],fill=LINE,width=2*SCALE)
        for edge, points, start, end in routed:
            if len(edge) > 5 and edge[5] == 'composition':
                x,y = points[0]
                dx,dy = DIRECTION[start]
                diamond = [(x,y),(x+10*dx-6*dy,y+10*dy+6*dx),(x+20*dx,y+20*dy),(x+10*dx+6*dy,y+10*dy-6*dx)]
                self.draw.polygon([(x*SCALE,y*SCALE) for x,y in diamond],fill=LINE)
            self.multiplicity(edge[1],points[0],start)
            self.multiplicity(edge[3],points[-1],end)
        for edge, points, _, _ in routed:
            self.association(edge[2],points)
        for identifier, box in self.boxes.items():
            self.draw_class(identifier,box)
        for label,box,kind in self.labels:
            self.draw.rectangle(tuple(c*SCALE for c in box.coords()),fill='white')
            for i,line in enumerate(label.split('\n')):
                self.text(line,box.left+3,box.top+2+21*i,kind)
        return self.image


def main():
    default_fonts = Path('C:/Windows/Fonts')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--regular-font', default=str(default_fonts/'msyh.ttc'))
    parser.add_argument('--bold-font', default=str(default_fonts/'msyhbd.ttc'))
    parser.add_argument('--output', type=Path, default=ROOT/'domain_png')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for figure in DIAGRAMS:
        name = f'2-3{figure["id"]}.png'
        image = Renderer(figure, args.regular_font, args.bold_font).compose()
        image.save(args.output/name, dpi=(300,300), optimize=True)
        print(f'{name}  {len(figure["edges"])} associations  {image.size}')


if __name__ == '__main__':
    main()
