"""Añade fichas anatómicas a la edición de referencia y conserva sus primeras tres páginas."""

import argparse
import json
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from kriya_guides.muscle_map import MuscleMap, ROLE_COLORS
from kriya_guides.rendering import (
    A4, CONTENT_WIDTH, HEIGHT, INK, MARGIN, RULE, SAGE, WIDTH, labelled, para, styles,
)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LIBRARY = ROOT / "assets" / "poses"
SOURCE = ROOT / "references" / "Equilibrio_de_la_pelvis_Guia_A4.pdf"
OUTPUT = HERE / "fuentes" / "Equilibrio_de_la_pelvis_Guia_A4_Anatomia.pdf"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def panel_data(spec, catalog):
    asset = catalog[spec["pose"]]["archivo"]
    with Image.open(LIBRARY / asset) as base:
        width, height = base.size
    muscles = []
    for muscle in spec["musculos"]:
        if muscle["funcion"] not in ROLE_COLORS:
            raise ValueError(f"Función muscular inválida en {spec['pose']}")
        x, y = muscle["marca"]
        traces = []
        for ax, ay, bx, by, thickness in muscle["trazos"]:
            if not all(0 <= value <= 100 for value in (ax, ay, bx, by)):
                raise ValueError(f"Trazo fuera de la imagen en {spec['pose']}")
            traces.append([ax * width / 100, ay * height / 100,
                           bx * width / 100, by * height / 100,
                           thickness * min(width, height) / 100])
        muscles.append({**muscle, "marca": [round(x * width / 100), round(y * height / 100)],
                        "trazos": traces})
    return {**spec, "archivo_pose": asset, "musculos": muscles}


def draw_folio(canvas, style, number):
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.55)
    canvas.line(MARGIN, 48, WIDTH - MARGIN, 48)
    canvas.setFont(style["small"].fontName, 8.3)
    canvas.setFillColor(INK)
    canvas.drawString(MARGIN, 32, "Equilibrio de la pelvis · Guías de kriya Kundalini")
    canvas.drawRightString(WIDTH - MARGIN, 32, f"{number:02d}")


def render_pages(pages, refs, catalog):
    buffer = BytesIO()
    canvas = Canvas(buffer, pagesize=A4, pageCompression=1, invariant=1)
    style = styles(LIBRARY.parent / "fonts")
    style["map_label"].fontSize = 9.0
    style["map_label"].leading = 11.5
    style["body"].fontSize = 10.1
    style["body"].leading = 14.3
    detail = style["small"].clone("detail", fontSize=9.0, leading=12.8)
    ref_style = style["small"].clone("ref", fontSize=9.1, leading=13.2, linkUnderline=True)
    ref_style.textColor = HexColor("#2e463e")

    for number, page in enumerate([*pages, *refs], 4):
        y = HEIGHT - MARGIN

        def place(flow, *, gap=0):
            nonlocal y
            _, height = flow.wrap(CONTENT_WIDTH, HEIGHT)
            if y - height < 59:
                raise ValueError(f"Página {number} ({page['titulo']}) desborda en {y - height:.1f} pt")
            y -= height
            flow.drawOn(canvas, MARGIN, y)
            y -= gap

        place(para(f"KUNDALINI YOGA / {page['grupo'].upper()}", style["eyebrow"]), gap=5)
        place(para(page["titulo"], style["title"]), gap=3)
        place(para(page["subtitulo"], style["subtitle"]), gap=10)
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.55)
        canvas.line(MARGIN, y, WIDTH - MARGIN, y)
        y -= 13

        for block in page.get("practica", []):
            if isinstance(block, str):
                place(para(block, style["body"]), gap=7)
            else:
                label, content = block
                place(labelled(label, content, style["body"]), gap=8)
        if "energia" in page:
            place(labelled("Enfoque energético", page["energia"], style["body"]), gap=9)
        if page.get("anatomia"):
            place(para("ENFOQUE ANATÓMICO", style["meta"]), gap=4)
            for label, content in page["anatomia"]:
                place(labelled(label, content, detail), gap=6)

        for row in page.get("mapas", []):
            panels = [panel_data(panel, catalog) for panel in row["paneles"]]
            caption = row["pie"]
            if any(muscle.get("proyeccion") for panel in panels for muscle in panel["musculos"]):
                caption += " El contorno discontinuo indica una proyección profunda u oculta."
            height = row["alto"]
            labels_below = len(panels) == 3 or (len(panels) == 2 and height >= 185)
            place(MuscleMap({"pie": caption, "paneles": panels}, LIBRARY, CONTENT_WIDTH, style,
                            picture_height=height - 24 if labels_below else height,
                            labels_below=labels_below), gap=10)

        for line in page.get("notas", []):
            if isinstance(line, str):
                place(para(line, detail), gap=6)
            else:
                place(labelled(*line, detail), gap=6)

        for ref in page.get("fuentes", []):
            place(labelled(f"{ref['numero']}.", f"{ref['autor']}. {ref['titulo']}. {ref['nota']}",
                           ref_style), gap=2)
            canvas.setFillColor(SAGE)
            canvas.setFont(style["small"].fontName, 8.1)
            canvas.drawString(MARGIN + 13, y - 9, "Consultar fuente")
            canvas.linkURL(ref["url"], (MARGIN + 11, y - 12, MARGIN + 90, y), relative=0)
            y -= 20
            if y < 59:
                raise ValueError(f"Las referencias desbordan la página {number}")

        draw_folio(canvas, style, number)
        canvas.showPage()
    canvas.save()
    buffer.seek(0)
    return buffer


def validate(reader, source, pages, refs):
    expected = 3 + len(pages) + len(refs)
    if len(reader.pages) != expected:
        raise ValueError(f"Se esperaban {expected} páginas y se obtuvieron {len(reader.pages)}")
    for number, page in enumerate(reader.pages, 1):
        if any(abs(float(actual) - target) > 0.02
               for actual, target in zip((page.mediabox.width, page.mediabox.height), A4)):
            raise ValueError(f"La página {number} no es A4")
        if number > 3 and not page.extract_text().rstrip().endswith(f"{number:02d}"):
            raise ValueError(f"Folio incorrecto en la página {number}")
        if number <= 3 and page.get_contents().get_data() != source.pages[number - 1].get_contents().get_data():
            raise ValueError(f"Cambió el contenido de la página original {number}")
    numbers = {n for page in pages for n in page.get("laminas", [])}
    if numbers != set(range(1, 37)):
        raise ValueError(f"Faltan recuadros {sorted(set(range(1, 37)) - numbers)}")
    for page in pages:
        if page.get("laminas") and not page.get("mapas"):
            raise ValueError(f"Falta mapa en {page['titulo']}")
    if {n for page in pages for n in page.get("pasos_saludo", [])} != set(range(1, 13)):
        raise ValueError("El análisis del saludo al sol debe cubrir sus doce pasos")
    actual_links = {str(annot.get_object()["/A"]["/URI"])
                    for page in reader.pages for annot in page.get("/Annots", [])}
    if actual_links != {item["url"] for page in refs for item in page["fuentes"]}:
        raise ValueError("Los enlaces de bibliografía no coinciden")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    pages = load(HERE / "kriya.json")
    refs = load(HERE / "references.json")
    catalog = load(LIBRARY / "catalog.json")
    provenance = load(HERE / "source.json")
    if sha256(args.source.read_bytes()).hexdigest() != provenance["sha256"]:
        raise ValueError("El PDF de entrada no coincide con la edición original verificada")
    source = PdfReader(args.source)
    if len(source.pages) != 12:
        raise ValueError("Se esperaba la edición original de 12 páginas")
    with render_pages(pages, refs, catalog) as supplement:
        writer = PdfWriter()
        for page in source.pages[:3]:
            writer.add_page(page)
        writer.append(supplement)
        writer.add_metadata({"/Title": "Equilibrio de la pelvis · Guía A4 con anatomía",
                             "/Author": "Guías de kriya Kundalini",
                             "/Subject": "Guía ilustrada de práctica y mapas musculares"})
        for i, label in enumerate(["Introducción", "Lámina 01", "Lámina 02",
                                   *(page["titulo"] for page in [*pages, *refs])]):
            writer.add_outline_item(label, i)
        candidate = BytesIO()
        writer.write(candidate)
        validate(PdfReader(candidate), source, pages, refs)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(candidate.getvalue())
    print(args.output)


if __name__ == "__main__":
    main()
