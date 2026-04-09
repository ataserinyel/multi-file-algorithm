from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from .hashing import sha256_file
from .scanner import FileInfo, scan_files


def group_by_size(files: list[FileInfo]) -> dict[int, list[FileInfo]]:
    groups: dict[int, list[FileInfo]] = defaultdict(list)
    for file_info in files:
        groups[file_info.size].append(file_info)
    return groups


@dataclass(frozen=True)
class DuplicateGroup:
    file_hash: str
    size: int
    paths: list[Path]


@dataclass(frozen=True)
class DuplicateReport:
    scanned_files: int
    duplicate_groups: list[DuplicateGroup]

    @property
    def duplicate_file_count(self) -> int:
        return sum(len(group.paths) for group in self.duplicate_groups)

    @property
    def wasted_bytes(self) -> int:
        return sum((len(group.paths) - 1) * group.size for group in self.duplicate_groups)


def find_duplicates(
    root: Path,
    *,
    min_size: int = 0,
    extensions: set[str] | None = None,
    include_hidden: bool = False,
) -> DuplicateReport:
    """
    Find duplicate files in three stages:
    1. Scan all files
    2. Group by file size
    3. Hash only size-colliding files
    """
    files = list(
        scan_files(
            root,
            min_size=min_size,
            extensions=extensions,
            include_hidden=include_hidden,
        )
    )
    size_groups = group_by_size(files)
    hash_groups: dict[str, list[FileInfo]] = defaultdict(list)

    for same_size_files in size_groups.values():
        if len(same_size_files) < 2:
            continue
        for file_info in same_size_files:
            file_hash = sha256_file(file_info.path)
            hash_groups[file_hash].append(file_info)

    duplicate_groups = [
        DuplicateGroup(
            file_hash=file_hash,
            size=file_infos[0].size,
            paths=sorted((file_info.path for file_info in file_infos), key=lambda path: str(path)),
        )
        for file_hash, file_infos in hash_groups.items()
        if len(file_infos) > 1
    ]
    duplicate_groups.sort(key=lambda group: (-len(group.paths), -group.size, group.file_hash))

    return DuplicateReport(
        scanned_files=len(files),
        duplicate_groups=duplicate_groups,
    )
