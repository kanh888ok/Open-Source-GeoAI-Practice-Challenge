"""GeoFlood-AI ModelScope Studio app."""

from __future__ import annotations

from pathlib import Path
import json
import sys

import gradio as gr

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from geoflood.core import METHOD_CHOICES, analyze_case, list_cases


DATA_DIR = ROOT / "data" / "processed"
UPLOAD_DIR = ROOT / "data" / "uploads"


def ensure_cases() -> dict[str, Path]:
    """Return bundled Studio cases, creating the demo case if needed."""

    cases = list_cases(DATA_DIR)
    if cases:
        return cases
    from geoflood.sample_data import build_demo_case

    build_demo_case(DATA_DIR)
    return list_cases(DATA_DIR)


def resolve_uploaded_path(uploaded_file) -> Path | None:
    """Return a path for an uploaded GeoFlood-AI .npz case."""

    if uploaded_file is None:
        return None
    path = Path(uploaded_file)
    if path.suffix.lower() != ".npz":
        raise gr.Error("Please upload a GeoFlood-AI .npz file.")
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    target = UPLOAD_DIR / path.name
    if path.resolve() != target.resolve():
        target.write_bytes(path.read_bytes())
    return target


def run_analysis(case_name: str, uploaded_file, method: str, manual_threshold: float):
    """Run the selected or uploaded case and format outputs for Gradio."""

    cases = ensure_cases()
    uploaded_path = resolve_uploaded_path(uploaded_file)
    case_path = uploaded_path or cases.get(case_name) or next(iter(cases.values()))
    result = analyze_case(case_path, method, manual_threshold)
    stats_table = [
        [
            key,
            json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else value,
        ]
        for key, value in result.stats.items()
        if key != "method_comparison"
    ]
    comparison = [
        [
            label,
            values["before_threshold"],
            values["after_threshold"],
            values["new_water_area_km2"],
            values["change_ratio"],
        ]
        for label, values in result.stats["method_comparison"].items()
    ]
    return (
        result.before_rgb,
        result.after_rgb,
        result.change_map,
        stats_table,
        comparison,
        result.report,
        result.package_path,
    )


def build_app() -> gr.Blocks:
    """Build the ModelScope Studio interface."""

    cases = ensure_cases()
    case_choices = list(cases.keys()) or ["No demo case found"]
    method_choices = list(METHOD_CHOICES.keys())

    with gr.Blocks(title="GeoFlood-AI") as demo:
        gr.Markdown(
            "# GeoFlood-AI\n"
            "Open-source flood change detection and reporting for disaster-response remote sensing."
        )
        with gr.Row():
            with gr.Column(scale=1):
                case = gr.Dropdown(case_choices, value=case_choices[0], label="Built-in case")
                upload = gr.File(
                    label="Upload Studio .npz case",
                    file_types=[".npz"],
                    type="filepath",
                )
                method = gr.Radio(method_choices, value="MNDWI + Otsu", label="Detection method")
                threshold = gr.Slider(-0.5, 0.5, value=0.0, step=0.01, label="Manual threshold")
                run_button = gr.Button("Run detection", variant="primary")
                download = gr.File(label="Download result package")
            with gr.Column(scale=2):
                with gr.Row():
                    before_img = gr.Image(label="Before image", type="numpy", height=300)
                    after_img = gr.Image(label="After image", type="numpy", height=300)
                change_img = gr.Image(label="Change map", type="numpy", height=420)

        with gr.Row():
            stats = gr.Dataframe(
                headers=["Metric", "Value"],
                label="Area statistics and metadata",
                wrap=True,
                interactive=False,
            )
            comparison = gr.Dataframe(
                headers=["Method", "Before threshold", "After threshold", "New water km2", "Ratio"],
                label="Method sensitivity",
                interactive=False,
            )
        report = gr.Textbox(label="Automatic report", lines=9)

        outputs = [before_img, after_img, change_img, stats, comparison, report, download]
        inputs = [case, upload, method, threshold]
        run_button.click(run_analysis, inputs=inputs, outputs=outputs)
        demo.load(run_analysis, inputs=inputs, outputs=outputs)

    return demo


demo = build_app()


if __name__ == "__main__":
    demo.launch()
