import sys
from itertools import groupby
from pathlib import Path, PurePath
from typing import Annotated

import typer
from rich.pager import SystemPager

from src.libs.config.config import Config
from src.libs.config.config_builder import ConfigBuilder
from src.libs.config.data_filter import DataFilter
from src.libs.config.locale_filter import LocaleFilter
from src.libs.config.package_builder import PackageBuilder
from src.libs.config.server_filter import ServerFilter
from src.libs.source.package_file import PackageFile
from src.libs.source.source_file import SourceFile

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    options_metavar="",
)


def _pagination(lines: list[str]) -> None:
    """Print the styled preview through a pager when needed."""
    text = "\n".join(lines)
    terminal = sys.stdout.isatty()
    if terminal and sys.stdin.isatty() and len(lines) > typer.get_terminal_size().lines:
        SystemPager().show(text + "\n")
    else:
        typer.echo(text, nl=bool(lines), color=terminal)


def _glob(path: PurePath, mask: str) -> bool:
    """Match a name glob or a full path glob."""
    return (
        path.full_match(mask, case_sensitive=True)
        if "/" in mask
        else path.match(mask, case_sensitive=True)
    )


@app.command(options_metavar="")
def config(
    sources: Annotated[
        list[Path],
        typer.Argument(help="Directories, ZIP/7z/TAR archives, or VMDK disk images."),
    ],
    output: Annotated[
        Path, typer.Option("--output", help="Output configuration file.")
    ] = Path("config.json"),
    batch: Annotated[
        bool, typer.Option("--batch", help="Non-interactive mode without prompting.")
    ] = False,
    sha256: Annotated[
        bool,
        typer.Option("--sha256", help="Compare SHA-256 hashes of equal-size files."),
    ] = False,
    include: Annotated[
        bool, typer.Option("--include", help="Show included files.")
    ] = False,
    exclude: Annotated[
        bool, typer.Option("--exclude", help="Show excluded files.")
    ] = False,
    show: Annotated[
        list[str] | None,
        typer.Option("--show", help="Show matching preview paths."),
    ] = None,
    hide: Annotated[
        list[str] | None,
        typer.Option("--hide", help="Hide matching preview paths."),
    ] = None,
) -> None:
    """Create a package build configuration."""
    builder = ConfigBuilder(sources, batch=batch, sha256=sha256)
    result = builder.build()

    if not (include or exclude):
        result.save(output)
        return

    files: list[SourceFile] = []
    if include:
        files.extend(builder.included)
    if exclude:
        files.extend(builder.excluded)

    if show:
        files = [file for file in files if any(_glob(file.path, mask) for mask in show)]
    if hide:
        files = [
            file for file in files if not any(_glob(file.path, mask) for mask in hide)
        ]

    lines: list[str] = []
    files.sort(key=lambda file: (file.source.path, str(file.path)))
    for source, group in groupby(files, key=lambda file: file.source.path):
        lines.append(str(source))
        for file in group:
            if isinstance(file, PackageFile):
                path = typer.style(file.path, fg=typer.colors.GREEN)
                line = f"{path} -> {file.destination}"
            else:
                line = typer.style(file.path, fg=typer.colors.RED)
            lines.append(f"  {line}")
    _pagination(lines)


@app.command(options_metavar="")
def server(
    output: Annotated[Path, typer.Argument(help="Destination directory.")],
    path: Annotated[
        Path, typer.Option("--config", help="Package build configuration file.")
    ] = Path("config.json"),
) -> None:
    """Extract files for the server package."""
    PackageBuilder(Config.load(path), filter=ServerFilter()).install(output)


@app.command(options_metavar="")
def data(
    output: Annotated[Path, typer.Argument(help="Destination directory.")],
    path: Annotated[
        Path, typer.Option("--config", help="Package build configuration file.")
    ] = Path("config.json"),
) -> None:
    """Extract files for the shared data package."""
    PackageBuilder(Config.load(path), filter=DataFilter()).install(output)


@app.command(options_metavar="")
def locale(
    output: Annotated[Path, typer.Argument(help="Destination directory.")],
    path: Annotated[
        Path, typer.Option("--config", help="Package build configuration file.")
    ] = Path("config.json"),
) -> None:
    """Extract files for the locale package."""
    PackageBuilder(Config.load(path), filter=LocaleFilter()).install(output)


@app.callback()
def main() -> None:
    """Prepare Perfect World server and game data files for Debian packaging."""


if __name__ == "__main__":
    app(prog_name=sys.argv[0])
