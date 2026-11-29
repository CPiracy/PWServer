from ..source.package_file import PackageFile


class LocaleFilter:
    """Select files for the locale package."""

    def __call__(self, file: PackageFile) -> bool:
        return file.destination.suffix == ".data"
