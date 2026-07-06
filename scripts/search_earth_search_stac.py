"""Search Element84 Earth Search STAC for Sentinel-2 L2A COG candidates.

This gives GeoFlood-AI a no-login metadata search route in addition to
Copernicus Data Space and Google Earth Engine.
"""

from __future__ import annotations

from pathlib import Path
import argparse
import json
import sys
import urllib.request


ROOT = Path(__file__).resolve().parents[1]
STAC_SEARCH_URL = "https://earth-search.aws.element84.com/v1/search"


def search_window(label: str, bbox: list[float], datetime_range: str, max_cloud: float, limit: int) -> dict:
    payload = {
        "collections": ["sentinel-2-l2a"],
        "bbox": bbox,
        "datetime": datetime_range,
        "limit": limit,
        "query": {"eo:cloud_cover": {"lt": max_cloud}},
    }
    request = urllib.request.Request(
        STAC_SEARCH_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        data = json.load(response)

    candidates = []
    features = sorted(
        data.get("features", []),
        key=lambda feature: feature.get("properties", {}).get("eo:cloud_cover")
        if feature.get("properties", {}).get("eo:cloud_cover") is not None
        else 999,
    )
    for feature in features:
        assets = feature.get("assets", {})
        candidates.append(
            {
                "id": feature.get("id"),
                "datetime": feature.get("properties", {}).get("datetime"),
                "cloud_cover": feature.get("properties", {}).get("eo:cloud_cover"),
                "mgrs_tile": feature.get("properties", {}).get("grid:code"),
                "assets": {
                    name: assets[name]["href"]
                    for name in ["green", "red", "nir", "swir16", "scl", "visual", "thumbnail"]
                    if name in assets
                },
            }
        )
    return {"label": label, "datetime": datetime_range, "candidates": candidates}


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default=str(ROOT / "docs" / "earth_search_inventory.json"))
    parser.add_argument("--max-cloud", type=float, default=90.0)
    parser.add_argument("--limit", type=int, default=30)
    args = parser.parse_args()

    bbox = [113.55, 34.65, 113.75, 34.85]
    result = {
        "source": "Element84 Earth Search STAC",
        "api": STAC_SEARCH_URL,
        "collection": "sentinel-2-l2a",
        "bbox": bbox,
        "note": "High-cloud candidates are retained so the data path remains auditable even when ideal low-cloud scenes are unavailable.",
        "windows": [
            search_window("before", bbox, "2021-06-01T00:00:00Z/2021-07-16T23:59:59Z", args.max_cloud, args.limit),
            search_window("after", bbox, "2021-07-24T00:00:00Z/2021-08-10T23:59:59Z", args.max_cloud, args.limit),
        ],
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Earth Search inventory written to: {output}")
    for window in result["windows"]:
        print(f"{window['label']}: {len(window['candidates'])} candidates")
        for item in window["candidates"][:5]:
            print(f"- {item['id']} | {item['datetime']} | cloud={item['cloud_cover']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
