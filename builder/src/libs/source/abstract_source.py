from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from pathlib import Path, PurePath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .package_file import PackageFile
    from .source_file import SourceFile

logger = logging.getLogger("source.extract")


class AbstractSource(ABC):
    """A source of input files for the package builder."""

    def __init__(self, path: Path) -> None:
        self._path = path.resolve(strict=True)

    @property
    def path(self) -> Path:
        """Return the resolved path to the source."""
        return self._path

    @abstractmethod
    def list_files(self) -> list[SourceFile]:
        """Return the files available in the source."""

    @abstractmethod
    def get_file(self, path: PurePath) -> SourceFile | None:
        """Return the source file at the given path, or None if it is unavailable."""

    @abstractmethod
    def get_file_mode(self, path: PurePath) -> int:
        """Return the mode of the file at the given path."""

    @abstractmethod
    def get_file_size(self, path: PurePath) -> int:
        """Return the size of the file at the given path in bytes."""

    @abstractmethod
    def get_file_sha256(self, path: PurePath) -> str:
        """Return the hexadecimal SHA-256 digest of the file at this path."""

    @abstractmethod
    def extract_file(self, file: PurePath, path: Path) -> None:
        """Write the source entry to the given filesystem path."""

    def extract_list(self, files: list[PackageFile], path: Path) -> None:
        """Extract the selected files under path."""
        total = len(files)
        width = len(str(total))
        for index, file in enumerate(files, start=1):
            file.extract(path)
            logger.info("[%*d/%d] %s", width, index, total, file.destination)
