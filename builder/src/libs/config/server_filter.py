import re

from ..source.package_file import PackageFile


class ServerFilter:
    """Select files for the server package."""

    _SUFFIXES = ("", ".conf", ".lua", ".sql", ".xml")
    _LIBRARIES = re.compile(r".+\.so(\.\d+)*")

    def __call__(self, file: PackageFile) -> bool:
        path = file.destination
        return path.suffix in self._SUFFIXES or bool(
            self._LIBRARIES.fullmatch(path.name)
        )
