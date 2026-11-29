from pathlib import Path
from typing import ClassVar

from configupdater import ConfigUpdater

from ..source.package_file import PackageFile


class IniEditor:
    """Apply configured INI edits to installed package files."""

    _PW_CONFIGS: ClassVar[dict[str, dict[str, dict[str, str | None] | None]]] = {}

    def __init__(self, output: Path) -> None:
        self._output = output

    def apply(self, file: PackageFile) -> None:
        """Apply INI updates and removals for the file's package destination."""
        path = file.destination.as_posix()
        if path not in self._PW_CONFIGS:
            return

        config = ConfigUpdater(delimiters=("="))
        config.read(self._output / path, encoding="utf-8")

        for section, options in self._PW_CONFIGS[path].items():
            if options is None:
                config.remove_section(section)
                continue

            for key, value in options.items():
                if value is None:
                    if config.has_section(section):
                        config.remove_option(section, key)
                    continue

                option = config[section][key]
                if option.value != value:
                    option.value = value

        config.update_file()
