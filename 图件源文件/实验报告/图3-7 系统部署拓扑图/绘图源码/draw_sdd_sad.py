"""Reproduce report figures 3-6 and 3-7 from their design labels and geometry."""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from deployment_topology import draw_deployment
from ui_workbench import draw_ui

SCALE = 3
WHITE = '#ffffff'
INK = '#172533'
LINE = '#5c7085'
BORDER = '#b8c6d6'


class Canvas:
    def __init__(self, width, height, regular, bold):
        self.image = Image.new('RGB', (width*SCALE, height*SCALE), WHITE)
        self.draw = ImageDraw.Draw(self.image)
        self.font_files = (regular, bold)
        self.fonts = {}

    def font(self, size, bold=False):
        key = (size, bold)
        if key not in self.fonts:
            self.fonts[key] = ImageFont.truetype(self.font_files[int(bold)], size*SCALE)
        return self.fonts[key]

    def text(self, text, at, size=22, fill=INK, bold=False, anchor='lt', max_width=None):
        f = self.font(size, bold)
        if max_width is not None:
            while f.getlength(text) > max_width*SCALE and size > 15:
                size -= 1
                f = self.font(size, bold)
            if f.getlength(text) > max_width*SCALE:
                raise ValueError(f'Text does not fit: {text}')
        self.draw.text(tuple(i*SCALE for i in at), text, font=f, fill=fill, anchor=anchor)

    def rect(self, bounds, fill=WHITE, outline=BORDER, width=2, radius=0):
        box = tuple(v*SCALE for v in bounds)
        if radius:
            self.draw.rounded_rectangle(box, radius=radius*SCALE, fill=fill, outline=outline, width=width*SCALE)
        else:
            self.draw.rectangle(box, fill=fill, outline=outline, width=width*SCALE)

    def path(self, points, fill=LINE, width=2):
        self.draw.line([(x*SCALE,y*SCALE) for x, y in points], fill=fill, width=width*SCALE)

    def polygon(self, points, fill):
        self.draw.polygon([(x*SCALE,y*SCALE) for x, y in points], fill=fill)

    def ellipse(self, bounds, fill, outline=None, width=1):
        self.draw.ellipse(tuple(v*SCALE for v in bounds), fill=fill, outline=outline, width=width*SCALE)

    def device(self, bounds, background=WHITE, depth=13):
        x, y, right, bottom = bounds
        top = [(x,y),(x+depth,y-depth),(right+depth,y-depth),(right,y)]
        side = [(right,y),(right+depth,y-depth),(right+depth,bottom-depth),(right,bottom)]
        self.polygon(top, '#e7eef6')
        self.polygon(side, '#d7e3ef')
        self.path([*top,top[0]], width=2)
        self.path([*side,side[0]], width=2)
        self.rect(bounds, fill=background, outline=LINE)

    def save(self, path):
        self.image.save(path, format='PNG', dpi=(300,300), optimize=True)


def main():
    root = Path(__file__).resolve().parent
    fonts = Path('C:/Windows/Fonts')
    opts = argparse.ArgumentParser(description=__doc__)
    opts.add_argument('--regular-font', default=str(fonts/'msyh.ttc'))
    opts.add_argument('--bold-font', default=str(fonts/'msyhbd.ttc'))
    opts.add_argument('--output', type=Path, default=root/'figures')
    args = opts.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    ui = Canvas(1320, 720, args.regular_font, args.bold_font)
    draw_ui(ui)
    ui.save(args.output/'figure-3-6.png')
    deployment = Canvas(1320, 855, args.regular_font, args.bold_font)
    draw_deployment(deployment)
    deployment.save(args.output/'figure-3-7.png')
    print('Rendered figure 3-6 and figure 3-7')


if __name__ == '__main__':
    main()
