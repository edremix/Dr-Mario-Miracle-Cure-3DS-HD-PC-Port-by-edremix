"""Compare a Citra texture dump with a custom texture pack, honoring skip_mipmap."""
import argparse
import json
from pathlib import Path
import re

MIP = re.compile(r"_mip(\d+)\.png$", re.IGNORECASE)


def png_names(folder):
    if not folder.is_dir():
        raise FileNotFoundError(folder)
    return {path.name.casefold(): path.name for path in folder.iterdir()
            if path.is_file() and path.suffix.casefold() == ".png"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", required=True, type=Path,
                        help="Citra dump/textures/<title-id> folder")
    parser.add_argument("--pack", required=True, type=Path,
                        help="custom texture pack folder containing pack.json")
    args = parser.parse_args()

    metadata = json.loads((args.pack / "pack.json").read_text(encoding="utf-8"))
    skip_mipmap = bool(metadata.get("options", {}).get("skip_mipmap", False))
    dump = png_names(args.dump)
    pack = png_names(args.pack)

    def active(name):
        match = MIP.search(name)
        return not skip_mipmap or match is None or int(match.group(1)) == 0

    active_dump = {key: name for key, name in dump.items() if active(name)}
    missing = sorted(name for key, name in active_dump.items() if key not in pack)
    ignored_mips = sorted(name for name in dump.values() if not active(name))

    print(f"Dump PNGs: {len(dump)}")
    print(f"Pack PNGs: {len(pack)}")
    print(f"Active dump PNGs: {len(active_dump)}")
    print(f"Skipped mip PNGs: {len(ignored_mips)}" if skip_mipmap
          else "Skipped mip PNGs: 0 (pack does not skip mipmaps)")
    print(f"Missing active replacements: {len(missing)}")
    for name in missing:
        print(f"  {name}")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
