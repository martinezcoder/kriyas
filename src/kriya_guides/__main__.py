"""Comandos del flujo de trabajo de una kriya."""

import argparse
import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from .book import compact_styles, load_chapter, validate_guide, write_guide
from .model import load_guide, read_json
from .rendering import render
from .transcription import inspect_transcript
from .validation import validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["transcript", "check", "render", "validate"])
    parser.add_argument("guide", type=Path, help="Carpeta de datos de una kriya")
    parser.add_argument("--library", type=Path, default=Path("assets/poses"))
    parser.add_argument("--pdf", type=Path)
    parser.add_argument("--fonts", type=Path, help="Carpeta con DejaVu Sans y DejaVu Serif")
    args = parser.parse_args()

    try:
        if args.command == "transcript":
            source = read_json(args.guide / "source.json")
            transcript = args.guide / "transcript.txt"
            result = inspect_transcript(transcript, source["duracion_segundos"])
            if result["video"] != source["video_id"]:
                raise ValueError("La transcripción pertenece a otro vídeo")
            if expected := source.get("captura", {}).get("sha256"):
                if sha256(transcript.read_bytes()).hexdigest() != expected:
                    raise ValueError("El texto guardado difiere de la exportación original")
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 0
        if args.command in ("render", "validate"):
            guide_dir = args.guide.resolve()
            manifest = guide_dir.parent.parent / "libro" / "indice.json"
            if manifest.is_file():
                chapter_spec = next((spec for spec in read_json(manifest)["capitulos"]
                                     if spec["kriya"] == guide_dir.name), None)
                if chapter_spec:
                    common = read_json(manifest.with_name("practicas_comunes.json"))
                    style = compact_styles(args.library, args.fonts)
                    with TemporaryDirectory(prefix="kriya-edicion-") as temp:
                        chapter = load_chapter(chapter_spec, args.library, style, temp,
                                               directory=args.guide, fonts=args.fonts)
                        action = write_guide if args.command == "render" else validate_guide
                        pages = action(chapter, common, args.library, style, args.pdf)
                    print(f"{args.pdf or chapter.output}: {pages} páginas A4 validadas")
                    return 0
        guide, references, illustrations = load_guide(args.guide, args.library)
        if args.command == "check":
            print(f"{len(guide['ejercicios'])} fichas, {len(illustrations)} recuadros, {len(references)} referencias")
            return 0
        pdf = args.pdf or args.guide / "fuentes" / guide["archivo_pdf"]
        if args.command == "render":
            pages = render(guide, references, illustrations, args.guide, args.library, pdf, args.fonts)
        else:
            pages = validate(pdf, len(illustrations), guide["ejercicios"], len(references))
        print(f"{pdf}: {pages} páginas A4 validadas")
        return 0
    except (OSError, KeyError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
