"""Generate GeoFlood-AI demo data and preview outputs."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from geoflood.core import analyze_case
from geoflood.sample_data import build_demo_case


def main() -> None:
    case_path = build_demo_case(ROOT / "data" / "processed")
    result = analyze_case(case_path)
    print(f"Generated case: {case_path}")
    print(f"Generated result package: {result.package_path}")
    print(result.report)


if __name__ == "__main__":
    main()
