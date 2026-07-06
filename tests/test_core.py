from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from geoflood.core import analyze_case, classify_flood_severity, list_cases
from geoflood.sample_data import build_demo_case
from geoflood.export import export_png_json_fallback


def test_demo_case_analysis(tmp_path):
    case_path = build_demo_case(tmp_path)
    result = analyze_case(case_path)
    assert result.before_rgb.shape == (512, 512, 3)
    assert result.after_rgb.shape == (512, 512, 3)
    assert result.change_map.shape == (512, 512, 3)
    assert result.stats["new_water_area_km2"] > 0
    assert Path(result.package_path).exists()


def test_severity_rule():
    assert classify_flood_severity(0.1, 0.005)[0] == "低"
    assert classify_flood_severity(0.1, 0.02)[0] == "中"
    assert classify_flood_severity(0.1, 0.06)[0] == "高"


def test_list_cases_and_fallback_export(tmp_path):
    case_path = build_demo_case(tmp_path)
    cases = list_cases(tmp_path)
    assert cases
    output = export_png_json_fallback(case_path, tmp_path / "fallback")
    assert (output / "before_rgb.png").exists()
    assert (output / "after_rgb.png").exists()
    assert (output / "change_map.png").exists()
    assert (output / "stats.json").exists()


def test_app_run_analysis_accepts_builtin_and_upload(tmp_path):
    import app

    case_path = build_demo_case(tmp_path)
    builtin = app.run_analysis("missing case falls back", None, "MNDWI + Otsu", 0.0)
    uploaded = app.run_analysis("ignored when upload exists", str(case_path), "MNDWI > manual threshold", 0.0)
    assert len(builtin) == 7
    assert len(uploaded) == 7
    assert uploaded[2].shape == (512, 512, 3)


def test_real_earth_search_case_if_present():
    case_path = ROOT / "data" / "processed" / "zhengzhou_2021_real_earth_search.npz"
    if not case_path.exists():
        return
    result = analyze_case(case_path)
    assert result.before_rgb.ndim == 3
    assert result.after_rgb.ndim == 3
    assert result.change_map.shape == result.before_rgb.shape
    assert result.stats["source"] if "source" in result.stats else True
