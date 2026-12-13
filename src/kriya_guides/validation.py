"""Comprobaciones estructurales del PDF final."""

import re
from collections import Counter
from pathlib import Path

from pypdf import PdfReader
from reportlab.lib.pagesizes import A4

from .model import TILES_PER_PAGE


def validate(pdf: Path, tiles: int, exercises: list, references: int) -> int:
    reader = PdfReader(pdf)
    pages = reader.pages
    plate_count = (tiles + TILES_PER_PAGE - 1) // TILES_PER_PAGE
    if len(pages) < plate_count + 3:
        raise ValueError("Faltan páginas de introducción, fichas o referencias")
    page_text = [page.extract_text() for page in pages]
    for index, page in enumerate(pages, 1):
        size = float(page.mediabox.width), float(page.mediabox.height)
        if any(abs(actual - expected) > 0.1 for actual, expected in zip(size, A4)):
            raise ValueError(f"La página {index} no es A4 vertical")
        if f"{index:02d}" not in page_text[index - 1].split()[:16]:
            raise ValueError(f"Folio incorrecto en la página {index}")

    next_tile = 1
    for page_index in range(1, plate_count + 1):
        page = pages[page_index]
        count = min(TILES_PER_PAGE, tiles - next_tile + 1)
        actual = [int(n) for n in re.findall(r"(?m)^(\d{2})[ \t]+[A-ZÁÉÍÓÚ]", page_text[page_index])]
        links = [ref.get_object() for ref in page.get("/Annots", [])]
        if actual != list(range(next_tile, next_tile + count)) or len(links) != count:
            raise ValueError(f"Numeración o enlaces incorrectos en la lámina {page_index}")
        if any("/Dest" not in link for link in links):
            raise ValueError(f"Enlace interno ausente en la lámina {page_index}")
        next_tile += count

    detail = "\n".join(page_text[plate_count + 1:])
    expected = Counter(entry["titulo"] for entry in exercises)
    for title, count in expected.items():
        if detail.count(title) < count:
            raise ValueError(f"Falta la ficha {title}")
    uri_count = sum(
        "/URI" in ref.get_object().get("/A", {})
        for page in pages[plate_count + 1:]
        for ref in page.get("/Annots", [])
    )
    if uri_count < references or "Referencias" not in detail:
        raise ValueError("Se perdieron enlaces de bibliografía")
    validate_muscle_maps(reader, page_text, exercises)
    return len(pages)


def validate_muscle_maps(reader, page_text, exercises):
    maps = [sum("paneles" in figure for figure in entry.get("figuras_anatomicas", []))
            for entry in exercises]
    if not any(maps):
        return
    outlines = reader.outline
    cards = next((children for parent, children in zip(outlines, outlines[1:])
                  if getattr(parent, "title", None) == "Fichas explicativas"
                  and isinstance(children, list)), [])
    if len(cards) != len(exercises):
        raise ValueError("Marcadores incompletos para comprobar los mapas musculares")
    expected_by_page = Counter()
    for card, exercise, count in zip(cards, exercises, maps):
        if card.title.partition("  ")[2] != exercise["titulo"]:
            raise ValueError(f"El marcador no corresponde a la ficha {exercise['id']}")
        if count:
            expected_by_page[reader.get_destination_page_number(card)] += count
    actual_by_page = {index: text.count("Mapa muscular") for index, text in enumerate(page_text)
                      if "Mapa muscular" in text}
    if actual_by_page != expected_by_page:
        raise ValueError("Cada mapa muscular debe estar en la misma página que su ficha")
