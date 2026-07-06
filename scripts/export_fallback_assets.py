"""Export PNG + JSON fallback assets for ModelScope Studio."""

from pathlib import Path
import argparse
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from geoflood.export import export_png_json_fallback


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--case",
        default=str(ROOT / "data" / "processed" / "zhengzhou_2021_flood_demo.npz"),
        help="Path to a GeoFlood-AI .npz case",
    )
    parser.add_argument(
        "--output",
        default=str(ROOT / "data" / "fallback" / "zhengzhou_2021_flood_demo"),
        help="Output directory for PNG/JSON fallback assets",
    )
    args = parser.parse_args()
    output = export_png_json_fallback(args.case, args.output)
    print(f"Fallback assets written to: {output}")


if __name__ == "__main__":
    main()
