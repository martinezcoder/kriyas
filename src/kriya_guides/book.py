"""Compone el libro y las guías compactas a partir de las ediciones revisadas."""

import argparse
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader, PdfWriter
from pypdf.annotations import Link
from pypdf.generic import Fit
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from .anatomy_edition import panel as imported_panel
from .compact import CARD_HEIGHT, CARDS_PER_PAGE, GAP, Card, render_sheets
from .model import TILES_PER_PAGE, blocks, load_guide, read_json
from .muscle_map import MuscleMap
from .rendering import A4, CONTENT_WIDTH, HEIGHT, INK, MARGIN, RULE, SAGE, WIDTH, figure_reader, image_in_box, para, render, styles

BOOK_OUTPUT = Path("libro/output/Libro_de_Kriyas_A4.pdf")
INDEX_ENTRIES_PER_PAGE = 18


@dataclass
class Chapter:
    spec: dict
    title: str
    source: PdfReader
    front: int
    plates: int
    original_preparation: bool
    cards: list
    sheets: PdfReader
    references: int
    output: Path


def compact_styles(library, fonts=None):
    fonts = fonts or (library.parent / "fonts")
    style = styles(fonts)
    sans, bold = style["small"].fontName, style["meta"].fontName
    condensed = fonts / "DejaVuSansCondensed.ttf"
    if condensed.exists():
        sans, bold = "FichasSans", "FichasSansBold"
        pdfmetrics.registerFont(TTFont(sans, str(condensed)))
        pdfmetrics.registerFont(TTFont(bold, str(fonts / "DejaVuSansCondensed-Bold.ttf")))
        pdfmetrics.registerFontFamily(sans, normal=sans, bold=bold, italic=sans, boldItalic=bold)
    for key, font, size, leading in [
        ("compact_body", sans, 7.5, 8.75),
        ("compact_meta", bold, 7.0, 8.2),
        ("compact_title", bold, 9.5, 10.8),
        ("map_phase", bold, 6.3, 7.1),
        ("map_label", sans, 6.6, 7.4),
    ]:
        style[key] = style["small"].clone(key, fontName=font, fontSize=size, leading=leading)
    style["compact_meta"].textColor = SAGE
    return style


def text_blocks(values):
    if isinstance(values, str):
        return [("", values)]
    return [("", value) if isinstance(value, str) else tuple(value) for value in values]


def _native_text(card, edits):
    detail = {**card["anatomia"], **edits.get("detalle", {})}
    detail.update({key: edits[key] for key in ("articulaciones", "respiracion") if key in edits})
    allowed = edits.get("fases")
    return [
        *text_blocks(edits.get("practica", card["practica"])),
        *([("Variantes", card["variantes"])] if card.get("variantes") else []),
        ("Enfoque energético", edits.get("energia", card["energia"])),
        ("Articulaciones", detail["articulaciones"]),
        *((f["nombre"], f"Motores · {f['motores']} Sinergistas · {f['sinergistas']} Contracción · {f['contraccion']}")
          for f in detail["fases"] if not allowed or f["nombre"] in allowed),
        *((label, detail[key]) for label, key in [
            ("Estabilizadores", "estabilizadores"), ("Elongación", "elongacion"),
            ("Respiración", "respiracion"), ("Ajuste", "ajustes"), ("En clase", "consigna"),
            ("Evidencia", "evidencia"),
        ] if key in detail),
    ]


def _imported_text(card, edits):
    anatomy = edits.get("anatomia", card["anatomia"])
    introduction = edits.get("original_anatomia", card.get("original_anatomia"))
    if fields := edits.get("bloques_anatomia"):
        anatomy = [row for row in anatomy if row[0] in fields]
    return [
        *text_blocks(edits.get("practica", card["practica"])),
        ("Enfoque energético", edits.get("energia", card["energia"])),
        *([("Enfoque anatómico", introduction)] if introduction else []),
        *((label or "Trabajo muscular", text) for label, text in text_blocks(anatomy)),
        *text_blocks(edits.get("notas", card.get("notas", []))),
    ]


def _cards(entries, spec, library, catalog, *, native=False):
    common = {int(key) for key in spec.get("comunes", {})}
    cards = []
    for entry, tile_numbers in entries:
        numbers = [n for n in tile_numbers if n not in common]
        if not numbers:
            continue
        changes = spec.get("ajustes", {}).get(entry["titulo"], {})
        maps = []
        raw_maps = entry["figuras_anatomicas"] if native else entry["mapas"]
        phases = changes.get("paneles")
        for group in raw_maps:
            panels = [
                p if native else imported_panel(p, library, catalog)
                for p in group["paneles"]
                if not phases or p["fase"] in phases
            ]
            if panels:
                maps.append({"paneles": panels})
        if not maps:
            raise ValueError(f"Falta mapa muscular en «{entry['titulo']}»")
        time = entry.get("tiempo", entry.get("subtitulo", "").partition(" · ")[2])
        text = _native_text(entry, changes) if native else _imported_text(entry, changes)
        cards.append(Card(changes.get("titulo", entry["titulo"]), numbers,
                          changes.get("tiempo", time), text, maps))
    return cards


def load_chapter(spec, library, style, temp, *, directory=None, fonts=None):
    directory = directory or (Path("kriyas") / spec["kriya"])
    extra = directory / "fichas_compactas.json"
    if extra.exists():
        spec = {**spec, "ajustes": {**spec.get("ajustes", {}), **read_json(extra)}}
    raw = read_json(directory / "kriya.json")
    catalog = read_json(library / "catalog.json")
    has_preparation = False
    if "ejercicios" in raw:
        raw, references, tiles = load_guide(directory, library)
        title = raw["titulo"]
        legacy = Path(temp) / raw["archivo_pdf"]
        render(raw, references, tiles, directory, library, legacy, fonts)
        source = PdfReader(legacy)
        numbers = {}
        for number, exercise, *_ in tiles:
            numbers.setdefault(exercise["id"], []).append(number)
        entries = [(exercise, numbers[exercise["id"]]) for exercise in raw["ejercicios"]]
        plates = (len(tiles) + TILES_PER_PAGE - 1) // TILES_PER_PAGE
        ref_pages = 1
        output = directory / "output" / f"{Path(raw['archivo_pdf']).stem}_Compacta.pdf"
        cards = _cards(entries, spec, library, catalog, native=True)
    else:
        source = PdfReader(directory / spec["fuente_pdf"])
        if isinstance(raw, list):
            has_preparation = any(not f.get("laminas") for f in raw)
            entries = [(f, f.get("laminas", [])) for f in raw]
            title = read_json(directory / "source.json")["titulo"]
            plates = 2
            ref_pages = len(read_json(directory / "references.json"))
        else:
            title = raw["titulo"]
            entries = [(f, f["laminas"]) for f in raw["fichas"]]
            plates = raw["paginas_iniciales"] - 1
            ref_pages = 2
        filename = Path(spec["fuente_pdf"]).name.replace("_Anatomia.pdf", "_Compacta.pdf")
        output = directory / "output" / filename
        cards = _cards(entries, spec, library, catalog)
    stored = {n for _, numbers in entries for n in numbers}
    mapped = {int(key) for key in spec.get("comunes", {})} | {n for card in cards for n in card.numbers}
    if not cards or mapped != stored or stored != set(range(1, max(stored) + 1)):
        raise ValueError(f"Falta una ficha o un enlace a prácticas comunes en «{title}»")
    sheets = PdfReader(BytesIO(render_sheets(title, cards, style, library)))
    _check_sheet_counts(sheets.pages, cards, title)
    return Chapter(spec, title, source, plates + 1, plates, has_preparation,
                   cards, sheets, ref_pages, output)


def _check_sheet_counts(pages, cards, title):
    counts = [page.extract_text().count("Mapa muscular") for page in pages]
    if counts != [len(group) for group in blocks(cards, CARDS_PER_PAGE)]:
        raise ValueError(f"La rejilla no contiene un mapa por ficha en «{title}»")


def _paragraph(canvas, style, text, x, y, width):
    flow = para(text, style)
    _, height = flow.wrap(width, HEIGHT)
    flow.drawOn(canvas, x, y - height)
    return y - height


def _front_heading(canvas, style, category, title, subtitle):
    y = HEIGHT - MARGIN
    for key, text, gap in [("eyebrow", category, 6), ("title", title, 8), ("subtitle", subtitle, 16)]:
        y = _paragraph(canvas, style[key], text, MARGIN, y, CONTENT_WIDTH) - gap
    return y


def _common_pages(common, chapters, library, style, *, book=False):
    out = BytesIO()
    canvas = Canvas(out, pagesize=A4, invariant=1, pageCompression=1)
    catalog = read_json(library / "catalog.json")
    common_positions = {}
    section_positions = {}
    notes = [(chapter.title, " ".join(chapter.spec.get("notas", []))) for chapter in chapters]
    remaining_notes = []
    sections = [section for section in common if book or not section.get("solo_libro")]
    for page_index, section in enumerate(sections):
        section_positions[section["titulo"]] = page_index
        y = _front_heading(canvas, style, "KUNDALINI YOGA / PRÁCTICAS COMUNES",
                           section["titulo"], section["subtitulo"])
        for entry in section["practicas"]:
            common_positions[entry["id"]] = (page_index, y)
            canvas.setStrokeColor(RULE)
            canvas.setLineWidth(0.55)
            canvas.line(MARGIN, y, WIDTH - MARGIN, y)
            y = _paragraph(canvas, style["section"], entry["titulo"], MARGIN, y - 10, CONTENT_WIDTH) - 5
            top = y
            for line in entry["texto"]:
                y = _paragraph(canvas, style["body"], line, MARGIN, y, CONTENT_WIDTH - 155) - 6
            art = figure_reader(library / catalog[entry["pose"]]["archivo"])
            image_in_box(canvas, art, WIDTH - MARGIN - 141, min(top - 100, y + 1), 141, 100)
            y = min(y, top - 109) - 16
        if page_index == 0:
            y = _paragraph(canvas, style["section"], "Indicaciones de cada práctica", MARGIN, y, CONTENT_WIDTH) - 7
            for name, note in notes:
                if not note:
                    continue
                text = f"{name}. {note}"
                _, height = para(text, style["small"]).wrap(CONTENT_WIDTH, HEIGHT)
                if remaining_notes or y - height < 73:
                    remaining_notes.append(text)
                else:
                    y = _paragraph(canvas, style["small"], text, MARGIN, y, CONTENT_WIDTH) - 7
        if anatomy := section.get("mapa"):
            panels = [{**panel, "archivo_pose": catalog[panel["pose"]]["archivo"]}
                      for panel in anatomy["paneles"]]
            figure = MuscleMap({**anatomy, "paneles": panels}, library,
                               CONTENT_WIDTH, style, picture_height=84)
            y -= figure.height
            figure.drawOn(canvas, MARGIN, y)
            y -= 10
        references = section.get("referencias", [
            ("Fuente de la tradición · 3HO, Kundalini Yoga Basics",
             "https://www.3ho.org/wp-content/uploads/2022/05/3HO-June-eSolstice-2022-Kundalini-Yoga-Basics-FINAL.pdf"),
        ])
        for label, url in references:
            canvas.setFillColor(SAGE)
            canvas.setFont(style["small"].fontName, 8)
            canvas.drawString(MARGIN, y - 9, label)
            canvas.linkURL(url, (MARGIN, y - 12, MARGIN + canvas.stringWidth(label), y + 1))
            y -= 13
        if y < 56:
            raise ValueError(f"Desborda la sección común «{section['titulo']}»")
        canvas.showPage()
    for group in blocks(remaining_notes, 12):
        y = _front_heading(canvas, style, "KUNDALINI YOGA / PRÁCTICAS COMUNES",
                           "Indicaciones de cada práctica", "Apertura, reposo y cierre por kriya")
        for text in group:
            y = _paragraph(canvas, style["small"], text, MARGIN, y, CONTENT_WIDTH) - 9
        if y < 42:
            raise ValueError("Las indicaciones de práctica necesitan textos más breves")
        canvas.showPage()
    canvas.save()
    return PdfReader(out), common_positions, section_positions


def _page_number(page, title, index, style, *, imported):
    out = BytesIO()
    canvas = Canvas(out, pagesize=A4, invariant=1, pageCompression=1)
    if imported:
        # Some source layouts print instructions on the left of the original folio.
        canvas.setFillColor(HexColor("#ffffff"))
        canvas.rect(WIDTH - 58, 12, 58, 27, fill=1, stroke=0)
    else:
        canvas.setStrokeColor(RULE)
        canvas.setLineWidth(0.48)
        canvas.line(MARGIN, 29, WIDTH - MARGIN, 29)
    canvas.setFillColor(INK)
    canvas.setFont(style["small"].fontName, 7.4)
    if not imported:
        canvas.drawString(MARGIN, 17, title)
    canvas.drawRightString(WIDTH - MARGIN, 23 if imported else 17, f"{index + 1:02d}")
    canvas.showPage()
    canvas.save()
    page.merge_page(PdfReader(out).pages[0])
    return page


def _copy_page(writer, page, title, style, *, imported=False):
    target = len(writer.pages)
    clone = writer.add_page(page, excluded_keys=["/Annots"])
    _page_number(clone, title, target, style, imported=imported)
    for ref in page.get("/Annots", []):
        obj = ref.get_object()
        if url := obj.get("/A", {}).get("/URI"):
            writer.add_annotation(target, Link(rect=tuple(obj["/Rect"]), url=url, border=[0, 0, 0]))
    return target


def _link(writer, page, rect, target, y=None):
    writer.add_annotation(page, Link(rect=rect, border=[0, 0, 0], target_page_index=target,
                                     fit=Fit.fit() if y is None else Fit.fit_horizontally(y)))


def _episode(writer, chapter, label, style, common_targets, *, common=None):
    start = len(writer.pages)
    _copy_page(writer, chapter.source.pages[0], label, style, imported=True)
    parent = writer.add_outline_item(chapter.title, start)
    if common:
        pages, positions, sections = common
        front_start = len(writer.pages)
        for page in pages.pages:
            _copy_page(writer, page, label, style)
        common_targets = {key: (front_start + index, y) for key, (index, y) in positions.items()}
        for name, pos in sections.items():
            writer.add_outline_item(name, front_start + pos, parent=parent)
    first_plate = len(writer.pages)
    for i, page in enumerate(chapter.source.pages[1:chapter.front], 1):
        index = _copy_page(writer, page, label, style, imported=True)
        writer.add_outline_item(f"Lámina {i:02d}", index, parent=parent)
    if chapter.original_preparation:
        _copy_page(writer, chapter.source.pages[chapter.front], label, style, imported=True)
    first_card = len(writer.pages)
    for page in chapter.sheets.pages:
        _copy_page(writer, page, label, style)
    directory = writer.add_outline_item("Posturas y ejercicios", first_card, parent=parent)
    destinations = {}
    for i, card in enumerate(chapter.cards):
        page, cell = divmod(i, CARDS_PER_PAGE)
        position = (first_card + page, HEIGHT - MARGIN - 54 - (cell // 2) * (CARD_HEIGHT + GAP))
        writer.add_outline_item(card.title, position[0], parent=directory, fit=Fit.fit_horizontally(position[1]))
        for number in card.numbers:
            destinations.setdefault(number, position)
    for number, key in chapter.spec.get("comunes", {}).items():
        if key in common_targets:
            destinations[int(number)] = common_targets[key]
    for i, page in enumerate(chapter.source.pages[1:chapter.front]):
        original = [a.get_object() for a in page.get("/Annots", []) if "/Dest" in a.get_object()]
        for n, link in enumerate(original, i * TILES_PER_PAGE + 1):
            if n in destinations:
                _link(writer, first_plate + i, tuple(link["/Rect"]), *destinations[n])
    writer.add_outline_item("Referencias", len(writer.pages), parent=parent)
    for page in chapter.source.pages[-chapter.references:]:
        _copy_page(writer, page, label, style, imported=True)


def _index(title, subtitle, entries, style):
    out = BytesIO()
    canvas = Canvas(out, pagesize=A4, invariant=1, pageCompression=1)
    links = []
    for index, group in enumerate(blocks(entries, INDEX_ENTRIES_PER_PAGE)):
        y = _front_heading(canvas, style, "KUNDALINI YOGA / COLECCIÓN", title, subtitle)
        y = _paragraph(canvas, style["section"], "Índice", MARGIN, y, CONTENT_WIDTH) - 6
        for label, number in group:
            bottom = _paragraph(canvas, style["body"], label, MARGIN, y, CONTENT_WIDTH - 40)
            canvas.setStrokeColor(RULE)
            canvas.setLineWidth(0.5)
            canvas.line(MARGIN, bottom - 5, WIDTH - MARGIN, bottom - 5)
            canvas.setFillColor(SAGE)
            canvas.setFont(style["meta"].fontName, 9)
            canvas.drawRightString(WIDTH - MARGIN, bottom + 3, f"{number + 1:02d}")
            links.append((index, (MARGIN, bottom - 5, WIDTH - MARGIN, y + 2), number))
            y = bottom - 16
        if y < 50:
            raise ValueError("Los títulos del índice necesitan un ajuste de longitud")
        canvas.showPage()
    canvas.save()
    return PdfReader(out), links


def _check_folios(pages):
    for number, page in enumerate(pages, 1):
        size = tuple(round(float(value), 2) for value in (page.mediabox.width, page.mediabox.height))
        if size != tuple(round(value, 2) for value in A4):
            raise ValueError(f"La página {number} no es A4")
        if not page.extract_text().rstrip().endswith(f"{number:02d}"):
            raise ValueError(f"La página {number} no presenta el folio previsto")


def _write(writer, target, title):
    writer.add_metadata({"/Title": title, "/Author": "Guías de kriya Kundalini"})
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent, prefix=".libro-") as temp:
        stage = Path(temp) / target.name
        writer.write(stage)
        checked = PdfReader(stage)
        _check_folios(checked.pages)
        stage.replace(target)
    return len(checked.pages)


def write_guide(chapter, common, library, style, target=None):
    edition = PdfWriter()
    pages = _common_pages(common, [chapter], library, style)
    _episode(edition, chapter, chapter.title, style, {}, common=pages)
    return _write(edition, target or chapter.output, chapter.title)


def validate_guide(chapter, common, library, style, target=None):
    pages = PdfReader(target or chapter.output).pages
    front, _, _ = _common_pages(common, [chapter], library, style)
    first_sheet = chapter.front + len(front.pages) + chapter.original_preparation
    last_sheet = first_sheet + len(chapter.sheets.pages)
    if len(pages) != last_sheet + chapter.references:
        raise ValueError(f"Número de páginas inesperado en «{chapter.title}»")
    _check_folios(pages)
    _check_sheet_counts(pages[first_sheet:last_sheet], chapter.cards, chapter.title)
    return len(pages)


def publish(manifest, library, output, *, individual=True):
    data = read_json(manifest)
    common = read_json(manifest.with_name("practicas_comunes.json"))
    style = compact_styles(library)
    with TemporaryDirectory(prefix="kriya-publicacion-") as temp:
        chapters = [load_chapter(spec, library, style, temp) for spec in data["capitulos"]]
        if not chapters:
            raise ValueError("El libro debe contener al menos un capítulo")
        title = data["titulo"]
        public, positions, sections = _common_pages(common, chapters, library, style, book=True)
        index_count = (len(chapters) + len(sections) + INDEX_ENTRIES_PER_PAGE - 1) // INDEX_ENTRIES_PER_PAGE
        entries = [(name, index_count + position) for name, position in sections.items()]
        start = index_count + len(public.pages)
        for chapter in chapters:
            entries.append((chapter.title, start))
            start += chapter.front + chapter.original_preparation + len(chapter.sheets.pages) + chapter.references
        index, links = _index(title, data["subtitulo"], entries, style)
        writer = PdfWriter()
        for page in index.pages:
            _copy_page(writer, page, title, style)
        for page in public.pages:
            _copy_page(writer, page, title, style)
        writer.add_outline_item("Índice", 0)
        for name, position in sections.items():
            writer.add_outline_item(name, index_count + position)
        targets = {key: (index_count + local, y) for key, (local, y) in positions.items()}
        for chapter, (_, expected) in zip(chapters, entries[len(sections):]):
            if len(writer.pages) != expected:
                raise ValueError("Las páginas del índice no coinciden con los capítulos")
            unknown = set(chapter.spec.get("comunes", {}).values()) - targets.keys()
            if unknown:
                raise ValueError(f"Prácticas comunes sin definición en «{chapter.title}»: {', '.join(sorted(unknown))}")
            _episode(writer, chapter, title, style, targets)
        for page, rect, target in links:
            _link(writer, page, rect, target)
        print(f"{output}: {_write(writer, output, title)} páginas")
        if individual:
            for chapter in chapters:
                print(f"{chapter.output}: {write_guide(chapter, common, library, style)} páginas")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--indice", type=Path, default=Path("libro/indice.json"))
    parser.add_argument("--library", type=Path, default=Path("assets/poses"))
    parser.add_argument("--output", type=Path, default=BOOK_OUTPUT)
    parser.add_argument("--solo-libro", action="store_true")
    args = parser.parse_args()
    publish(args.indice, args.library, args.output, individual=not args.solo_libro)


if __name__ == "__main__":
    main()
