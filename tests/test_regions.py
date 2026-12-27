import ast
import math
from pathlib import Path
from PIL import Image, ImageDraw

APP = Path(__file__).resolve().parents[1] / "app.py"
TREE = ast.parse(APP.read_text(encoding="utf-8"))
node = next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == "draw_manual_regions")
ns = {"Image": Image, "ImageDraw": ImageDraw, "math": math}
exec(compile(ast.Module(body=[node], type_ignores=[]), str(APP), "exec"), ns)


def test_manual_polygon_overlay_changes_pixels_and_keeps_dimensions():
    base = Image.new("RGB", (80, 60), (10, 20, 30))
    regions = [{"vertices": [{"x_px": 10, "y_px": 10}, {"x_px": 60, "y_px": 10}, {"x_px": 35, "y_px": 50}], "label": "Target"}]
    result = ns["draw_manual_regions"](base, regions, {"region_opacity": 100})
    assert result.size == base.size and result.mode == "RGB"
    assert result.getpixel((35, 25)) != base.getpixel((35, 25))
    assert result.getpixel((2, 2)) == base.getpixel((2, 2))


def test_manual_regions_ignore_invalid_and_incomplete_geometry():
    base = Image.new("RGB", (40, 30), (1, 2, 3))
    regions = [
        {"vertices": [{"x_px": 2, "y_px": 2}, {"x_px": 10, "y_px": 10}]},
        {"vertices": [{"x_px": "bad", "y_px": 3}, {"x_px": 8, "y_px": 9}, {"x_px": 12, "y_px": 4}]},
    ]
    result = ns["draw_manual_regions"](base, regions, {})
    assert result.size == base.size


def test_empty_manual_regions_are_noop():
    base = Image.new("RGB", (20, 20), (4, 5, 6))
    result = ns["draw_manual_regions"](base, [], {})
    assert list(result.get_flattened_data()) == list(base.get_flattened_data())


def test_composition_frame_can_render_manual_region_layer_without_gaze_tracks():
    render_node = next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == "render_composition_frame")
    ns.update({"apply_effect": lambda image, *args, **kwargs: image.copy(),
               "make_heatmap": lambda image, *args, **kwargs: image.copy(),
               "draw_tracks": lambda image, *args, **kwargs: image.copy()})
    exec(compile(ast.Module(body=[render_node], type_ignores=[]), str(APP), "exec"), ns)
    base = Image.new("RGB", (80, 60), (10, 20, 30))
    region = {"vertices": [{"x_px": 10, "y_px": 10}, {"x_px": 60, "y_px": 10}, {"x_px": 35, "y_px": 50}], "label": "AOI"}
    result = ns["render_composition_frame"](base, [], 1.0, {
        "composition_layers": ["Ручные области"], "manual_regions": [region], "region_opacity": 100
    })
    assert result.getpixel((35, 25)) != base.getpixel((35, 25))
