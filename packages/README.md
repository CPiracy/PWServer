# PWServer Debian Packages

## How to Use

Install `dpkg-dev`, `debhelper` with compatibility level 13 support, and [uv](https://docs.astral.sh/uv/getting-started/installation/).
Run the following commands from the repository root on Linux or WSL.

### Data

The build uses `builder/config.json`. To create it, pass the build helper a path to a directory or archive with the game files.

```bash
uv --directory builder run build config /path/to/source
```

Build the package.

```bash
dpkg-buildpackage --build=binary --no-sign perfect-world-data
```

After `dpkg-deb` prints `building package`, compression can take 10–30 minutes.

To use a different manifest, pass its absolute path.

```bash
CONFIG_JSON="/path/to/config.json" \
  dpkg-buildpackage --build=binary --no-sign perfect-world-data
```

The `.deb` is written to `packages/`. Commands to inspect output size, metadata, and contents.

```bash
dpkg-deb --info perfect-world-data_*_all.deb
dpkg-deb --contents perfect-world-data_*_all.deb
```
