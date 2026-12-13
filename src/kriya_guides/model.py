"""Lectura y validación de los datos editoriales de una guía."""

import json
import re
from pathlib import Path

TILES_PER_PAGE = 20
ANATOMY_FIELDS = ("articulaciones", "fases", "estabilizadores", "elongacion", "respiracion",
                  "ajustes", "consigna")
ROLES = ("motor", "sinergista", "estabilizador", "elongación")
CITATION = re.compile(r"\[(\d+(?:,\s*\d+)*)\]")


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def blocks(entries, limit=TILES_PER_PAGE):
    for start in range(0, len(entries), limit):
        yield entries[start:start + limit]


def text_values(data):
    if isinstance(data, str):
        yield data
    elif isinstance(data, dict):
        for value in data.values():
            yield from text_values(value)
    elif isinstance(data, list):
        for value in data:
            yield from text_values(value)


def load_muscle_map(figure, poses, library, identifier):
    panels = figure["paneles"]
    if not 1 <= len(panels) <= 2 or not figure["pie"]:
        raise ValueError(f"El mapa muscular necesita uno o dos paneles y un pie en {identifier}")
    for panel in panels:
        asset = poses.get(panel["pose"])
        if not asset or asset.get("espejo") or not (library / asset["archivo"]).is_file():
            raise ValueError(f"El mapa de {identifier} necesita una postura base sin reflejar")
        panel["archivo_pose"] = asset["archivo"]
        if not panel["fase"] or not 1 <= len(panel["musculos"]) <= 6:
            raise ValueError(f"Fase o músculos sin definir en el mapa de {identifier}")
        for muscle in panel["musculos"]:
            if not muscle["musculo"] or muscle["funcion"] not in ROLES or len(muscle["marca"]) != 2:
                raise ValueError(f"Leyenda o marca incorrecta en el mapa de {identifier}")
            if not muscle["trazos"] or any(
                len(trace) != 5 or trace[4] <= 0 or trace[:2] == trace[2:4]
                for trace in muscle["trazos"]
            ):
                raise ValueError(f"Trazo incompleto en el mapa de {identifier}")


def load_guide(directory: Path, library: Path):
    guide = read_json(directory / "kriya.json")
    references = read_json(directory / "references.json")
    poses = read_json(library / "catalog.json")
    exercises = guide["ejercicios"]
    if not exercises:
        raise ValueError("La guía necesita ejercicios")
    reference_ids = set(range(1, len(references) + 1))
    cited_ids = {
        int(reference)
        for content in text_values(guide)
        for group in CITATION.findall(content)
        for reference in group.split(",")
    }
    if cited_ids - reference_ids:
        raise ValueError(f"Citas sin referencia: {sorted(cited_ids - reference_ids)}")
    if any(not entry["url"].startswith("https://") for entry in references):
        raise ValueError("Cada referencia debe tener un enlace HTTPS")

    seen, illustrations = set(), []
    for exercise in exercises:
        identifier = exercise["id"]
        if identifier in seen or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier):
            raise ValueError(f"Identificador repetido o incorrecto: {identifier}")
        seen.add(identifier)
        finding = exercise["anatomia"]
        if missing := [field for field in ANATOMY_FIELDS if not finding.get(field)]:
            raise ValueError(f"{identifier} carece de: {', '.join(missing)}")
        for phase in finding["fases"]:
            if not all(phase.get(k) for k in ("nombre", "motores", "sinergistas", "contraccion")):
                raise ValueError(f"Fase anatómica incompleta en {identifier}")
        if not exercise["laminas"]:
            raise ValueError(f"Ficha sin ilustración principal: {identifier}")
        for letter, tile in zip("ABCD", exercise["laminas"], strict=False):
            asset = poses.get(tile["pose"])
            if asset is None:
                raise ValueError(f"Postura sin catalogar: {tile['pose']}")
            if not (library / asset["archivo"]).is_file():
                raise ValueError(f"Falta el recurso de la postura {tile['pose']}: {asset['archivo']}")
            if not all(tile.get(k) for k in ("titulo", "instruccion", "respiracion")):
                raise ValueError(f"Recuadro incompleto en {identifier}")
            illustrations.append((len(illustrations) + 1, exercise, tile, asset, letter))
        if len(exercise["laminas"]) > 4:
            raise ValueError(f"Divide {identifier} en bloques de hasta cuatro imágenes")
        figures = exercise.get("figuras_anatomicas", [])
        if guide.get("mapas_musculares_por_ficha") and not any("paneles" in figure for figure in figures):
            raise ValueError(f"Ficha sin mapa muscular: {identifier}")
        for figure in figures:
            if "paneles" in figure:
                load_muscle_map(figure, poses, library, identifier)
                continue
            if not (directory / figure["archivo"]).is_file() or not figure["pie"]:
                raise ValueError(f"Figura anatómica incompleta en {identifier}")
            if not figure["etiquetas"] or any(
                not label["musculo"] or label["funcion"] not in ROLES for label in figure["etiquetas"]
            ):
                raise ValueError(f"Leyenda anatómica incompleta en {identifier}")

    return guide, references, illustrations
