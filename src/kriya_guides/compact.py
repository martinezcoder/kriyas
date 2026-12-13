"""Cuatro fichas por página con un mapa por postura."""

from dataclasses import dataclass
from html import escape
from io import BytesIO

from reportlab.lib.colors import HexColor, white
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Flowable, Paragraph

from .model import blocks
from .muscle_map import MuscleMap, ROLE_COLORS, ROLE_EDGES, _illustration
from .rendering import A4, CONTENT_WIDTH, HEIGHT, INK, MARGIN, RULE, SAGE, WIDTH, labelled, para

CARDS_PER_PAGE = 4
GAP = 10
PAD = 8
CARD_WIDTH = (CONTENT_WIDTH - GAP) / 2
CARD_HEIGHT = (HEIGHT - MARGIN - 36 - 54 - GAP) / 2


@dataclass
class Card:
    title: str
    numbers: list
    time: str
    text: list
    maps: list


def numbers_label(numbers):
    if len(numbers) == 1:
        return f"{numbers[0]:02d}"
    if list(range(numbers[0], numbers[-1] + 1)) == numbers:
        return f"{numbers[0]:02d}–{numbers[-1]:02d}"
    return ", ".join(f"{n:02d}" for n in numbers)


class CompactMap(MuscleMap):
    def __init__(self, maps, library, width, style):
        Flowable.__init__(self)
        self.width = width
        self.style = style
        self.panels = []
        self.rows = []
        panels = [panel for row in maps for panel in row["paneles"]]
        panels_per_row = 5
        for group in blocks(panels, panels_per_row):
            panel_width = width / len(group)
            side = len(group) < 3
            art_width = panel_width * (0.44 if side else 1)
            image_height = 54 if side else 35
            row = []
            for panel in group:
                image, bounds = _illustration(library / panel["archivo_pose"], panel["musculos"])
                phase = para(panel["fase"], style["map_phase"])
                _, phase_height = phase.wrap(panel_width - 5, 200)
                rows = []
                for i, muscle in enumerate(panel["musculos"], 1):
                    role = muscle["funcion"]
                    text = f'<font color="{ROLE_EDGES[role]}"><b>{i}</b></font> {escape(muscle["musculo"])}'
                    label = Paragraph(text, style["map_label"])
                    available = panel_width - art_width - 5 if side else panel_width - 5
                    _, label_height = label.wrap(available, 200)
                    rows.append((label, label_height))
                row.append((panel, image, bounds, phase, phase_height, rows))
            header = max(item[4] for item in row)
            legend = max(sum(height for _, height in item[5]) for item in row)
            content = max(image_height, legend) if side else image_height + legend
            self.rows.append((row, panel_width, art_width, image_height, header, content, side))
        self.height = sum(header + content + 4 for _, _, _, _, header, content, _ in self.rows) + 10

    def draw(self):
        canvas = self.canv
        y = self.height
        canvas.saveState()
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.45)
        canvas.line(0, y - 1, self.width, y - 1)
        canvas.setFillColor(SAGE)
        canvas.setFont(self.style["map_phase"].fontName, 6.7)
        canvas.drawString(0, y - 8, "Mapa muscular")
        projected = any(m.get("proyeccion") for row, *_ in self.rows
                        for panel, *_ in row for m in panel["musculos"])
        if projected:
            canvas.setFont(self.style["map_label"].fontName, 6.1)
            canvas.drawRightString(self.width, y - 8, "Discontinuo · músculo profundo u oculto")
        y -= 11
        for row, panel_width, art_width, band, header, content, side in self.rows:
            for index, (panel, image, bounds, phase, phase_height, labels) in enumerate(row):
                x = index * panel_width + 2
                phase.drawOn(canvas, x, y - phase_height)
                iw, ih = image.getSize()
                scale = min((art_width - 7) / iw, (band - 4) / ih)
                self.draw_picture(canvas, panel, image, bounds, x + (art_width - 4 - iw * scale) / 2,
                                  y - header - (band + ih * scale) / 2, scale)
                label_y = y - header - (3 if side else band)
                for label, h in labels:
                    label.drawOn(canvas, x + (art_width if side else 0), label_y - h)
                    label_y -= h
            y -= header + content + 4
        canvas.restoreState()

    def _marker(self, canvas, number, role, x, y):
        canvas.setFillColor(white)
        canvas.setStrokeColor(HexColor(ROLE_EDGES[role]))
        canvas.setLineWidth(0.45)
        canvas.circle(x, y, 2.45, fill=1, stroke=1)
        canvas.setFillColor(INK)
        canvas.setFont(self.style["map_phase"].fontName, 4.4)
        canvas.drawCentredString(x, y - 1.5, str(number))


def _fit(card, style, library):
    artwork = CompactMap(card.maps, library, CARD_WIDTH - 2 * PAD, style)
    for font_size in (7.5, 7.25, 7.0, 6.75, 6.5, 6.25):
        body = style["compact_body"].clone("ficha", fontSize=font_size, leading=font_size + 1.25)
        elements = [
            (para(f"{numbers_label(card.numbers)}  ·  {card.time}", style["compact_meta"]), 2),
            (para(card.title, style["compact_title"]), 3.5),
        ]
        for label, text in card.text:
            elements.append((labelled(label, text, body) if label else para(text, body), 1.8))
        elements.append((artwork, 0))
        measured = [(flow, flow.wrap(CARD_WIDTH - 2 * PAD, CARD_HEIGHT)[1], gap)
                    for flow, gap in elements]
        height = sum(height + gap for _, height, gap in measured)
        if height <= CARD_HEIGHT - 2 * PAD:
            return measured
    raise ValueError(f"La ficha «{card.title}» desborda la rejilla ({height:.1f} pt)")


def render_sheets(title, cards, style, library):
    buffer = BytesIO()
    canvas = Canvas(buffer, pagesize=A4, invariant=1, pageCompression=1)
    for page, group in enumerate(blocks(cards, CARDS_PER_PAGE), 1):
        top = HEIGHT - MARGIN
        canvas.setFillColor(SAGE)
        canvas.setFont(style["compact_meta"].fontName, 8)
        canvas.drawString(MARGIN, top - 7, f"{title.upper()}  /  FICHAS {page:02d}")
        canvas.setFillColor(INK)
        canvas.setFont(style["title"].fontName, 20)
        canvas.drawString(MARGIN, top - 30, "Posturas y ejercicios")
        x = MARGIN
        for role, fill in ROLE_COLORS.items():
            canvas.setFillColor(HexColor(fill))
            canvas.roundRect(x, top - 45, 7, 7, 1.5, fill=1, stroke=0)
            canvas.setFillColor(INK)
            font = style["compact_body"].fontName
            canvas.setFont(font, 7.1)
            label = {"motor": "Motor principal", "sinergista": "Sinergista",
                     "estabilizador": "Estabilizador", "elongación": "Elongación"}[role]
            canvas.drawString(x + 10, top - 44, label)
            x += canvas.stringWidth(label, font, 7.1) + 27
        for index, card in enumerate(group):
            row, col = divmod(index, 2)
            x = MARGIN + (CARD_WIDTH + GAP) * col
            y = top - 54 - (CARD_HEIGHT + GAP) * row
            canvas.setStrokeColor(RULE)
            canvas.setLineWidth(0.6)
            canvas.roundRect(x, y - CARD_HEIGHT, CARD_WIDTH, CARD_HEIGHT, 4, stroke=1, fill=0)
            for flow, height, spacing in _fit(card, style, library):
                y -= height
                flow.drawOn(canvas, x + PAD, y - PAD)
                y -= spacing
        canvas.showPage()
    canvas.save()
    return buffer.getvalue()
