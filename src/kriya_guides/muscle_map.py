"""Mapas musculares vectoriales sobre la postura concreta de la ficha."""

from html import escape
from math import hypot

from PIL import Image, ImageChops, ImageOps
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Flowable, Paragraph

ROLE_COLORS = {
    "motor": "#e09895",
    "sinergista": "#edb27b",
    "estabilizador": "#91bad6",
    "elongación": "#9cc5a2",
}
ROLE_EDGES = {
    "motor": "#943c3e",
    "sinergista": "#a65b2b",
    "estabilizador": "#305d82",
    "elongación": "#3e7450",
}
RULE = HexColor("#c1d1c7")
INK = HexColor("#253a33")


def _illustration(path, muscles):
    with Image.open(path) as source:
        background = Image.new("RGBA", source.size, "white")
        background.alpha_composite(source.convert("RGBA"))
        gray = ImageOps.grayscale(background)
    foreground = ImageChops.invert(gray).point(lambda value: 255 if value > 32 else 0)
    left, top, right, bottom = foreground.getbbox() or (0, 0, *gray.size)
    for muscle in muscles:
        x, y = muscle["marca"]
        left, top, right, bottom = min(left, x), min(top, y), max(right, x), max(bottom, y)
    bounds = (left - 10, top - 10, right + 10, bottom + 10)
    # Pad the crop in white when a callout reaches the edge of the source image.
    crop = Image.new("L", (bounds[2] - bounds[0], bounds[3] - bounds[1]), 255)
    crop.paste(gray, (-bounds[0], -bounds[1]))
    muted = Image.blend(crop, Image.new("L", crop.size, 255), 0.24)
    return ImageReader(muted), bounds


def _muscle_path(canvas, start, end, thickness):
    ax, ay = start
    bx, by = end
    dx, dy = bx - ax, by - ay
    length = hypot(dx, dy)
    nx, ny = -dy / length * thickness * 0.65, dx / length * thickness * 0.65
    path = canvas.beginPath()
    path.moveTo(ax, ay)
    path.curveTo(ax + 0.21 * dx + nx, ay + 0.21 * dy + ny,
                 bx - 0.27 * dx + nx, by - 0.27 * dy + ny, bx, by)
    path.curveTo(bx - 0.27 * dx - nx, by - 0.27 * dy - ny,
                 ax + 0.21 * dx - nx, ay + 0.21 * dy - ny, ax, ay)
    path.close()
    return path


class MuscleMap(Flowable):
    """Una figura con uno o dos paneles de anatomía aplicada."""

    def __init__(self, data, library, width, style, *, picture_height=None, labels_below=False):
        super().__init__()
        self.width = width
        self.style = style
        self.caption = Paragraph(escape(data["pie"]), style["small"])
        self.caption_height = self.caption.wrap(width - 22, 200)[1]
        width_inside = width - 22
        count = len(data["paneles"])
        self.labels_below = labels_below
        self.panel_width = (width_inside - 16 * (count - 1)) / count
        self.picture_width = self.panel_width * (0.63 if count == 1 else 0.61)
        if self.labels_below:
            self.picture_width = self.panel_width
        self.picture_height = picture_height or (130 if count == 1 else 109)
        self.panels = []
        self.panel_content_height = self.picture_height
        label_width = (self.panel_width / 2 - 20 if self.labels_below
                       else self.panel_width - self.picture_width - 17)
        for panel in data["paneles"]:
            image, bounds = _illustration(library / panel["archivo_pose"], panel["musculos"])
            legend = []
            for muscle in panel["musculos"]:
                label = Paragraph(escape(muscle["musculo"]), style["map_label"])
                height = label.wrap(label_width, 200)[1]
                legend.append((label, height))
            if self.labels_below:
                content_height = self.picture_height + sum(
                    max(height for _, height in legend[i:i + 2]) + 4
                    for i in range(0, len(legend), 2)
                )
            else:
                content_height = sum(height + 4 for _, height in legend)
            self.panel_content_height = max(self.panel_content_height, content_height)
            self.panels.append((panel, image, bounds, legend))
        self.height = 43 + self.panel_content_height + self.caption_height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.55)
        canvas.roundRect(0, 1, self.width, self.height - 2, 5, stroke=1, fill=0)

        header_y = self.height - 15
        canvas.setFont(self.style["meta"].fontName, 8.2)
        canvas.setFillColor(INK)
        canvas.drawString(11, header_y, "Mapa muscular")
        self._role_key(canvas, header_y)

        for index, (panel, image, bounds, legend) in enumerate(self.panels):
            x = 11 + index * (self.panel_width + 16)
            if index:
                canvas.setStrokeColor(RULE)
                canvas.line(x - 8, self.caption_height + 12, x - 8, header_y - 10)
            self._draw_panel(canvas, panel, image, bounds, legend, x, header_y - 15)
        self.caption.drawOn(canvas, 11, 6)
        canvas.restoreState()

    def _role_key(self, canvas, y):
        font = self.style["map_label"].fontName
        canvas.setFont(font, 7.8)
        x = self.width - 11
        for role in reversed(ROLE_COLORS):
            label = role.capitalize()
            label_width = canvas.stringWidth(label, font, 7.8)
            x -= label_width
            canvas.setFillColor(INK)
            canvas.drawString(x, y, label)
            x -= 9
            canvas.setFillColor(HexColor(ROLE_COLORS[role]))
            canvas.setStrokeColor(HexColor(ROLE_EDGES[role]))
            canvas.roundRect(x, y, 6, 6, 1.1, stroke=1, fill=1)
            x -= 14

    def _draw_panel(self, canvas, panel, image, bounds, legend, x, top):
        canvas.setFillColor(INK)
        canvas.setFont(self.style["meta"].fontName, 8.5)
        canvas.drawString(x, top, panel["fase"])
        image_w, image_h = image.getSize()
        scale = min((self.picture_width - 14) / image_w, (self.picture_height - 12) / image_h)
        width, height = image_w * scale, image_h * scale
        left = x + (self.picture_width - width) / 2
        image_area = self.picture_height if self.labels_below else self.panel_content_height
        bottom = top - 8 - (image_area + height) / 2
        self.draw_picture(canvas, panel, image, bounds, left, bottom, scale)
        muscles = panel["musculos"]

        if self.labels_below:
            label_top = top - 8 - self.picture_height
            for i in range(0, len(legend), 2):
                row = legend[i:i + 2]
                for column, (paragraph, label_height) in enumerate(row):
                    index = i + column
                    label_x = x + 7 + column * self.panel_width / 2
                    self._marker(canvas, index + 1, muscles[index]["funcion"], label_x, label_top - 5)
                    paragraph.drawOn(canvas, label_x + 8, label_top - label_height)
                label_top -= max(height for _, height in row) + 4
        else:
            label_top = top - 10 - (self.panel_content_height - sum(h + 4 for _, h in legend)) / 2
            label_x = x + self.picture_width + 5
            for number, (muscle, (paragraph, label_height)) in enumerate(zip(muscles, legend), 1):
                self._marker(canvas, number, muscle["funcion"], label_x, label_top - 5)
                paragraph.drawOn(canvas, label_x + 8, label_top - label_height)
                label_top -= label_height + 4

    def draw_picture(self, canvas, panel, image, bounds, left, bottom, scale):
        image_w, image_h = image.getSize()
        width, height = image_w * scale, image_h * scale
        canvas.drawImage(image, left, bottom, width, height)

        def point(px, py):
            return left + (px - bounds[0]) * scale, bottom + (bounds[3] - py) * scale

        muscles = panel["musculos"]
        canvas.setLineCap(1)
        for muscle in muscles:
            role = muscle["funcion"]
            canvas.setFillColor(HexColor(ROLE_COLORS[role]))
            canvas.setStrokeColor(HexColor(ROLE_EDGES[role]))
            for ax, ay, bx, by, thickness in muscle["trazos"]:
                start, end = point(ax, ay), point(bx, by)
                outline = _muscle_path(canvas, start, end, thickness * scale)
                canvas.setLineWidth(0.45)
                projected = muscle.get("proyeccion", False)
                canvas.setDash(1.7, 1.3) if projected else canvas.setDash()
                canvas.setFillAlpha(0.68 if projected else 0.91)
                canvas.drawPath(outline, fill=1, stroke=1)
                if not projected and thickness * scale > 3:
                    self._draw_fibers(canvas, start, end, thickness * scale, outline)

        canvas.setDash()
        canvas.setFillAlpha(1)
        for number, muscle in enumerate(muscles, 1):
            role = muscle["funcion"]
            anchor_x, anchor_y = point(*muscle["marca"])
            ax, ay, bx, by, _ = muscle["trazos"][0]
            target_x, target_y = point((ax + bx) / 2, (ay + by) / 2)
            canvas.setStrokeColor(HexColor(ROLE_EDGES[role]))
            canvas.setLineWidth(0.52)
            canvas.line(target_x, target_y, anchor_x, anchor_y)
            self._marker(canvas, number, role, anchor_x, anchor_y)


    def _draw_fibers(self, canvas, start, end, thickness, outline):
        ax, ay = start
        dx, dy = end[0] - ax, end[1] - ay
        length = hypot(dx, dy)
        nx, ny = -dy / length * thickness, dx / length * thickness
        canvas.saveState()
        canvas.clipPath(outline, stroke=0, fill=0)
        canvas.setStrokeColor(white)
        canvas.setStrokeAlpha(0.5)
        canvas.setLineWidth(0.35)
        for offset in (-0.23, 0, 0.23):
            path = canvas.beginPath()
            path.moveTo(ax + 0.12 * dx, ay + 0.12 * dy)
            path.curveTo(ax + 0.3 * dx + nx * offset, ay + 0.3 * dy + ny * offset,
                         ax + 0.7 * dx + nx * offset, ay + 0.7 * dy + ny * offset,
                         ax + 0.88 * dx, ay + 0.88 * dy)
            canvas.drawPath(path, stroke=1, fill=0)
        canvas.restoreState()

    def _marker(self, canvas, number, role, x, y):
        canvas.setFillColor(white)
        canvas.setStrokeColor(HexColor(ROLE_EDGES[role]))
        canvas.setLineWidth(0.72)
        canvas.circle(x, y, 4.0, stroke=1, fill=1)
        canvas.setFillColor(INK)
        canvas.setFont(self.style["meta"].fontName, 6.4)
        canvas.drawCentredString(x, y - 2.2, str(number))
