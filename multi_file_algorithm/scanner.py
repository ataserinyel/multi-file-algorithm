from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class FileInfo:
    path: Path
    size: int


def scan_files(
    root: Path,
    *,
    min_size: int = 0,
    extensions: set[str] | None = None,
    include_hidden: bool = False,
) -> Iterable[FileInfo]:
    """Yield regular files under the given root directory."""
    for path in root.rglob("*"):
        if not path.is_file():
            continue

        if not include_hidden and any(part.startswith(".") for part in path.parts):
            continue

        if extensions is not None and path.suffix.lower() not in extensions:
            continue

        size = path.stat().st_size
        if size < min_size:
            continue

        yield FileInfo(path=path, size=size)
