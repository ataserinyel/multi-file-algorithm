from pathlib import Path

from multi_file_algorithm.duplicate_finder import find_duplicates


def test_find_duplicates(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("same data", encoding="utf-8")
    (tmp_path / "b.txt").write_text("same data", encoding="utf-8")
    (tmp_path / "c.txt").write_text("different data", encoding="utf-8")

    report = find_duplicates(tmp_path)

    assert report.scanned_files == 3
    assert len(report.duplicate_groups) == 1
    assert report.duplicate_file_count == 2
    grouped_paths = report.duplicate_groups[0].paths
    assert {path.name for path in grouped_paths} == {"a.txt", "b.txt"}


def test_find_duplicates_with_filters(tmp_path: Path) -> None:
    (tmp_path / "a.txt").write_text("same data", encoding="utf-8")
    (tmp_path / "b.txt").write_text("same data", encoding="utf-8")
    (tmp_path / "c.log").write_text("same data", encoding="utf-8")
    (tmp_path / "tiny.txt").write_text("x", encoding="utf-8")

    report = find_duplicates(tmp_path, min_size=2, extensions={".txt"})

    assert report.scanned_files == 2
    assert len(report.duplicate_groups) == 1
    assert {path.name for path in report.duplicate_groups[0].paths} == {"a.txt", "b.txt"}
