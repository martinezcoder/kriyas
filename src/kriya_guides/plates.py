"""Láminas de práctica en blanco y negro, con todas las fases de cada ejercicio."""

from io import BytesIO

from pypdf import PdfReader
from reportlab.lib.colors import black, HexColor
from reportlab.pdfgen.canvas import Canvas

from .compact import CARD_WIDTH, CARDS_PER_PAGE, GAP
from .model import blocks, read_json
from .rendering import A4, CONTENT_WIDTH, HEIGHT, MARGIN, figure_reader, image_in_box, labelled, para

TOP = HEIGHT - MARGIN - 65
CELL_HEIGHT = (TOP - 40 - GAP) / 2
PAD = 10


def load_plates(path, origin, catalog):
    cards = read_json(path)
    if not cards or cards[0].get("tipo") != "apertura" or cards[-1].get("tipo") != "cierre":
        raise ValueError(f"{path} necesita un recuadro de apertura y uno de cierre")
    all_numbers = [number for card in cards for number in card["origen"]]
    if all_numbers != sorted(origin):
        raise ValueError(f"{path} no conserva todos los recuadros de partida en orden")
    for card in cards:
        for field in ("titulo", "grupo", "tiempo", "figuras"):
            if not card.get(field):
                raise ValueError(f"{path}: falta {field} en el recuadro {card.get('origen')}")
        if any(figure[0] not in catalog for figure in card["figuras"]):
            raise ValueError(f"{path}: figura sin catalogar en «{card['titulo']}»")
        if not card.get("tipo") and not (card.get("instruccion") and card.get("respiracion")):
            raise ValueError(f"{path}: falta la pauta del alumnado en «{card['titulo']}»")
    return cards


def instructions(card, common):
    if key := card.get("tipo"):
        yield from common[key]
    for key, label in [
        ("instruccion", ""), ("respiracion", "Respiración"),
        ("final", "Al terminar"), ("variante", "Ajuste"),
    ]:
        if text := card.get(key):
            yield label, text


def _draw_card(canvas, card, number, x, top, common, catalog, images, style):
    bottom = top - CELL_HEIGHT
    width = CARD_WIDTH - 2 * PAD
    left = x + PAD
    canvas.setStrokeColor(HexColor("#222222"))
    canvas.setLineWidth(0.52)
    canvas.roundRect(x, bottom, CARD_WIDTH, CELL_HEIGHT, 5, stroke=1, fill=0)

    def line(value, font, y, gap=3):
        flow = para(value, font)
        height = flow.wrap(width, CELL_HEIGHT)[1]
        flow.drawOn(canvas, left, y - height)
        return y - height - gap

    y = line(f"{number:02d}   {card['grupo'].upper()}", style["plate_meta"], top - PAD)
    y = line(card["titulo"], style["plate_title"], y, 4)
    y = line(card["tiempo"], style["plate_time"], y, 3)
    if detail := card.get("repeticiones"):
        y = line(detail, style["plate_label"], y, 2)

    copy = list(instructions(card, common))
    for size in (9.0, 8.6, 8.2):
        font = style["plate_body"].clone("texto", fontSize=size, leading=size + 2.7)
        flows = [labelled(label, text, font) if label else para(text, font) for label, text in copy]
        heights = [flow.wrap(width, CELL_HEIGHT)[1] for flow in flows]
        art_height = min(136, y - bottom - 2 * PAD - sum(heights) - 5 * len(flows))
        if art_height >= 80:
            break
    else:
        raise ValueError(f"El recuadro {number:02d} «{card['titulo']}» desborda la lámina")

    figures = card["figuras"]
    label_height = 11 if any(label for _, label in figures) else 0
    columns = min(len(figures), 2 if len(figures) == 4 else 3)
    rows = (len(figures) + columns - 1) // columns
    slot_width, slot_height = width / columns, art_height / rows
    for index, (pose, label) in enumerate(figures):
        asset = catalog[pose]
        column, row = index % columns, index // columns
        image_in_box(canvas, images[pose], left + column * slot_width + 3, y - (row + 1) * slot_height + label_height,
                     slot_width - 6, slot_height - label_height - 4, asset.get("espejo", False))
        if label:
            canvas.setFillColor(black)
            canvas.setFont(style["plate_label"].fontName, 7.4)
            canvas.drawCentredString(left + (column + 0.5) * slot_width, y - (row + 1) * slot_height + 2, label)

    y -= art_height + 9
    for flow, height in zip(flows, heights):
        flow.drawOn(canvas, left, y - height)
        y -= height + 5
    return x, bottom, x + CARD_WIDTH, top


def render_plates(title, cards, common, catalog, library, style):
    buffer = BytesIO()
    canvas = Canvas(buffer, pagesize=A4, invariant=1, pageCompression=1)
    style = dict(style)
    for key, parent, size, leading in [
        ("plate_meta", "meta", 8.2, 10), ("plate_title", "meta", 12.5, 14),
        ("plate_time", "meta", 9.0, 11), ("plate_label", "small", 8.3, 10),
        ("plate_body", "body", 9.0, 11.7), ("plate_heading", "title", 23, 26),
    ]:
        style[key] = style[parent].clone(key, textColor=black, fontSize=size, leading=leading)
    poses = {pose for card in cards for pose, _ in card["figuras"]}
    line_files = {}
    for pose in sorted(poses):
        asset = catalog[pose]
        if asset.get("archivo_lamina"):
            line_files[pose] = library / asset["archivo_lamina"]
        elif asset.get("dibujo_lineal"):
            line_files[pose] = library / asset["archivo"]
    if missing := poses - line_files.keys():
        raise ValueError(f"Faltan dibujos de línea en «{title}»: {', '.join(sorted(missing))}")
    images = {pose: figure_reader(path, grayscale=True) for pose, path in line_files.items()}
    areas = {}
    for page, group in enumerate(blocks(cards, CARDS_PER_PAGE)):
        upper = HEIGHT - MARGIN
        canvas.setFillColor(black)
        canvas.setFont(style["plate_meta"].fontName, 8.2)
        canvas.drawString(MARGIN, upper - 8, f"SECUENCIA DE PRÁCTICA  /  LÁMINA {page + 1:02d}")
        heading = para(title, style["plate_heading"])
        h = heading.wrap(CONTENT_WIDTH, 50)[1]
        if h > 49:
            raise ValueError(f"Título demasiado largo en las láminas de «{title}»")
        heading.drawOn(canvas, MARGIN, upper - 17 - h)
        for cell, card in enumerate(group):
            row, col = divmod(cell, 2)
            number = page * CARDS_PER_PAGE + cell + 1
            rect = _draw_card(canvas, card, number, MARGIN + col * (CARD_WIDTH + GAP),
                              TOP - row * (CELL_HEIGHT + GAP), common, catalog, images, style)
            areas[number] = (page, rect)
        canvas.showPage()
    canvas.save()
    return PdfReader(buffer), areas
