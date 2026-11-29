from ..source.package_file import PackageFile
from .locale_filter import LocaleFilter
from .server_filter import ServerFilter


class DataFilter:
    """Select shared files for the data package."""

    _SERVER_FILTER = ServerFilter()
    _LOCALE_FILTER = LocaleFilter()

    def __call__(self, file: PackageFile) -> bool:
        return not (self._SERVER_FILTER(file) or self._LOCALE_FILTER(file))
