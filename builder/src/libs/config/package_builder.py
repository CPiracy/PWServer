from collections.abc import Callable
from pathlib import Path

from ..source.package_file import PackageFile
from .config import Config


class PackageBuilder:
    """Prepare a package build tree from a saved config."""

    _BINARY_EXCEPTIONS = ("clsconfig", "filters", "gamedata")

    _BINARY_MODE = 0o755
    _DEFAULT_MODE = 0o644

    def __init__(self, config: Config, filter: Callable[[PackageFile], bool]) -> None:
        self._config = config
        self._filter = filter

    def install(self, output: Path) -> None:
        """Install the selected files and set their package permissions."""
        config = self._config.filter(self._filter)
        config.extract(output)

        for file in config.files:
            path = output / file.destination
            self._set_mode(path)

    def _set_mode(self, path: Path) -> None:
        """Apply package permissions to an installed file."""
        if self._is_binary(path):
            path.chmod(self._BINARY_MODE)
        else:
            path.chmod(self._DEFAULT_MODE)

    def _is_binary(self, path: Path) -> bool:
        """Return whether the installed file should be executable."""
        return (
            not path.suffix
            and path.name not in self._BINARY_EXCEPTIONS
            and path.stat().st_size > 0
        )
