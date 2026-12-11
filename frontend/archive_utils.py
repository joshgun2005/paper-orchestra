"""Helpers for exporting a LaTeX source bundle with the PaperOrchestra skill guide."""

from __future__ import annotations

import os
import zipfile
from pathlib import Path
from typing import BinaryIO, Iterable


SKILL_PATH = Path(__file__).resolve().parents[1] / "SKILL.md"


def write_latex_source_zip(
    latex_directory: str | os.PathLike[str],
    output: str | os.PathLike[str] | BinaryIO,
    *,
    final_tex_path: str | os.PathLike[str] | None = None,
    excluded_paths: Iterable[str] = (),
) -> None:
    """Write a LaTeX source ZIP and always place ``SKILL.md`` at its root.

    ``output`` may be a filesystem path or a binary file-like object such as
    ``io.BytesIO``. When ``final_tex_path`` is supplied, it is archived as
    ``main.tex``; an existing root-level ``main.tex`` is replaced. Paths in
    ``excluded_paths`` are matched against ZIP-relative POSIX paths.
    """
    source_directory = Path(latex_directory)
    if not source_directory.is_dir():
        raise FileNotFoundError(
            f"LaTeX source directory not found: {source_directory}"
        )
    if not SKILL_PATH.is_file():
        raise FileNotFoundError(
            f"PaperOrchestra skill guide not found: {SKILL_PATH}"
        )

    final_tex = Path(final_tex_path) if final_tex_path is not None else None
    if final_tex is not None and not final_tex.is_file():
        raise FileNotFoundError(f"Final TeX source not found: {final_tex}")

    excluded = set(excluded_paths)
    with zipfile.ZipFile(
        output, mode="w", compression=zipfile.ZIP_DEFLATED
    ) as archive:
        for source_path in sorted(source_directory.rglob("*")):
            if not source_path.is_file():
                continue

            archive_path = source_path.relative_to(source_directory).as_posix()
            if archive_path in excluded or archive_path == "SKILL.md":
                continue
            if final_tex is not None and archive_path == "main.tex":
                continue
            archive.write(source_path, archive_path)

        if final_tex is not None:
            archive.write(final_tex, "main.tex")
        archive.write(SKILL_PATH, "SKILL.md")
