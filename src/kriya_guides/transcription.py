"""Comprobación de exportaciones de subtítulos sin modificarlas."""

import re
from pathlib import Path

CUE = re.compile(r"^\[((?:\d+:)?\d+:\d{2})\] (\S.*)$")


def seconds(timestamp: str) -> int:
    total = 0
    for part in timestamp.split(":"):
        total = total * 60 + int(part)
    return total


def clock(total: int) -> str:
    minutes, remainder = divmod(total, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours}:{minutes:02d}:{remainder:02d}" if hours else f"{minutes}:{remainder:02d}"


def inspect_transcript(path: Path, duration: int, gap: int = 45) -> dict:
    header, timestamps = {}, []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("["):
            cue = CUE.fullmatch(line)
            if cue is None:
                raise ValueError(f"Marca o texto no válido: {line!r}")
            timestamps.append(seconds(cue[1]))
        elif not timestamps and ": " in line:
            key, value = line.split(": ", 1)
            header[key] = value

    if not timestamps:
        raise ValueError("La transcripción no contiene marcas con texto")
    if timestamps != sorted(timestamps) or timestamps[-1] > duration:
        raise ValueError("Marcas desordenadas o fuera de la duración")

    boundaries = [0, *timestamps, duration]
    return {
        "video": header.get("Video ID"),
        "language": header.get("Language"),
        "captions": header.get("Captions"),
        "cues": len(timestamps),
        "first": clock(timestamps[0]),
        "last": clock(timestamps[-1]),
        "duration": clock(duration),
        "gaps": [
            {"from": clock(start), "to": clock(end), "seconds": end - start}
            for start, end in zip(boundaries, boundaries[1:])
            if end - start >= gap
        ],
    }
