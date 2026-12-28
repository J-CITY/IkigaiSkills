"""Report installed content bytes using IkigaiEngine's platform selection rules."""

import argparse
import heapq
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "utils" / "assets"))

from content_packs import PLATFORMS, asset_files, read_packs, select_packs


def report(platform: str, limit: int) -> None:
    packs = read_packs(ROOT)
    groups = [(ROOT / "assets" / name, "base") for name in ("engine", "game")]
    for name in select_packs(packs, platform):
        platforms = packs[name]["platforms"]
        source = "platform" if platform in platforms or "*" in platforms else "requires"
        groups.append((ROOT / "assets_packs" / name, source))

    largest = []
    totals = []
    for directory, source in groups:
        size = 0
        count = 0
        for path in asset_files(directory):
            length = path.stat().st_size
            size += length
            count += 1
            item = (length, path.relative_to(ROOT).as_posix())
            if len(largest) < limit:
                heapq.heappush(largest, item)
            else:
                heapq.heappushpop(largest, item)
        if not directory.is_dir():
            source += " (missing)"
        elif source != "base" and count == 1:
            source += " (manifest only)"
        totals.append((size, directory.relative_to(ROOT).as_posix(), source))

    print(f"{platform} | installed content, uncompressed bytes")
    for size, name, source in sorted(totals, reverse=True):
        print(f"{size:>15}  {name}  [{source}]")
    print(f"{sum(size for size, _, _ in totals):>15}  TOTAL")
    print("Largest files")
    for size, path in sorted(largest, reverse=True):
        print(f"{size:>15}  {path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("platform", choices=PLATFORMS)
    parser.add_argument("--top", type=int, default=10, help="number of largest files")
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be positive")
    try:
        report(args.platform, args.top)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
