from collections.abc import Callable
from pathlib import Path

from ..source.package_file import PackageFile
from .config import Config
from .ini_editor import IniEditor


class PackageBuilder:
    """Prepare a package build tree from a saved config."""

    _BINARY_EXCEPTIONS = ("clsconfig", "filters", "gamedata")
    _CONFIG_SUFFIXES = (".conf", ".xml")

    _BINARY_MODE = 0o755
    _CONFIG_MODE = 0o644
    _DATA_MODE = 0o644

    def __init__(self, config: Config, filter: Callable[[PackageFile], bool]) -> None:
        self._config = config
        self._filter = filter

    def install(self, output: Path) -> None:
        """Install the selected files, modify configs, and set permissions."""
        config = self._config.filter(self._filter)
        config.extract(output)

        ini_editor = IniEditor(output)
        for file in config.files:
            ini_editor.apply(file)
            self._set_mode(output / file.destination)

    def _set_mode(self, path: Path) -> None:
        """Apply package permissions to an installed file."""
        if self._is_binary(path):
            path.chmod(self._BINARY_MODE)
        elif self._is_config(path):
            path.chmod(self._CONFIG_MODE)
        else:
            path.chmod(self._DATA_MODE)

    def _is_binary(self, path: Path) -> bool:
        """Return whether the installed file should be executable."""
        return (
            not path.suffix
            and path.name not in self._BINARY_EXCEPTIONS
            and path.stat().st_size > 0
        )

    def _is_config(self, path: Path) -> bool:
        """Return whether the installed file is a configuration file."""
        return path.suffix in self._CONFIG_SUFFIXES

    def _is_data(self, path: Path) -> bool:
        """Return whether the installed file is treated as data."""
        return not self._is_binary(path) and not self._is_config(path)
