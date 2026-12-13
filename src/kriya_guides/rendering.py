"""Maquetación A4 para impresión y enlaces en la edición digital."""

import html
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageChops
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, KeepTogether, PageBreak, PageTemplate, Paragraph, Spacer,
)

from .model import blocks
from .muscle_map import MuscleMap, ROLE_COLORS
from .validation import validate

MARGIN = 34.0
TOP = 34.0
BOTTOM = 48.0
WIDTH, HEIGHT = A4
CONTENT_WIDTH = WIDTH - 2 * MARGIN
CONTENT_HEIGHT = HEIGHT - TOP - BOTTOM
INK = HexColor("#253a33")
SAGE = HexColor("#406a55")
RULE = HexColor("#c1d1c7")


def styles(font_dir):
    sans, bold, serif = "Helvetica", "Helvetica-Bold", "Times-Roman"
    if font_dir:
        sans, bold, serif = "GuideSans", "GuideSansBold", "GuideSerif"
        for name, file in [
            (sans, "DejaVuSans.ttf"),
            (bold, "DejaVuSans-Bold.ttf"),
            (serif, "DejaVuSerif.ttf"),
        ]:
            pdfmetrics.registerFont(TTFont(name, str(font_dir / file)))
        pdfmetrics.registerFontFamily(sans, normal=sans, bold=bold, italic=sans, boldItalic=bold)

    def format_style(name, font, size, leading, color=INK, after=0):
        return ParagraphStyle(
            name, fontName=font, fontSize=size, leading=leading, textColor=color,
            spaceAfter=after, splitLongWords=False,
        )

    return {
        "eyebrow": format_style("eyebrow", bold, 8.5, 11, SAGE, 4),
        "title": format_style("title", serif, 29, 34, INK, 5),
        "subtitle": format_style("subtitle", sans, 10.1, 15, INK, 18),
        "section": format_style("section", bold, 13, 17, SAGE, 5),
        "intro": format_style("intro", sans, 10.4, 15.1, INK, 15),
        "body": format_style("body", sans, 9.6, 14.0, INK, 7.5),
        "meta": format_style("meta", bold, 8.1, 11, SAGE, 6),
        "small": format_style("small", sans, 8.5, 12, INK, 6),
        "map_label": format_style("map_label", sans, 8.4, 10.1),
        "card_label": format_style("card_label", bold, 7, 9, SAGE),
        "card_title": format_style("card_title", bold, 8.4, 10.5),
        "card_time": format_style("card_time", bold, 7.2, 9.4, SAGE),
        "card_body": format_style("card_body", sans, 7.15, 9.05),
    }


def para(text, style):
    return Paragraph(html.escape(text), style)


def labelled(label, text, style):
    return Paragraph(f"<b>{html.escape(label)}</b> &nbsp; {html.escape(text)}", style)


def heading(style, eyebrow, title, subtitle):
    return [para(eyebrow, style["eyebrow"]), para(title, style["title"]),
            para(subtitle, style["subtitle"])]


def figure_reader(path, *, grayscale=False):
    with Image.open(path) as source:
        image = Image.new("RGBA", source.size, "white")
        image.alpha_composite(source.convert("RGBA"))
        rgb = image.convert("RGB")
    difference = ImageChops.difference(rgb.convert("L"), Image.new("L", rgb.size, 255))
    if bounds := difference.point(lambda value: 255 if value > 22 else 0).getbbox():
        left, top, right, bottom = bounds
        pad = 7
        rgb = rgb.crop((max(0, left - pad), max(0, top - pad),
                        min(rgb.width, right + pad), min(rgb.height, bottom + pad)))
    return ImageReader(rgb.convert("L") if grayscale else rgb)


def image_in_box(canvas, image, x, y, width, height, mirror=False):
    image_width, image_height = image.getSize()
    scale = min(width / image_width, height / image_height)
    drawn_width, drawn_height = image_width * scale, image_height * scale
    left = x + (width - drawn_width) / 2
    bottom = y + (height - drawn_height) / 2
    canvas.saveState()
    if mirror:
        canvas.translate(left + drawn_width, bottom)
        canvas.scale(-1, 1)
        left = bottom = 0
    canvas.drawImage(image, left, bottom, drawn_width, drawn_height)
    canvas.restoreState()


class Plate(Flowable):
    """Una lámina fija de cinco filas y cuatro columnas."""

    def __init__(self, plate_number, entries, images, style):
        super().__init__()
        self.entries = entries
        self.images = images
        self.style = style
        self.plate_number = plate_number
        self.width = CONTENT_WIDTH
        self.height = 663

    def draw(self):
        canvas = self.canv
        gap, pad, cell_height = 5, 6, 126.5
        cell_width = (self.width - 3 * gap) / 4
        text_width = cell_width - 2 * pad
        for index, (number, exercise, tile, asset, letter) in enumerate(self.entries):
            row, col = divmod(index, 4)
            x = col * (cell_width + gap)
            top = self.height - row * (cell_height + gap)
            y = top - cell_height
            canvas.setStrokeColor(RULE)
            canvas.setLineWidth(0.5)
            canvas.roundRect(x, y, cell_width, cell_height, 4.5, stroke=1, fill=0)

            def line(text, key, upper):
                paragraph = para(text, self.style[key])
                _, height = paragraph.wrap(text_width, cell_height)
                paragraph.drawOn(canvas, x + pad, upper - height)
                return upper - height

            upper = line(f"{number:02d}   {exercise['grupo'].upper()}", "card_label", top - pad)
            phase = f" · {letter}" if len(exercise["laminas"]) > 1 else ""
            title_bottom = line(tile["titulo"] + phase, "card_title", upper - 1)
            content_start = y + 42
            available = title_bottom - content_start - 3
            if available < 29:
                raise ValueError(f"Título demasiado largo en el recuadro {number}")
            image_in_box(canvas, self.images[tile["pose"]], x + pad, content_start, text_width,
                         available, asset.get("espejo", False))

            duration = exercise["tiempo"]
            if len(exercise["laminas"]) > 1:
                first = number - "ABCD".index(letter)
                cycle = exercise.get("ciclo", True)
                if letter == "A":
                    duration += " / ciclo" if cycle else " en total"
                else:
                    duration = f"Mismo ciclo que {first:02d}" if cycle else f"Mismo bloque que {first:02d}"
            text_top = line(duration, "card_time", y + 41)
            used = line(f"{tile['instruccion']} {tile['respiracion']}", "card_body", text_top)
            if used < y + 0.6:
                raise ValueError(f"Texto demasiado largo para el recuadro {number}")

            canvas.linkRect("", f"ficha-{exercise['id']}", (x, y, x + cell_width, top),
                            relative=1, thickness=0)


class ExerciseAnchor(Flowable):
    def __init__(self, key, title, level=1):
        super().__init__()
        self.key = key
        self.title = title
        self.level = level

    def draw(self):
        self.canv.bookmarkHorizontalAbsolute(self.key, self.canv.absolutePosition(0, 0)[1])
        self.canv.addOutlineEntry(self.title, self.key, level=self.level)


class AnatomyFigure(Flowable):
    def __init__(self, image, data, style):
        super().__init__()
        self.image = image
        self.width = CONTENT_WIDTH
        self.figure_height = 135
        self.caption = para(data["pie"], style["small"])
        self.caption_height = self.caption.wrap(self.width - 20, 200)[1]
        self.legend = []
        for label in data["etiquetas"]:
            role = label["funcion"]
            paragraph = para(f"{role.capitalize()} · {label['musculo']}", style["small"])
            _, label_height = paragraph.wrap(self.width - 36, 200)
            self.legend.append((paragraph, label_height, HexColor(ROLE_COLORS[role])))
        self.height = self.figure_height + self.caption_height + 22 + sum(
            label_height + 3 for _, label_height, _ in self.legend
        )

    def draw(self):
        canvas = self.canv
        canvas.setStrokeColor(RULE)
        canvas.roundRect(0, 1, self.width, self.height - 2, 5, stroke=1, fill=0)
        image_in_box(canvas, self.image, 10, self.height - self.figure_height - 7,
                     self.width - 20, self.figure_height)
        y = self.height - self.figure_height - self.caption_height - 10
        self.caption.drawOn(canvas, 11, y)
        y -= 3
        for paragraph, label_height, color in self.legend:
            canvas.setFillColor(color)
            canvas.roundRect(11, y - 10, 9, 9, 1.5, stroke=0, fill=1)
            paragraph.drawOn(canvas, 26, y - label_height)
            y -= label_height + 3


def exercise_flow(exercise, numbers, directory, library, style):
    label = f"{numbers[0]:02d}" if len(numbers) == 1 else f"{numbers[0]:02d}–{numbers[-1]:02d}"
    anatomy = exercise["anatomia"]
    flow = [
        ExerciseAnchor(f"ficha-{exercise['id']}", f"{label}  {exercise['titulo']}"),
        para(exercise["titulo"], style["section"]),
        para(f"{exercise['grupo'].upper()}  ·  ILUSTRACIONES {label}  ·  {exercise['tiempo']}",
             style["meta"]),
        para(exercise["practica"], style["body"]),
        *([labelled("Variantes", exercise["variantes"], style["body"])]
          if exercise.get("variantes") else []),
        labelled("Enfoque energético", exercise["energia"], style["body"]),
        para("ENFOQUE ANATÓMICO", style["meta"]),
        labelled("Articulaciones", anatomy["articulaciones"], style["body"]),
    ]
    for phase in anatomy["fases"]:
        text = (f"Motores · {phase['motores']}  Sinergistas · {phase['sinergistas']}  "
                f"Contracción · {phase['contraccion']}")
        flow.append(labelled(phase["nombre"], text, style["body"]))
    for key, title in [
        ("estabilizadores", "Estabilizadores"), ("elongacion", "Elongación"),
        ("respiracion", "Coordinación respiratoria"), ("ajustes", "Compensación y ajuste"),
    ]:
        flow.append(labelled(title, anatomy[key], style["body"]))
    flow.append(labelled("En clase", f"«{anatomy['consigna']}»", style["body"]))
    if evidence := anatomy.get("evidencia"):
        flow.append(labelled("Evidencia", evidence, style["small"]))
    for figure in exercise.get("figuras_anatomicas", []):
        if "paneles" in figure:
            artwork = MuscleMap(figure, library, CONTENT_WIDTH, style)
        else:
            artwork = AnatomyFigure(figure_reader(directory / figure["archivo"]), figure, style)
        flow.extend([Spacer(1, 6), artwork])
    flow.append(Spacer(1, 13))
    return flow


def render(guide, references, illustrations, directory: Path, library: Path, output: Path, fonts):
    bundled_fonts = library.parent / "fonts"
    style = styles(fonts or (bundled_fonts if bundled_fonts.is_dir() else None))
    images = {
        tile["pose"]: figure_reader(library / asset["archivo"])
        for _, _, tile, asset, _ in {item[2]["pose"]: item for item in illustrations}.values()
    }
    story = heading(style, "KUNDALINI YOGA / GUÍA DE PRÁCTICA",
                    guide["titulo"], guide["subtitulo"])
    for section in guide["introduccion"]:
        story.extend([para(section["titulo"], style["section"]),
                      para(section["texto"], style["intro"])])
    story.append(PageBreak())
    for plate_number, entries in enumerate(blocks(illustrations), 1):
        story.extend(heading(style, f"KUNDALINI YOGA / LÁMINA {plate_number:02d}",
                             guide["titulo"], guide["pie_laminas"]))
        story.extend([Plate(plate_number, entries, images, style), PageBreak()])

    story.append(ExerciseAnchor("fichas", "Fichas explicativas", level=0))
    story.extend(heading(style, "KUNDALINI YOGA / FICHAS", "Posturas y ejercicios",
                         guide["nota_anatomia"]))
    numbers_by_exercise = defaultdict(list)
    for number, exercise, *_ in illustrations:
        numbers_by_exercise[exercise["id"]].append(number)
    for exercise in guide["ejercicios"]:
        story.append(KeepTogether(exercise_flow(exercise, numbers_by_exercise[exercise["id"]],
                                               directory, library, style)))
    story.append(PageBreak())
    story.extend(heading(style, "KUNDALINI YOGA / REFERENCIAS", "Referencias",
                         "Tradición, anatomía y evidencia"))
    for number, reference in enumerate(references, 1):
        story.append(Paragraph(
            f'<b>{number}. {html.escape(reference["titulo"])}</b> {html.escape(reference["nota"])} '
            f'<link href="{html.escape(reference["url"], quote=True)}" '
            'color="#406a55"><u>Consultar fuente</u></link>', style["body"],
        ))

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent, prefix=".kriya-") as temp:
        staged = Path(temp) / output.name
        document = BaseDocTemplate(str(staged), pagesize=A4, title=guide["titulo"],
                                   author="Guías de kriya Kundalini", allowSplitting=1)
        frame = Frame(MARGIN, BOTTOM, CONTENT_WIDTH, CONTENT_HEIGHT,
                      leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

        def footer(canvas, doc):
            canvas.setStrokeColor(RULE)
            canvas.setFillColor(white)
            canvas.setLineWidth(0.5)
            canvas.line(MARGIN, 34, WIDTH - MARGIN, 34)
            canvas.setFillColor(INK)
            canvas.setFont(style["small"].fontName, 7.2)
            canvas.drawString(MARGIN, 22, f"{guide['titulo']} · Guías de kriya Kundalini")
            canvas.setFont(style["meta"].fontName, 8.1)
            canvas.drawRightString(WIDTH - MARGIN, 22, f"{doc.page:02d}")

        document.addPageTemplates(PageTemplate("A4", [frame], onPage=footer))
        document.build(story)
        pages = validate(staged, len(illustrations), guide["ejercicios"], len(references))
        staged.replace(output)
    return pages
