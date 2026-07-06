"""Search Copernicus Data Space public catalog for Sentinel-2 L2A candidates."""

from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request


CATALOG_URL = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
ZHENGZHOU_BBOX_WKT = (
    "POLYGON((113.55 34.65,113.75 34.65,113.75 34.85,"
    "113.55 34.85,113.55 34.65))"
)


def search(label: str, start: str, end: str, top: int = 10) -> list[dict]:
    filter_text = (
        "Collection/Name eq 'SENTINEL-2' and "
        "contains(Name,'MSIL2A') and "
        f"ContentDate/Start ge {start}T00:00:00.000Z and "
        f"ContentDate/Start le {end}T23:59:59.999Z and "
        f"OData.CSC.Intersects(area=geography'SRID=4326;{ZHENGZHOU_BBOX_WKT}')"
    )
    params = {
        "$filter": filter_text,
        "$top": str(top),
        "$orderby": "ContentDate/Start asc",
    }
    url = CATALOG_URL + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as response:
        data = json.load(response)
    products = data.get("value", [])
    print(f"\n{label}: {len(products)} candidates")
    for item in products:
        print(f"- {item.get('Name')}")
        print(f"  Id: {item.get('Id')}")
        print(f"  Start: {item.get('ContentDate', {}).get('Start')}")
        print(f"  S3Path: {item.get('S3Path')}")
    return products


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    search("before", "2021-07-01", "2021-07-16", top=6)
    search("after", "2021-07-24", "2021-08-10", top=6)


if __name__ == "__main__":
    main()
