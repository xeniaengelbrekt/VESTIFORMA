from pathlib import Path
p=Path(__file__).parent/'app.py'
s=p.read_text(encoding='utf-8')
marker='def render_composition_frame(base, tracks, progress, settings):\n'
insert='''def draw_manual_regions(base, regions, settings=None):
    """Overlay manually annotated polygons/rectangles without treating centroids as gaze events."""
    settings = settings or {}
    if not regions:
        return base.convert("RGB")
    opacity = max(0, min(255, int(settings.get("region_opacity", 34))))
    outline_opacity = max(0, min(255, int(settings.get("region_outline_opacity", 220))))
    width = max(1, int(settings.get("region_line_width", 3)))
    fill_color = tuple(settings.get("region_color", (183, 255, 74)))[:3]
    outline_color = tuple(settings.get("region_outline_color", fill_color))[:3]
    show_labels = bool(settings.get("region_show_labels", True))
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    for index, region in enumerate(regions):
        vertices = region.get("vertices") or []
        points = []
        for vertex in vertices:
            try:
                x = float(vertex.get("x_px"))
                y = float(vertex.get("y_px"))
            except (TypeError, ValueError, AttributeError):
                continue
            if math.isfinite(x) and math.isfinite(y):
                points.append((max(0, min(base.width - 1, x)), max(0, min(base.height - 1, y))))
        if len(points) < 3:
            continue
        draw.polygon(points, fill=(*fill_color, opacity))
        draw.line(points + [points[0]], fill=(*outline_color, outline_opacity), width=width, joint="curve")
        if show_labels:
            label = str(region.get("label") or region.get("annotation_type") or f"AREA {index + 1}").strip()
            if label:
                cx = sum(x for x, _ in points) / len(points)
                cy = sum(y for _, y in points) / len(points)
                draw.text((int(cx) + 5, int(cy) + 5), label[:48], fill=(*outline_color, 255))
    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


'''
assert marker in s
s=s.replace(marker,insert+marker,1)
# Add drawing as last visual overlay layer
needle='''    # A sound-only artwork still gets a small, neutral visual score as its cover/preview.
'''
replacement='''    # Manual polygons are geometric annotations, not fixation events.
    if "Ручные области" in layers:
        out = draw_manual_regions(out, settings.get("manual_regions", []), settings)
        visual_active = True

    # A sound-only artwork still gets a small, neutral visual score as its cover/preview.
'''
assert needle in s
s=s.replace(needle,replacement,1)
# Layer option from session state
needle='''    if sources["fixations"] and sources["duration"]:
        layer_options.append("Звуковая дорожка")
'''
replacement='''    if sources["fixations"] and sources["duration"]:
        layer_options.append("Звуковая дорожка")
    manual_regions = [item for item in st.session_state.get("gm_manual_clicks", [])
                      if item.get("event_type") == "manual_region" and item.get("vertices")]
    if manual_regions:
        layer_options.append("Ручные области")
'''
assert needle in s
s=s.replace(needle,replacement,1)
# Add UI controls before return cfg
needle='''    return cfg


def generate_animation_frames'''
replacement='''    if "Ручные области" in layers:
        st.markdown("#### Слой 5 · Ручные области")
        st.caption(f"В композицию добавлено областей: {len(manual_regions)}. Геометрия сохраняется как разметка и не интерпретируется как фиксации.")
        cfg["region_opacity"] = ui_slider("Непрозрачность заливки", 0, 180, 34, 2, "gm_region_opacity", "Прозрачная заливка выделенных областей.")
        cfg["region_outline_opacity"] = ui_slider("Яркость контура", 0, 255, 220, 5, "gm_region_outline_opacity", "Интенсивность контура полигона.")
        cfg["region_line_width"] = ui_slider("Толщина контура", 1, 16, 3, 1, "gm_region_line_width", "Толщина границы области в пикселях.")
        cfg["region_show_labels"] = ui_check("Показывать подписи областей", True, "gm_region_show_labels", "Использует метку области или тип разметки.")
        cfg["manual_regions"] = manual_regions

    return cfg


def generate_animation_frames'''
assert needle in s
s=s.replace(needle,replacement,1)
p.write_text(s,encoding='utf-8')

# Add test function extraction and tests
pt=Path(__file__).parent/'tests'/'test_regions.py'
pt.write_text('''import ast\nfrom pathlib import Path\nimport math\nfrom PIL import Image, ImageDraw\n\nAPP = Path(__file__).resolve().parents[1] / "app.py"\nTREE = ast.parse(APP.read_text(encoding="utf-8"))\nnode = next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == "draw_manual_regions")\nns = {"Image": Image, "ImageDraw": ImageDraw, "math": math}\nexec(compile(ast.Module(body=[node], type_ignores=[]), str(APP), "exec"), ns)\n\ndef test_manual_polygon_overlay_changes_pixels_and_keeps_dimensions():\n    base = Image.new("RGB", (80, 60), (10, 20, 30))\n    regions = [{"vertices": [{"x_px": 10, "y_px": 10}, {"x_px": 60, "y_px": 10}, {"x_px": 35, "y_px": 50}], "label": "Target"}]\n    result = ns["draw_manual_regions"](base, regions, {"region_opacity": 100})\n    assert result.size == base.size and result.mode == "RGB"\n    assert result.getpixel((35, 25)) != base.getpixel((35, 25))\n    assert result.getpixel((2, 2)) == base.getpixel((2, 2))\n\ndef test_manual_regions_ignore_invalid_and_incomplete_geometry():\n    base = Image.new("RGB", (40, 30), (1, 2, 3))\n    regions = [{"vertices": [{"x_px": 2, "y_px": 2}, {"x_px": 10, "y_px": 10}]}, {"vertices": [{"x_px": "bad", "y_px": 3}, {"x_px": 8, "y_px": 9}, {"x_px": 12, "y_px": 4}]}]\n    result = ns["draw_manual_regions"](base, regions, {})\n    assert result.size == base.size\n\ndef test_empty_manual_regions_are_noop():\n    base = Image.new("RGB", (20, 20), (4, 5, 6))\n    result = ns["draw_manual_regions"](base, [], {})\n    assert list(result.getdata()) == list(base.getdata())\n''',encoding='utf-8')
