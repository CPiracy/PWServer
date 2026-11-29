from ..source.package_file import PackageFile


class DataFilter:
    """Select shared files for the data package."""

    _NAMES = "filters"
    _SUFFIXES = (
        ".bht",
        ".clt",
        ".dhmap",
        ".hmap",
        ".nmd",
        ".octr",
        ".rmap",
        ".sev",
        ".txt",
        ".wmap",
    )

    _DATA_CONFIGS = "gamed/**/*.conf"
    _SERVER_CONFIGS = "gamed/g*.conf"

    def __call__(self, file: PackageFile) -> bool:
        path = file.destination
        return (
            path.name in self._NAMES
            or path.suffix in self._SUFFIXES
            or (
                path.full_match(self._DATA_CONFIGS)
                and not path.full_match(self._SERVER_CONFIGS)
            )
        )
