"""Generate a standalone offline HTML report for reviewers."""

from __future__ import annotations

from pathlib import Path
import html
import json
import sys


ROOT = Path(__file__).resolve().parents[1]
ASSETS_DIR = ROOT / "assets" / "demo"
OUTPUT = ROOT / "assets" / "report" / "geoflood_offline_report.html"


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    stats_path = ASSETS_DIR / "geoflood_demo_stats.json"
    report_path = ASSETS_DIR / "geoflood_demo_report.txt"
    contact_sheet = Path("..") / "demo" / "geoflood_demo_contact_sheet.png"
    stats = json.loads(stats_path.read_text(encoding="utf-8")) if stats_path.exists() else {}
    report = read_text(report_path)

    rows = "\n".join(
        f"<tr><th>{html.escape(str(key))}</th><td>{html.escape(json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else str(value))}</td></tr>"
        for key, value in stats.items()
        if key != "method_comparison"
    )
    comparison_rows = "\n".join(
        f"<tr><td>{html.escape(method)}</td><td>{values.get('before_threshold')}</td><td>{values.get('after_threshold')}</td><td>{values.get('new_water_area_km2')}</td><td>{values.get('change_ratio')}</td></tr>"
        for method, values in stats.get("method_comparison", {}).items()
    )

    html_doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>GeoFlood-AI Offline Report</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 32px; color: #18212f; line-height: 1.5; }}
    h1, h2 {{ color: #10233f; }}
    img {{ max-width: 100%; border: 1px solid #d8dee8; }}
    table {{ border-collapse: collapse; width: 100%; margin: 16px 0 28px; }}
    th, td {{ border: 1px solid #d8dee8; padding: 8px 10px; text-align: left; vertical-align: top; }}
    th {{ background: #f3f6fb; width: 240px; }}
    .note {{ background: #f7fafc; border-left: 4px solid #3366cc; padding: 12px 16px; }}
    pre {{ white-space: pre-wrap; background: #f6f8fb; padding: 16px; border: 1px solid #d8dee8; }}
  </style>
</head>
<body>
  <h1>GeoFlood-AI Offline Report</h1>
  <p class="note">This standalone report summarizes the bundled runnable demo case. The repository also includes scripts for replacing the demo arrays with real Sentinel-2 exports.</p>
  <h2>Visual Output</h2>
  <img src="{contact_sheet.as_posix()}" alt="GeoFlood-AI before after change map">
  <h2>Automatic Report</h2>
  <pre>{html.escape(report)}</pre>
  <h2>Statistics</h2>
  <table>{rows}</table>
  <h2>Method Comparison</h2>
  <table>
    <tr><th>Method</th><th>Before threshold</th><th>After threshold</th><th>New water km2</th><th>Ratio</th></tr>
    {comparison_rows}
  </table>
  <h2>How To Reproduce</h2>
  <pre>python scripts/generate_sample_data.py
python app.py
python scripts/submission_check.py</pre>
</body>
</html>
"""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(html_doc, encoding="utf-8")
    print(f"Offline report written to: {OUTPUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
