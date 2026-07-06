"""Check whether the GeoFlood-AI repository has required submission assets."""

from __future__ import annotations

from pathlib import Path
import json
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = [
    "README.md",
    "LICENSE",
    "requirements.txt",
    "requirements-notebook.txt",
    "app.py",
    "platform_check.md",
    "docs/data_inventory.md",
    "docs/method.md",
    "docs/gee_export_guide.md",
    "docs/submission_summary.md",
    "notebooks/GeoFlood_AI_Reproducible_Workflow.ipynb",
    "src/geoflood/core.py",
    "src/geoflood/export.py",
    "src/geoflood/sample_data.py",
    "scripts/generate_sample_data.py",
    "scripts/search_copernicus_products.py",
    "scripts/search_earth_search_stac.py",
    "scripts/download_stac_reference_assets.py",
    "scripts/build_npz_from_arrays.py",
    "scripts/build_npz_from_earth_search_cogs.py",
    "scripts/export_fallback_assets.py",
    "scripts/generate_demo_assets.py",
    "scripts/generate_offline_report.py",
    "scripts/create_submission_package.py",
    "docs/modelscope_release_checklist.md",
    "docs/completion_audit.md",
    "docs/modelscope_listing.md",
    "docs/demo_video_script.md",
    "docs/screenshot_checklist.md",
]


def run_command(args: list[str]) -> tuple[bool, str]:
    completed = subprocess.run(
        args,
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
    )
    return completed.returncode == 0, completed.stdout


def check_files() -> list[str]:
    errors: list[str] = []
    for relative in REQUIRED_FILES:
        path = ROOT / relative
        if not path.exists():
            errors.append(f"Missing required file: {relative}")
        elif path.is_file() and path.stat().st_size == 0:
            errors.append(f"Empty required file: {relative}")

    if not any((ROOT / "data" / "processed").glob("*.npz")):
        errors.append("Missing at least one Studio .npz case in data/processed")
    real_case = ROOT / "data" / "processed" / "zhengzhou_2021_real_earth_search.npz"
    if not real_case.exists():
        errors.append("Missing real Sentinel-2 Earth Search case: data/processed/zhengzhou_2021_real_earth_search.npz")
    fallback = ROOT / "data" / "fallback" / "zhengzhou_2021_flood_demo"
    for name in ["before_rgb.png", "after_rgb.png", "change_map.png", "stats.json", "metadata.json", "report.txt"]:
        if not (fallback / name).exists():
            errors.append(f"Missing fallback asset: {fallback / name}")
    return errors


def check_notebook() -> list[str]:
    path = ROOT / "notebooks" / "GeoFlood_AI_Reproducible_Workflow.ipynb"
    try:
        with path.open(encoding="utf-8") as handle:
            notebook = json.load(handle)
    except Exception as exc:
        return [f"Notebook is not valid JSON: {exc}"]
    if notebook.get("nbformat") != 4:
        return ["Notebook nbformat must be 4"]
    if len(notebook.get("cells", [])) < 10:
        return ["Notebook should contain at least 10 cells"]
    return []


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    errors = []
    errors.extend(check_files())
    errors.extend(check_notebook())

    ok, output = run_command([sys.executable, "scripts/generate_sample_data.py"])
    if not ok:
        errors.append("Sample data generation failed:\n" + output)

    ok, output = run_command([sys.executable, "scripts/export_fallback_assets.py"])
    if not ok:
        errors.append("Fallback export failed:\n" + output)

    ok, output = run_command([sys.executable, "scripts/generate_demo_assets.py"])
    if not ok:
        errors.append("Demo asset generation failed:\n" + output)

    ok, output = run_command([sys.executable, "scripts/generate_offline_report.py"])
    if not ok:
        errors.append("Offline report generation failed:\n" + output)

    ok, output = run_command([sys.executable, "scripts/search_earth_search_stac.py"])
    if not ok:
        errors.append("Earth Search STAC search failed:\n" + output)

    ok, output = run_command([sys.executable, "scripts/download_stac_reference_assets.py"])
    if not ok:
        errors.append("STAC reference asset download failed:\n" + output)

    real_case = ROOT / "data" / "processed" / "zhengzhou_2021_real_earth_search.npz"
    if not real_case.exists():
        ok, output = run_command([sys.executable, "scripts/build_npz_from_earth_search_cogs.py"])
        if not ok:
            errors.append("Real Earth Search COG case build failed:\n" + output)

    ok, output = run_command([sys.executable, "scripts/create_submission_package.py"])
    if not ok:
        errors.append("Submission package creation failed:\n" + output)

    ok, output = run_command([sys.executable, "-m", "pytest", "tests", "-q"])
    if not ok:
        errors.append("Tests failed:\n" + output)

    if errors:
        print("Submission check failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Submission check passed.")
    print("- Required files exist")
    print("- Notebook JSON is valid")
    print("- Demo .npz and fallback assets exist")
    print("- Real Sentinel-2 Earth Search .npz case exists")
    print("- Static demo assets generated")
    print("- Offline HTML report generated")
    print("- Earth Search STAC inventory generated")
    print("- Real STAC reference thumbnails downloaded")
    print("- Submission zip package generated")
    print("- Tests pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
