"""Core flood-change detection utilities for GeoFlood-AI.

The functions in this module intentionally work on small ``.npz`` examples so
the Studio demo can run even when GDAL/Rasterio are unavailable. A Notebook can
prepare the same arrays from GeoTIFF/COG inputs and export them with the schema
used here.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
import json
import tempfile
import zipfile

import numpy as np
from PIL import Image


METHOD_CHOICES = {
    "MNDWI + Otsu": ("mndwi", "otsu"),
    "MNDWI > manual threshold": ("mndwi", "manual"),
    "NDWI > 0": ("ndwi", "zero"),
    "MNDWI > 0": ("mndwi", "zero"),
}


@dataclass
class AnalysisResult:
    """Container returned by ``analyze_case``."""

    before_rgb: np.ndarray
    after_rgb: np.ndarray
    change_map: np.ndarray
    stats: dict[str, Any]
    report: str
    package_path: str


def list_cases(data_dir: str | Path = "data/processed") -> dict[str, Path]:
    """Return available ``.npz`` demo cases keyed by readable case name."""

    root = Path(data_dir)
    cases: dict[str, Path] = {}
    for path in sorted(root.glob("*.npz")):
        try:
            metadata = load_case(path)["metadata"]
            name = metadata.get("case_name", path.stem)
        except Exception:
            name = path.stem
        cases[name] = path
    return cases


def load_case(case_path: str | Path) -> dict[str, Any]:
    """Load a GeoFlood-AI ``.npz`` case.

    Required arrays:
    - before_green, before_nir, before_swir
    - after_green, after_nir, after_swir
    - before_rgb, after_rgb
    - metadata_json
    """

    with np.load(case_path, allow_pickle=False) as data:
        case = {key: data[key] for key in data.files}
    metadata_raw = case.pop("metadata_json")
    if isinstance(metadata_raw, np.ndarray):
        metadata_raw = metadata_raw.item()
    case["metadata"] = json.loads(str(metadata_raw))
    return case


def normalized_difference(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Compute a stable normalized difference index."""

    a = a.astype(np.float32)
    b = b.astype(np.float32)
    denom = a + b
    out = np.zeros_like(a, dtype=np.float32)
    np.divide(a - b, denom, out=out, where=np.abs(denom) > 1e-6)
    return np.clip(out, -1.0, 1.0)


def otsu_threshold(values: np.ndarray) -> float:
    """Compute an Otsu threshold without requiring scikit-image."""

    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return 0.0

    counts, bin_edges = np.histogram(finite, bins=256, range=(-1.0, 1.0))
    centers = (bin_edges[:-1] + bin_edges[1:]) / 2.0
    total = counts.sum()
    if total == 0:
        return 0.0

    weight_bg = np.cumsum(counts)
    weight_fg = total - weight_bg
    mean_bg = np.cumsum(counts * centers) / np.maximum(weight_bg, 1)
    mean_fg = (
        np.cumsum((counts * centers)[::-1]) / np.maximum(np.cumsum(counts[::-1]), 1)
    )[::-1]
    between_var = weight_bg[:-1] * weight_fg[:-1] * (mean_bg[:-1] - mean_fg[1:]) ** 2
    if between_var.size == 0:
        return 0.0
    return float(centers[int(np.argmax(between_var))])


def compute_index(case: dict[str, Any], prefix: str, index_name: str) -> np.ndarray:
    """Compute NDWI or MNDWI for ``before`` or ``after`` arrays."""

    green = case[f"{prefix}_green"]
    if index_name == "ndwi":
        other = case[f"{prefix}_nir"]
    elif index_name == "mndwi":
        other = case[f"{prefix}_swir"]
    else:
        raise ValueError(f"Unsupported index: {index_name}")
    return normalized_difference(green, other)


def water_mask(index: np.ndarray, threshold_mode: str, manual_threshold: float) -> tuple[np.ndarray, float]:
    """Return a boolean water mask and the threshold used."""

    if threshold_mode == "otsu":
        threshold = otsu_threshold(index)
    elif threshold_mode == "zero":
        threshold = 0.0
    elif threshold_mode == "manual":
        threshold = float(manual_threshold)
    else:
        raise ValueError(f"Unsupported threshold mode: {threshold_mode}")
    return index > threshold, float(threshold)


def case_valid_mask(case: dict[str, Any]) -> np.ndarray:
    """Return pixels valid in both before and after observations."""

    shape = case["before_green"].shape
    mask = np.ones(shape, dtype=bool)
    for key in ["before_valid_mask", "after_valid_mask"]:
        if key in case:
            mask &= case[key].astype(bool)
    return mask


def classify_flood_severity(new_water_area_km2: float, change_ratio: float) -> tuple[str, str]:
    """Classify flood severity using the challenge plan's fixed rule."""

    if change_ratio < 0.01:
        return "低", "局部小范围积水"
    if change_ratio < 0.05:
        return "中", "明显水体扩张，需关注"
    return "高", "大范围洪涝，建议紧急响应"


def build_change_map(
    before_rgb: np.ndarray,
    before_water: np.ndarray,
    after_water: np.ndarray,
) -> np.ndarray:
    """Create an RGB overlay: blue unchanged water, red new water, yellow receded."""

    base = before_rgb.astype(np.float32) * 0.62
    unchanged = before_water & after_water
    new_water = (~before_water) & after_water
    receded = before_water & (~after_water)

    overlay = base.copy()
    overlay[unchanged] = overlay[unchanged] * 0.35 + np.array([45, 115, 255]) * 0.65
    overlay[new_water] = overlay[new_water] * 0.25 + np.array([245, 62, 62]) * 0.75
    overlay[receded] = overlay[receded] * 0.35 + np.array([250, 205, 65]) * 0.65
    return np.clip(overlay, 0, 255).astype(np.uint8)


def analyze_case(
    case_path: str | Path,
    method_label: str = "MNDWI + Otsu",
    manual_threshold: float = 0.0,
) -> AnalysisResult:
    """Analyze a demo case and produce visual/statistical outputs."""

    if method_label not in METHOD_CHOICES:
        raise ValueError(f"Unsupported method: {method_label}")

    case = load_case(case_path)
    index_name, threshold_mode = METHOD_CHOICES[method_label]
    before_index = compute_index(case, "before", index_name)
    after_index = compute_index(case, "after", index_name)
    valid_mask = case_valid_mask(case)
    before_threshold_index = before_index[valid_mask]
    after_threshold_index = after_index[valid_mask]
    before_valid_water, before_threshold = water_mask(before_threshold_index, threshold_mode, manual_threshold)
    after_valid_water, after_threshold = water_mask(after_threshold_index, threshold_mode, manual_threshold)
    before_water = np.zeros(before_index.shape, dtype=bool)
    after_water = np.zeros(after_index.shape, dtype=bool)
    before_water[valid_mask] = before_valid_water
    after_water[valid_mask] = after_valid_water

    new_water = (~before_water) & after_water
    receded_water = before_water & (~after_water)
    unchanged_water = before_water & after_water
    metadata = case["metadata"]

    pixel_area_m2 = float(metadata.get("pixel_area_m2", 100.0))
    valid_area_km2 = float(valid_mask.sum() * pixel_area_m2 / 1_000_000.0)
    total_area_km2 = float(metadata.get("aoi_area_km2", new_water.size * pixel_area_m2 / 1_000_000.0))
    new_area_km2 = float(new_water.sum() * pixel_area_m2 / 1_000_000.0)
    before_area_km2 = float(before_water.sum() * pixel_area_m2 / 1_000_000.0)
    after_area_km2 = float(after_water.sum() * pixel_area_m2 / 1_000_000.0)
    receded_area_km2 = float(receded_water.sum() * pixel_area_m2 / 1_000_000.0)
    change_ratio = new_area_km2 / max(valid_area_km2, 1e-6)
    severity, severity_note = classify_flood_severity(new_area_km2, change_ratio)

    comparison = compare_methods(case, manual_threshold)
    area_values = [item["new_water_area_km2"] for item in comparison.values()]
    max_area = max(area_values) if area_values else 0.0
    min_area = min(area_values) if area_values else 0.0
    sensitivity_ratio = (max_area - min_area) / max(max_area, 1e-6)
    sensitivity_note = "阈值敏感" if sensitivity_ratio > 0.30 else "多方法结果较一致"

    change_map = build_change_map(case["before_rgb"], before_water, after_water)
    stats = {
        "case_name": metadata.get("case_name", "Unknown case"),
        "event": metadata.get("event", ""),
        "aoi": metadata.get("aoi", ""),
        "before_date": metadata.get("before_date", ""),
        "after_date": metadata.get("after_date", ""),
        "method": method_label,
        "index": index_name.upper(),
        "before_threshold": round(before_threshold, 4),
        "after_threshold": round(after_threshold, 4),
        "before_water_area_km2": round(before_area_km2, 4),
        "after_water_area_km2": round(after_area_km2, 4),
        "new_water_area_km2": round(new_area_km2, 4),
        "receded_water_area_km2": round(receded_area_km2, 4),
        "unchanged_water_pixels": int(unchanged_water.sum()),
        "aoi_area_km2": round(total_area_km2, 4),
        "valid_area_km2": round(valid_area_km2, 4),
        "valid_pixel_ratio": round(float(valid_mask.mean()), 4),
        "change_ratio": round(change_ratio, 4),
        "severity": severity,
        "severity_note": severity_note,
        "sensitivity_ratio": round(sensitivity_ratio, 4),
        "sensitivity_note": sensitivity_note,
        "method_comparison": comparison,
        "limitations": metadata.get("limitations", []),
    }
    report = build_report(stats)
    package_path = write_result_package(case["before_rgb"], case["after_rgb"], change_map, stats, report)
    return AnalysisResult(case["before_rgb"], case["after_rgb"], change_map, stats, report, package_path)


def compare_methods(case: dict[str, Any], manual_threshold: float = 0.0) -> dict[str, dict[str, float]]:
    """Compare required threshold methods for sensitivity reporting."""

    output: dict[str, dict[str, float]] = {}
    metadata = case["metadata"]
    pixel_area_m2 = float(metadata.get("pixel_area_m2", 100.0))
    valid_mask = case_valid_mask(case)
    valid_area_km2 = float(valid_mask.sum() * pixel_area_m2 / 1_000_000.0)

    for label in ["NDWI > 0", "MNDWI > 0", "MNDWI + Otsu"]:
        index_name, threshold_mode = METHOD_CHOICES[label]
        before_index = compute_index(case, "before", index_name)
        after_index = compute_index(case, "after", index_name)
        before_valid_water, before_threshold = water_mask(before_index[valid_mask], threshold_mode, manual_threshold)
        after_valid_water, after_threshold = water_mask(after_index[valid_mask], threshold_mode, manual_threshold)
        before_water = np.zeros(before_index.shape, dtype=bool)
        after_water = np.zeros(after_index.shape, dtype=bool)
        before_water[valid_mask] = before_valid_water
        after_water[valid_mask] = after_valid_water
        new_water = (~before_water) & after_water
        new_area = float(new_water.sum() * pixel_area_m2 / 1_000_000.0)
        output[label] = {
            "before_threshold": round(before_threshold, 4),
            "after_threshold": round(after_threshold, 4),
            "new_water_area_km2": round(new_area, 4),
            "change_ratio": round(new_area / max(valid_area_km2, 1e-6), 4),
        }
    return output


def build_report(stats: dict[str, Any]) -> str:
    """Build a reviewer-friendly Chinese report."""

    limitations = stats.get("limitations", [])
    limitations_text = "；".join(limitations) if limitations else "低云样例仍可能受云、阴影、建筑物反射和阈值选择影响"
    return (
        f"案例：{stats['case_name']}\n"
        f"事件：{stats['event']}\n"
        f"研究区：{stats['aoi']}\n"
        f"时间：灾前 {stats['before_date']}，灾后 {stats['after_date']}\n"
        f"方法：{stats['method']}，灾前阈值 {stats['before_threshold']}，灾后阈值 {stats['after_threshold']}\n"
        f"检测到新增水体面积 {stats['new_water_area_km2']} km²，占研究区 {stats['change_ratio']:.2%}。\n"
        f"变化等级：{stats['severity']}（{stats['severity_note']}）。\n"
        f"多方法敏感性：{stats['sensitivity_note']}，面积差异比例 {stats['sensitivity_ratio']:.2%}。\n"
        f"局限性：{limitations_text}。"
    )


def write_result_package(
    before_rgb: np.ndarray,
    after_rgb: np.ndarray,
    change_map: np.ndarray,
    stats: dict[str, Any],
    report: str,
) -> str:
    """Write PNG/JSON/TXT outputs into a downloadable zip package."""

    tmp_dir = Path(tempfile.mkdtemp(prefix="geoflood_result_"))
    before_path = tmp_dir / "before_rgb.png"
    after_path = tmp_dir / "after_rgb.png"
    change_path = tmp_dir / "change_map.png"
    stats_path = tmp_dir / "stats.json"
    report_path = tmp_dir / "report.txt"
    zip_path = tmp_dir / "geoflood_result_package.zip"

    Image.fromarray(before_rgb.astype(np.uint8)).save(before_path)
    Image.fromarray(after_rgb.astype(np.uint8)).save(after_path)
    Image.fromarray(change_map.astype(np.uint8)).save(change_path)
    stats_path.write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
    report_path.write_text(report, encoding="utf-8")

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in [before_path, after_path, change_path, stats_path, report_path]:
            zf.write(path, path.name)
    return str(zip_path)
