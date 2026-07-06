"""Generate static demo assets for the submission page."""

from __future__ import annotations

from pathlib import Path
import json
import sys

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from geoflood.core import analyze_case, list_cases
from geoflood.sample_data import build_demo_case


def add_title(image: Image.Image, title: str) -> Image.Image:
    canvas = Image.new("RGB", (image.width, image.height + 36), "white")
    canvas.paste(image, (0, 36))
    draw = ImageDraw.Draw(canvas)
    draw.text((12, 10), title, fill=(20, 20, 20))
    return canvas


def main() -> None:
    processed = ROOT / "data" / "processed"
    cases = list_cases(processed)
    if not cases:
        build_demo_case(processed)
        cases = list_cases(processed)

    preferred = "Zhengzhou 2021 real Sentinel-2 Earth Search COG"
    if preferred in cases:
        case_name, case_path = preferred, cases[preferred]
    else:
        case_name, case_path = next(iter(cases.items()))
    result = analyze_case(case_path)
    output = ROOT / "assets" / "demo"
    output.mkdir(parents=True, exist_ok=True)

    before = add_title(Image.fromarray(result.before_rgb), "Before image")
    after = add_title(Image.fromarray(result.after_rgb), "After image")
    change = add_title(Image.fromarray(result.change_map), "Flood change map")

    width = before.width + after.width + change.width
    height = max(before.height, after.height, change.height)
    contact = Image.new("RGB", (width, height), "white")
    x = 0
    for image in [before, after, change]:
        contact.paste(image, (x, 0))
        x += image.width

    contact_path = output / "geoflood_demo_contact_sheet.png"
    stats_path = output / "geoflood_demo_stats.json"
    report_path = output / "geoflood_demo_report.txt"

    contact.save(contact_path)
    stats_path.write_text(json.dumps(result.stats, ensure_ascii=False, indent=2), encoding="utf-8")
    report_path.write_text(result.report, encoding="utf-8")

    print(f"Case: {case_name}")
    print(f"Contact sheet: {contact_path}")
    print(f"Stats: {stats_path}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()
