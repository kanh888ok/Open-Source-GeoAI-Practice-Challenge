"""Download public STAC thumbnail reference assets for the Zhengzhou case."""

from __future__ import annotations

from pathlib import Path
import json
import sys
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
INVENTORY = ROOT / "docs" / "earth_search_inventory.json"
OUTPUT = ROOT / "data" / "real_reference" / "earth_search_zhengzhou"


def best_candidate(window: dict, preferred_tile: str | None = None) -> dict:
    candidates = window.get("candidates", [])
    if not candidates:
        raise ValueError(f"No candidates for {window.get('label')}")
    def rank(item: dict) -> tuple[int, float]:
        tile_penalty = 0 if preferred_tile and item.get("mgrs_tile") == preferred_tile else 1
        cloud = item.get("cloud_cover") if item.get("cloud_cover") is not None else 999
        return tile_penalty, float(cloud)
    return sorted(candidates, key=rank)[0]


def download(url: str, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=60) as response:
        output.write_bytes(response.read())


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not INVENTORY.exists():
        raise FileNotFoundError("Run scripts/search_earth_search_stac.py first.")

    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    windows = inventory.get("windows", [])
    before_tiles = {item.get("mgrs_tile") for item in windows[0].get("candidates", [])} if windows else set()
    after_tiles = {item.get("mgrs_tile") for item in windows[1].get("candidates", [])} if len(windows) > 1 else set()
    common_tiles = [tile for tile in before_tiles & after_tiles if tile]
    preferred_tile = sorted(common_tiles)[0] if common_tiles else None

    selected = {}
    for window in windows:
        candidate = best_candidate(window, preferred_tile)
        label = window["label"]
        selected[label] = candidate
        thumbnail = candidate.get("assets", {}).get("thumbnail")
        if thumbnail:
            download(thumbnail, OUTPUT / f"{label}_{candidate['id']}_thumbnail.jpg")

    (OUTPUT / "selected_reference_assets.json").write_text(
        json.dumps(
            {
                "source": inventory.get("source"),
                "api": inventory.get("api"),
                "bbox": inventory.get("bbox"),
                "selected": selected,
                "note": "Reference thumbnails are real Sentinel-2 L2A STAC assets. Analytical demo still uses .npz arrays until COG bands are exported or read in a Rasterio/GDAL environment.",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Reference assets written to: {OUTPUT}")
    for label, candidate in selected.items():
        print(f"{label}: {candidate['id']} cloud={candidate.get('cloud_cover')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
