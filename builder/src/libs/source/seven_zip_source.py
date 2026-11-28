from pathlib import Path, PurePath, PurePosixPath
from posixpath import normpath
from tempfile import TemporaryDirectory

from py7zr import SevenZipFile
from py7zr.callbacks import ExtractCallback
from py7zr.helpers import get_sanitized_output_path
from py7zr.io import BytesIOFactory, HashIOFactory

from .abstract_source import AbstractSource, logger
from .package_file import PackageFile
from .source_file import SourceFile


class SevenZipSource(AbstractSource):
    """A 7z archive used as a source of input files."""

    def __init__(self, path: Path) -> None:
        super().__init__(path)
        self._files: dict[PurePosixPath, int] = {}
        self._sizes: dict[PurePosixPath, int] = {}

        with SevenZipFile(self.path, "r") as archive:
            for file in archive.files:
                if file.is_file:
                    entry = PurePosixPath(file.filename)
                    self._files[entry] = file.posix_mode or 0
                    self._sizes[entry] = file.uncompressed
            self._links = self._filter_links(self._read_links(archive))

    def list_files(self) -> list[SourceFile]:
        """Return available source files in path order."""
        paths = self._files.keys() | self._links.keys()
        return [SourceFile(self, path, self._links.get(path)) for path in sorted(paths)]

    def get_file(self, path: PurePath) -> SourceFile | None:
        """Return the archive file at the given path, or None."""
        entry = PurePosixPath(path)
        if entry in self._files or entry in self._links:
            return SourceFile(self, entry, self._links.get(entry))
        return None

    def get_file_mode(self, path: PurePath) -> int:
        """Return the mode stored for the archive entry."""
        return self._files.get(PurePosixPath(path), 0)

    def get_file_size(self, path: PurePath) -> int:
        """Return the uncompressed size of the archive entry in bytes."""
        return self._sizes.get(PurePosixPath(path), 0)

    def get_file_sha256(self, path: PurePath) -> str:
        """Return the hexadecimal SHA-256 digest of the archive entry."""
        name = path.as_posix()
        factory = HashIOFactory()
        with SevenZipFile(self.path, "r") as archive:
            archive.extract(targets=[name], factory=factory)
        return factory.get(name).read().hex()

    def extract_file(self, file: PurePath, path: Path) -> None:
        """Write the archive entry to the given filesystem path."""
        name = file.as_posix()
        with SevenZipFile(self.path, "r") as archive:
            factory = BytesIOFactory(archive.getinfo(name).uncompressed)
            archive.extract(targets=[name], factory=factory)
        path.write_bytes(factory.get(name).read())

    def extract_list(self, files: list[PackageFile], path: Path) -> None:
        """Extract the selected archive members to their package destinations."""
        path.mkdir(parents=True, exist_ok=True)
        targets = [file.resolve().path.as_posix() for file in files]

        with TemporaryDirectory(dir=path) as directory:
            temp = Path(directory)
            with SevenZipFile(self.path, "r") as archive:
                archive.extract(
                    temp,
                    targets=targets,
                    callback=SevenZipCallback(files, targets),
                )
            for file, member in zip(files, targets, strict=True):
                target = path / file.destination
                target.parent.mkdir(parents=True, exist_ok=True)
                get_sanitized_output_path(member, temp).replace(target)

    def _filter_links(
        self, links: dict[PurePosixPath, PurePosixPath]
    ) -> dict[PurePosixPath, PurePosixPath]:
        """Keep links whose chains end at an archive file."""
        result = {}
        for path, target in links.items():
            seen = {path}
            while target in links and target not in seen:
                seen.add(target)
                target = links[target]
            if target in self._files and target not in seen:
                result[path] = links[path]
        return result

    @staticmethod
    def _read_links(archive: SevenZipFile) -> dict[PurePosixPath, PurePosixPath]:
        """Read symbolic link targets from their archive entries."""
        members = [file for file in archive.files if file.is_symlink]
        if not members:
            return {}

        factory = BytesIOFactory(max(file.uncompressed for file in members))
        archive.extract(targets=[file.filename for file in members], factory=factory)
        links = {}
        for file in members:
            path = PurePosixPath(file.filename)
            data = factory.get(path.as_posix()).read()
            target = path.parent / PurePosixPath(
                data.decode("utf-8", errors="surrogateescape")
            )
            links[path] = PurePosixPath(normpath(target.relative_to(target.anchor)))
        return links


class SevenZipCallback(ExtractCallback):
    """Log progress for the selected members of a 7z archive."""

    def __init__(self, files: list[PackageFile], targets: list[str]) -> None:
        self._files = dict(zip(targets, files, strict=True))
        self._total = len(files)
        self._width = len(str(self._total))
        self._completed = 0

    def report_start_preparation(self) -> None:
        pass

    def report_start(self, processing_file_path: str, processing_bytes: str) -> None:
        pass

    def report_update(self, decompressed_bytes: str) -> None:
        pass

    def report_end(self, processing_file_path: str, wrote_bytes: str) -> None:
        file = self._files.pop(processing_file_path, None)
        if file is not None:
            self._completed += 1
            logger.info(
                "[%*d/%d] %s",
                self._width,
                self._completed,
                self._total,
                file.destination,
            )

    def report_warning(self, message: str) -> None:
        pass

    def report_postprocess(self) -> None:
        pass
