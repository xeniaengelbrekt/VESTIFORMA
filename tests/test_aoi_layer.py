import ast
import math
from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw

APP = Path(__file__).resolve().parents[1] / "app.py"
TREE = ast.parse(APP.read_text(encoding="utf-8"))
functions = {n.name: n for n in TREE.body if isinstance(n, ast.FunctionDef)}
ns = {
    "Image": Image, "ImageDraw": ImageDraw, "math": math, "pd": pd,
    "PALETTES": {"Салиентность": [(183, 255, 74), (220, 245, 125)]},
    "PALETTE": [(183, 255, 74)],
}
exec(compile(ast.Module(body=[functions["draw_aoi_events"]], type_ignores=[]), str(APP), "exec"), ns)


def test_aoi_categories_are_drawn_at_real_event_coordinates():
    base = Image.new("RGB", (80, 60), (5, 6, 7))
    track = {
        "x": [20.0, 60.0], "y": [20.0, 40.0],
        "rows": pd.DataFrame({"AOI": ["left", "right"]}),
    }
    result = ns["draw_aoi_events"](base, [track], 1.0, {
        "aoi_column": "AOI", "aoi_categories": ["left", "right"],
        "aoi_point_radius": 5, "aoi_opacity": 255,
    })
    assert result.size == base.size
    assert result.getpixel((20, 20)) != base.getpixel((20, 20))
    assert result.getpixel((60, 40)) != base.getpixel((60, 40))
    assert result.getpixel((3, 3)) == base.getpixel((3, 3))


def test_aoi_layer_respects_progress_and_missing_categories():
    base = Image.new("RGB", (50, 40), (1, 2, 3))
    track = {"x": [10.0, 30.0], "y": [10.0, 30.0],
             "rows": pd.DataFrame({"AOI": ["A", None]})}
    result = ns["draw_aoi_events"](base, [track], 0.5, {
        "aoi_column": "AOI", "aoi_categories": ["A"], "aoi_opacity": 255,
    })
    assert result.getpixel((10, 10)) != base.getpixel((10, 10))
    assert result.getpixel((30, 30)) == base.getpixel((30, 30))


def test_aoi_layer_is_noop_without_column_or_rows():
    base = Image.new("RGB", (20, 20), (4, 5, 6))
    result = ns["draw_aoi_events"](base, [{"x": [5], "y": [5]}], 1.0, {"aoi_column": "AOI"})
    assert list(result.get_flattened_data()) == list(base.get_flattened_data())


def test_composition_renderer_applies_aoi_layer():
    ns.update({
        "apply_effect": lambda image, *args, **kwargs: image.copy(),
        "make_heatmap": lambda image, *args, **kwargs: image.copy(),
        "draw_tracks": lambda image, *args, **kwargs: image.copy(),
        "draw_manual_regions": lambda image, regions, settings: image.copy(),
        "render_frame": lambda image, *args, **kwargs: image.copy(),
    })
    exec(compile(ast.Module(body=[functions["render_composition_frame"]], type_ignores=[]), str(APP), "exec"), ns)
    base = Image.new("RGB", (40, 30), (2, 3, 4))
    track = {"x": [20.0], "y": [15.0], "rows": pd.DataFrame({"AOI": ["target"]})}
    result = ns["render_composition_frame"](base, [track], 1.0, {
        "composition_layers": ["События по AOI"], "aoi_column": "AOI",
        "aoi_categories": ["target"], "aoi_opacity": 255,
    })
    assert result.getpixel((20, 15)) != base.getpixel((20, 15))
