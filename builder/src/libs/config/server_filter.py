from ..source.package_file import PackageFile
from .data_filter import DataFilter
from .locale_filter import LocaleFilter


class ServerFilter:
    """Select files for the server package."""

    _DATA_FILTER = DataFilter()
    _LOCALE_FILTER = LocaleFilter()

    def __call__(self, file: PackageFile) -> bool:
        return not self._DATA_FILTER(file) and not self._LOCALE_FILTER(file)
