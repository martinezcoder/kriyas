"""Edición anatómica de una guía ya maquetada en PDF."""

import argparse
import json
from collections import Counter
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import Fit, TextStringObject
from reportlab.pdfgen.canvas import Canvas

from .muscle_map import MuscleMap, ROLE_COLORS
from .rendering import A4, CONTENT_WIDTH, HEIGHT, INK, MARGIN, RULE, SAGE, WIDTH, labelled, para, styles


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def folio(canvas, style, name, number):
    canvas.setStrokeColor(RULE)
    canvas.setLineWidth(0.55)
    canvas.line(MARGIN, 43, WIDTH - MARGIN, 43)
    canvas.setFont(style["small"].fontName, 8.3)
    canvas.setFillColor(INK)
    canvas.drawString(MARGIN, 27, f"Kundalini Yoga · {name}")
    canvas.drawRightString(WIDTH - MARGIN, 27, f"{number:02d}")


def panel(spec, library, catalog):
    asset = catalog[spec["pose"]]["archivo"]
    with Image.open(library / asset) as image:
        width, height = image.size
    converted = []
    for muscle in spec["musculos"]:
        x, y = muscle["marca"]
        if muscle["funcion"] not in ROLE_COLORS or not (0 <= x <= 100 and 0 <= y <= 100):
            raise ValueError(f"Marca muscular inválida en {spec['pose']}")
        traces = []
        for ax, ay, bx, by, thickness in muscle["trazos"]:
            if not all(0 <= v <= 100 for v in (ax, ay, bx, by)) or thickness <= 0 or (ax, ay) == (bx, by):
                raise ValueError(f"Trazo muscular inválido en {spec['pose']}")
            traces.append([ax * width / 100, ay * height / 100,
                           bx * width / 100, by * height / 100,
                           thickness * min(width, height) / 100])
        converted.append({**muscle, "marca": [round(x * width / 100), round(y * height / 100)],
                          "trazos": traces})
    return {**spec, "archivo_pose": asset, "musculos": converted}


class Sheet:
    def __init__(self, canvas, style, title, section, subtitle):
        self.canvas = canvas
        self.style = style
        self.title = title
        self.y = HEIGHT - MARGIN
        self.place(para(section.upper(), style["eyebrow"]), 4)
        self.place(para(title, style["title"]), 3)
        self.place(para(subtitle, style["subtitle"]), 10)
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.55)
        canvas.line(MARGIN, self.y, WIDTH - MARGIN, self.y)
        self.y -= 12

    def place(self, flow, gap=7):
        _, height = flow.wrap(CONTENT_WIDTH, HEIGHT)
        self.y -= height
        if self.y < 55:
            raise ValueError(f"Desborda la ficha «{self.title}» ({self.y:.1f} pt)")
        flow.drawOn(self.canvas, MARGIN, self.y)
        self.y -= gap

    def ref(self, ref):
        text = f"{ref['autor']}. {ref['titulo']}. {ref['nota']}"
        self.place(labelled(f"{ref['numero']:02d}.", text, self.style["body"]), 2)
        self.canvas.setFillColor(SAGE)
        self.canvas.setFont(self.style["small"].fontName, 8.1)
        self.canvas.drawString(MARGIN + 13, self.y - 9, "Consultar estudio")
        self.canvas.linkURL(ref["url"], (MARGIN + 11, self.y - 12, MARGIN + 96, self.y), relative=0)
        self.y -= 24


def render_pages(spec, library, catalog, references, starting_folio):
    buf = BytesIO()
    canvas = Canvas(buf, pagesize=A4, invariant=1, pageCompression=1)
    style = styles(library.parent / "fonts")
    style["body"].fontSize = 10.1
    style["body"].leading = 14.2
    style["map_label"].fontSize = 9
    style["map_label"].leading = 11.4
    detail = style["small"].clone("Detalle", fontSize=9.0, leading=12.7)
    for idx, f in enumerate(spec["fichas"], starting_folio):
        nums = f["laminas"]
        label = f"{nums[0]:02d}" if len(nums) == 1 else f"{nums[0]:02d}–{nums[-1]:02d}"
        meta = f"Ilustraciones {label} · {f['tiempo']}"
        s = Sheet(canvas, style, f["titulo"], f"{spec['titulo']} / Fichas de práctica", meta)
        for line in f["practica"]:
            s.place(para(line, style["body"]))
        s.place(labelled("Enfoque energético", f["energia"], style["body"]), 9)
        s.place(para("ENFOQUE ANATÓMICO", style["meta"]), 4)
        s.place(para(f["original_anatomia"], detail), 6)
        s.place(labelled("Trabajo muscular", f["anatomia"], detail), 9)
        for idx_row, row in enumerate(f["mapas"]):
            panels = [panel(p, library, catalog) for p in row["paneles"]]
            caption = row["pie"]
            if idx_row == 0 and any(m.get("proyeccion") for r in f["mapas"]
                                    for p in r["paneles"] for m in p["musculos"]):
                caption += " El contorno discontinuo indica una proyección profunda u oculta."
            s.place(MuscleMap({"pie": caption.strip(), "paneles": panels}, library, CONTENT_WIDTH,
                              style, picture_height=row["alto"], labels_below=row["leyenda_debajo"]), 9)
        for label, note in f["notas"]:
            s.place(labelled(label, note, detail), 6)
        folio(canvas, style, spec["titulo"], idx)
        canvas.showPage()

    index = starting_folio + len(spec["fichas"]) + 1
    s = Sheet(canvas, style, "Referencias de anatomía aplicada", f"{spec['titulo']} / Bibliografía",
              "Biomecánica, respiración y electromiografía")
    s.place(para("Los mapas indican funciones musculares probables en cada fase. En reposo, el rojo "
                 "identifica la musculatura inspiratoria. Las notas de electromiografía describen "
                 "la postura, la fase y los músculos medidos. Los demás mapas se basan en la "
                 "anatomía y en la observación de los apoyos.", style["body"]), 14)
    for ref in references:
        s.ref(ref)
    folio(canvas, style, spec["titulo"], index)
    canvas.showPage()
    canvas.save()
    buf.seek(0)
    return buf


def patch_folio(page, old, new):
    content = page.get_contents()
    for operands, opcode in reversed(content.operations):
        if opcode == b"Tj" and operands == [f"{old:02d}"]:
            operands[0] = TextStringObject(f"{new:02d}")
            content.operations = content.operations
            page.replace_contents(content)
            return
    raise ValueError("El folio de la bibliografía original no se reconoce")


def plate_links(writer, source, spec, destinations):
    ends_at = spec["paginas_iniciales"]
    links_added = 0
    for idx in range(1, ends_at):
        original = [a.get_object() for a in source.pages[idx].get("/Annots", [])]
        if not original:
            continue
        for number, link in enumerate(original, (idx - 1) * 20 + 1):
            if "/Dest" not in link:
                raise ValueError(f"Enlace inesperado en lámina {idx}")
            writer.add_annotation(idx, Link(rect=tuple(link["/Rect"]), border=[0, 0, 0],
                                            target_page_index=destinations[number], fit=Fit.fit()))
            links_added += 1
    return links_added


def uri_targets(pages):
    return Counter(str(a.get_object()["/A"]["/URI"]) for p in pages for a in p.get("/Annots", [])
                   if "/URI" in a.get_object().get("/A", {}))


def edit(source, spec, references, library):
    if len(source.pages) != spec["paginas_originales"]:
        raise ValueError("Número inesperado de páginas originales")
    fichas = spec["fichas"]
    front = spec["paginas_iniciales"]
    destinations = {number: front + index for index, f in enumerate(fichas) for number in f["laminas"]}
    mapped = {n for f in fichas for r in f["mapas"] for p in r["paneles"] for n in p["laminas"]}
    expected = set(range(1, spec["recuadros"] + 1))
    if set(destinations) != expected or mapped != expected:
        raise ValueError(f"Recuadros pendientes: {sorted(expected - mapped)}")
    with render_pages(spec, library, load(library / "catalog.json"), references, front + 1) as supplement:
        extra = PdfReader(supplement)
        writer = PdfWriter()
        for page in source.pages[:front]:
            writer.add_page(page, excluded_keys=["/Annots"])
        for page in extra.pages[:-1]:
            writer.add_page(page)
        writer.add_outline_item("Introducción", 0)
        for i in range(1, front):
            writer.add_outline_item(f"Lámina {i:02d}", i)
        for i, f in enumerate(fichas, front):
            writer.add_outline_item(f"{f['laminas'][0]:02d} · {f['titulo']}", i)
        original_refs = writer.add_page(source.pages[-1])
        patch_folio(original_refs, len(source.pages), front + len(fichas) + 1)
        writer.add_outline_item("Referencias originales", front + len(fichas))
        writer.add_page(extra.pages[-1])
        writer.add_outline_item("Referencias de anatomía aplicada", front + len(fichas) + 1)
        link_count = plate_links(writer, source, spec, destinations)
        writer.add_metadata({"/Title": f"{spec['titulo']} · Edición anatómica A4",
                             "/Author": "Guías de kriya Kundalini"})
        candidate = BytesIO()
        writer.write(candidate)

    result = PdfReader(candidate)
    if len(result.pages) != front + len(fichas) + 2:
        raise ValueError("Recuento inesperado de páginas de salida")
    for idx, page in enumerate(result.pages):
        box = page.mediabox
        if any(abs(float(value) - target) > 0.02 for value, target in zip((box.width, box.height), A4)):
            raise ValueError(f"La página {idx + 1} no es A4")
        if idx < front:
            if page.get_contents().get_data() != source.pages[idx].get_contents().get_data():
                raise ValueError(f"Se modificó el contenido gráfico original de la página {idx + 1}")
        elif not page.extract_text().rstrip().endswith(f"{idx + 1:02d}"):
            raise ValueError(f"Folio incorrecto en la página {idx + 1}")
    annotations = [a.get_object() for p in result.pages[:front] for a in p.get("/Annots", [])]
    target_ids = [result.pages[i].indirect_reference.idnum for _, i in sorted(destinations.items())]
    if len(annotations) != link_count or (annotations and [a["/Dest"][0].indirect_reference.idnum
                                                           for a in annotations] != target_ids):
        raise ValueError("Los destinos de las láminas no coinciden con las fichas")
    if uri_targets(result.pages) != uri_targets(source.pages[-1:]) + Counter(ref["url"] for ref in references):
        raise ValueError("Se perdió un enlace bibliográfico")
    return candidate.getvalue()


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("guia", type=Path)
    arg.add_argument("--library", type=Path, default=Path("assets/poses"))
    args = arg.parse_args()
    directory = args.guia
    spec = load(directory / "kriya.json")
    source_info = load(directory / "source.json")
    initial = directory / source_info["archivo"]
    if sha256(initial.read_bytes()).hexdigest() != source_info["sha256"]:
        raise ValueError("El PDF de partida no coincide con el adjunto verificado")
    content = edit(PdfReader(initial), spec, load(directory / "references.json"), args.library)
    output = directory / "fuentes" / spec["salida"]
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_bytes(content)
    print(output)


if __name__ == "__main__":
    main()
