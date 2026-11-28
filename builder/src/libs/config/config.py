from __future__ import annotations

import json
import logging
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path, PurePath, PurePosixPath

from ..source.abstract_source import AbstractSource, logger
from ..source.package_file import PackageFile
from ..source.source_factory import SourceFactory
from ..source.source_file import SourceFile


class Config:
    """The selected files and their destinations in the package."""

    def __init__(self, files: list[PackageFile]) -> None:
        self.files = files

    def save(self, path: Path) -> None:
        """Save the package destinations grouped by source path."""
        sources: defaultdict[str, dict[str, str]] = defaultdict(dict)
        for file in self.files:
            sources[str(file.source.path)][str(file.path)] = str(file.destination)
        path.write_text(json.dumps(sources, indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> Config:
        """Load the selected file paths and their package destinations."""
        sources = json.loads(path.read_text(encoding="utf-8"))
        source_factory = SourceFactory()
        files = []
        for source_path, entries in sources.items():
            source = source_factory.create(Path(source_path))
            for entry_path, destination in entries.items():
                entry = PurePath(entry_path)
                source_file = source.get_file(entry) or SourceFile(source, entry)
                files.append(PackageFile(source_file, PurePosixPath(destination)))
        return cls(files)

    def filter(self, func: Callable[[PackageFile], bool]) -> Config:
        """Return a config with the matching package files in order."""
        return Config([file for file in self.files if func(file)])

    def extract(self, path: Path) -> None:
        """Extract the selected files to their destinations, grouped by source."""
        if not logger.hasHandlers():
            logger.setLevel(logging.INFO)
            logger.addHandler(logging.StreamHandler())
            logger.propagate = False

        total = len(self.files)
        logger.info("Extracting %d files to %s", total, path)
        sources: defaultdict[AbstractSource, list[PackageFile]] = defaultdict(list)
        for file in self.files:
            sources[file.source].append(file)
        for source, files in sources.items():
            source.extract_list(files, path)
        logger.info("Extracted %d files to %s", total, path)
