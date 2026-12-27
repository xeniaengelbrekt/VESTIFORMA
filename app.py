from __future__ import annotations

import io
import csv
import math
import random
import os
import tempfile
import base64
import time
import json
import hashlib
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import streamlit as st
from streamlit_image_coordinates import streamlit_image_coordinates
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageChops
from project_io import build_project, read_project

# -----------------------------------------------------------------------------
# VESTIFORMA 1.5.1 — local creative prototype
# -----------------------------------------------------------------------------

st.set_page_config(page_title="VESTIFORMA", page_icon="◉", layout="wide")

PALETTE = [
    (183, 255, 74), (220, 245, 125), (139, 190, 85),
    (235, 220, 130), (117, 160, 103), (196, 218, 164),
]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600&display=swap');

:root {
  --bg: #080d0a;
  --surface: #101812;
  --surface-2: #151f18;
  --surface-3: #1b281f;
  --line: #2a3b2e;
  --line-soft: rgba(159,190,154,.16);
  --text: #e7ece3;
  --muted: #9aa89a;
  --quiet: #6f806f;
  --green: #b7ff4a;
  --green-soft: #d7f4b4;
  --green-dim: #779b47;
  --danger: #e58b79;
}
html, body, [data-testid="stAppViewContainer"] {
  background:
    linear-gradient(rgba(147,185,132,.035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(147,185,132,.035) 1px, transparent 1px),
    radial-gradient(ellipse at 50% -20%, #1b2b1d 0%, var(--bg) 62%);
  background-size: 32px 32px, 32px 32px, auto;
  color: var(--text);
  font-family: 'DM Sans', sans-serif;
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { right: 1rem; }
.block-container { padding: 1.5rem 2.2rem 3rem; max-width: 1680px; }
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #101a13 0%, #0a100c 100%);
  border-right: 1px solid var(--line);
}
h1, h2, h3 { color: var(--text); letter-spacing: -.025em; }
h1, h2 { font-family: 'Playfair Display', Georgia, serif; font-weight: 500; }
h2 { font-size: 1.8rem; margin-top: .35rem; }
h3 { font-family: 'DM Sans', sans-serif; font-size: 1.05rem; font-weight: 600; }
p, label, li { color: #c7d0c4; }
small, .stCaption, [data-testid="stCaptionContainer"] { color: var(--muted) !important; }
.gm-shell {
  position: relative; border: 1px solid var(--line); border-radius: 3px;
  padding: 18px 22px 16px; margin-bottom: 22px;
  background: linear-gradient(110deg, rgba(24,38,26,.96), rgba(11,18,13,.96));
  box-shadow: 0 12px 40px rgba(0,0,0,.18);
}
.gm-title {
  font-family: 'Playfair Display', Georgia, serif; font-size: 31px;
  line-height: 1.1; letter-spacing: .02em; color: #f0f3e9;
}
.gm-title span { color: var(--green) !important; text-shadow: 0 0 16px rgba(183,255,74,.25); }
.gm-sub, .gm-kicker, .gm-small {
  font-family: 'DM Mono', monospace; text-transform: uppercase;
  letter-spacing: .11em; font-size: 10px; color: #9eb28f;
}
.gm-sub { margin-top: 7px; font-size: 10px; }
.gm-kicker { color: var(--green); margin: 3px 0 10px; }
.gm-small { color: var(--muted); font-size: 10px; }
.gm-panel {
  border: 1px solid var(--line); border-radius: 3px; padding: 15px 17px;
  background: linear-gradient(145deg, rgba(21,32,23,.94), rgba(13,20,15,.96));
}
.gm-screen {
  border: 1px solid #536b4b; border-radius: 2px; padding: 8px;
  background: #050906; box-shadow: inset 0 0 28px rgba(0,0,0,.5);
}
.gm-active { border-color: var(--green); box-shadow: 0 0 0 1px rgba(183,255,74,.12); }
.stButton > button, .stDownloadButton > button {
  min-height: 2.55rem; border: 1px solid #536a4b;
  background: #1a281b; color: #eaf2e4; border-radius: 2px;
  font-family: 'DM Mono', monospace; font-size: 11px;
  letter-spacing: .035em; transition: all .16s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: var(--green); color: var(--green);
  background: #233323; box-shadow: 0 0 0 1px rgba(183,255,74,.12);
}
.stButton > button[kind="primary"] {
  background: var(--green); color: #10170c; border-color: var(--green);
  font-weight: 600;
}
.stButton > button[kind="primary"]:hover {
  background: #d0ff8d; color: #10170c; border-color: #d0ff8d;
}
[data-testid="stMetric"] {
  background: var(--surface); padding: 12px 14px;
  border: 1px solid var(--line); border-radius: 2px;
}
[data-testid="stMetricLabel"] { color: var(--muted) !important; font-family: 'DM Mono', monospace; font-size: 10px; }
[data-testid="stMetricValue"] { color: var(--green) !important; font-family: 'DM Mono', monospace; }
[data-testid="stTabs"] button { color: var(--muted); font-family: 'DM Mono', monospace; font-size: 11px; }
[data-testid="stTabs"] button[aria-selected="true"] { color: var(--green) !important; }
[data-baseweb="tab-highlight"] { background: var(--green) !important; }
[data-testid="stExpander"] { border: 1px solid var(--line); border-radius: 2px; background: rgba(16,24,18,.72); }
[data-testid="stFileUploader"] section { border: 1px dashed #536a4b; border-radius: 2px; background: rgba(16,24,18,.55); }
[data-testid="stFileUploader"] section:hover { border-color: var(--green); }
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
[data-testid="stNumberInput"] input, [data-baseweb="select"] > div {
  background: #0c140e !important; border-color: #354936 !important;
  color: var(--text) !important; border-radius: 2px !important;
}
[data-testid="stTextInput"] input:focus, [data-testid="stTextArea"] textarea:focus {
  border-color: var(--green) !important; box-shadow: 0 0 0 1px rgba(183,255,74,.15) !important;
}
[data-testid="stRadio"] label, [data-testid="stCheckbox"] label { color: #c7d0c4; }
[data-testid="stAlert"] { border-radius: 2px; border-width: 1px; }
[data-testid="stDataFrame"] { border: 1px solid var(--line); }
hr { border-color: var(--line) !important; }
.gm-workflow {
  display:flex; align-items:center; gap:0; margin: 4px 0 25px;
  border-top:1px solid var(--line); border-bottom:1px solid var(--line);
  padding: 12px 0; overflow-x:auto;
}
.gm-step {
  display:flex; align-items:center; gap:9px; white-space:nowrap;
  color:var(--quiet); font:10px 'DM Mono',monospace; letter-spacing:.08em;
}
.gm-step .num {
  width:22px; height:22px; display:inline-flex; align-items:center; justify-content:center;
  border:1px solid #435541; border-radius:50%; color:#91a18c;
}
.gm-step.active { color:var(--green); }
.gm-step.active .num { color:#10170c; background:var(--green); border-color:var(--green); }
.gm-step.done { color:#c1d0b8; }
.gm-step.done .num { border-color:#78965d; color:var(--green); }
.gm-connector { width: clamp(18px, 5vw, 72px); height:1px; background:var(--line); margin:0 12px; flex:0 0 auto; }
@media (max-width: 900px) {
  .block-container { padding: 1rem .8rem 2rem; }
  .gm-shell { padding: 14px; }
  .gm-title { font-size: 25px; }
}
</style>
<div class="gm-shell">
  <div class="gm-title">VESTIFORMA <span>●</span></div>
  <div class="gm-sub">MULTIMODAL CREATIVE STUDIO &nbsp;·&nbsp; DATA ART WORKSPACE 1.5</div>
</div>
""", unsafe_allow_html=True)


# --- Demo assets and data -----------------------------------------------------
def make_demo_image(w: int = 960, h: int = 600) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w * .52, h * .48
    radial = np.sqrt(((xx-cx)/(w*.7))**2 + ((yy-cy)/(h*.8))**2)
    base = np.zeros((h, w, 3), dtype=np.uint8)
    base[..., 0] = np.clip(10 + 20*(1-radial), 0, 255)
    base[..., 1] = np.clip(25 + 48*(1-radial), 0, 255)
    base[..., 2] = np.clip(43 + 76*(1-radial), 0, 255)
    im = Image.fromarray(base, "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((w*.29,h*.13,w*.71,h*.87), radius=30, fill=(17,33,48,255), outline=(110,190,220,220), width=4)
    d.ellipse((w*.39,h*.23,w*.61,h*.53), fill=(60,112,135,255), outline=(170,226,238,255), width=5)
    d.ellipse((w*.455,h*.30,w*.545,h*.48), fill=(7,13,21,255), outline=(70,225,255,255), width=3)
    d.arc((w*.39,h*.52,w*.61,h*.78), 10, 170, fill=(110,200,220,220), width=6)
    d.line((w*.08,h*.1,w*.92,h*.1), fill=(90,180,220,60), width=1)
    d.line((w*.08,h*.9,w*.92,h*.9), fill=(90,180,220,60), width=1)
    d.text((24, 20), "DEMO STIMULUS / NOT REAL EXPERIMENTAL DATA", fill=(135,205,225,190))
    return im


def make_demo_data() -> pd.DataFrame:
    rng = np.random.default_rng(18)
    records = []
    patterns = [
        [(0.48,.38),(.52,.38),(.58,.42),(.50,.60),(.42,.45),(.52,.36),(.61,.62),(.49,.70)],
        [(.36,.32),(.44,.44),(.60,.40),(.62,.62),(.49,.58),(.40,.70),(.51,.42),(.65,.35)],
        [(.58,.30),(.52,.42),(.42,.40),(.38,.62),(.53,.68),(.60,.52),(.49,.39),(.33,.33)],
    ]
    for pidx, pattern in enumerate(patterns, 1):
        for i, (x, y) in enumerate(pattern):
            records.append({
                "participant": f"P{pidx:02d}", "time_ms": i*650,
                "x": float(np.clip(x+rng.normal(0,.018),0,1)),
                "y": float(np.clip(y+rng.normal(0,.018),0,1)),
                "duration_ms": int(rng.integers(120,430)),
                "event": "fixation", "pupil": float(3.2+rng.normal(0,.25)),
                "blink": 1 if i == 5 and pidx == 2 else 0,
            })
    return pd.DataFrame(records)


def guess_col(cols, candidates):
    """Prefer exact, meaningful column names; avoid short substring traps (e.g. y in type)."""
    low = {str(c).strip().lower(): c for c in cols}
    # First pass: exact aliases, in the order supplied.
    for cand in candidates:
        key = str(cand).strip().lower()
        if key in low:
            return low[key]
    # Second pass: only longer aliases are safe for substring matching.
    for cand in candidates:
        key = str(cand).strip().lower()
        if len(key) >= 3:
            for name, original in low.items():
                if key in name:
                    return original
    return cols[0] if cols else None


def guess_optional_col(cols, candidates):
    """Return a matching column or None; unlike guess_col, never guesses the first column."""
    low = {str(c).strip().lower(): c for c in cols}
    for cand in candidates:
        key = str(cand).strip().lower()
        if key in low:
            return low[key]
    for cand in candidates:
        key = str(cand).strip().lower()
        if len(key) >= 3:
            for name, original in low.items():
                if key in name:
                    return original
    return None


def load_table(upload) -> pd.DataFrame:
    if upload is None:
        return make_demo_data()
    name = upload.name.lower()
    if name.endswith(".csv"):
        # Eye-tracking exports commonly use semicolons, including Russian-localized exports.
        # Sniff the delimiter instead of silently loading the whole row as one column.
        errors = []
        for encoding in ("utf-8-sig", "utf-8", "cp1251"):
            try:
                upload.seek(0)
                sample = upload.read(8192).decode(encoding)
                try:
                    delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
                except csv.Error as exc:
                    raise ValueError("Не удалось определить разделитель CSV.") from exc
                upload.seek(0)
                frame = pd.read_csv(upload, sep=delimiter, encoding=encoding)
                if frame.shape[1] < 2:
                    raise ValueError("CSV распознан как один столбец; проверьте разделитель.")
                return frame
            except Exception as exc:
                errors.append(str(exc))
        raise ValueError("Не удалось определить кодировку или разделитель CSV: " + " | ".join(errors[-2:]))
    if name.endswith(('.xlsx', '.xls')):
        return pd.read_excel(upload)
    raise ValueError("Поддерживаются CSV и XLSX.")


def to_float_series(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def prepare_tracks(df: pd.DataFrame, xcol: str, ycol: str, participant_col: Optional[str],
                   participant_mode: str, selected_person: Optional[str], time_col: Optional[str],
                   coord_mode: str, width: int, height: int,
                   end_xcol: Optional[str] = None, end_ycol: Optional[str] = None) -> Tuple[List[dict], pd.DataFrame]:
    work = df.copy()
    work["_x"] = to_float_series(work[xcol])
    work["_y"] = to_float_series(work[ycol])
    work = work.dropna(subset=["_x", "_y"])
    if time_col:
        work["_t"] = to_float_series(work[time_col])
        work = work.sort_values("_t", kind="stable")
    else:
        work["_t"] = np.arange(len(work))
    if participant_col and participant_col in work.columns:
        groups = [(str(k), v.copy()) for k, v in work.groupby(participant_col, sort=True)]
    else:
        groups = [("Участник", work)]

    if participant_mode == "Один участник" and groups:
        chosen = selected_person or groups[0][0]
        groups = [(k, v) for k, v in groups if k == chosen]
    elif participant_mode == "Групповое усреднение" and len(groups) > 1:
        n = max(10, min(250, max(len(v) for _, v in groups)))
        xs, ys = [], []
        for _, g in groups:
            x = g["_x"].to_numpy(float)
            y = g["_y"].to_numpy(float)
            if len(x) == 1:
                xs.append(np.repeat(x[0], n)); ys.append(np.repeat(y[0], n))
            else:
                old = np.linspace(0, 1, len(x)); new = np.linspace(0, 1, n)
                xs.append(np.interp(new, old, x)); ys.append(np.interp(new, old, y))
        groups = [("Средняя траектория", pd.DataFrame({"_x": np.mean(xs,axis=0), "_y": np.mean(ys,axis=0), "_t": np.arange(n)}))]

    # Coordinate conversion. Auto-fit keeps aspect ratio and uses the observed bounds.
    x_parts = [g["_x"].to_numpy(float) for _,g in groups]
    y_parts = [g["_y"].to_numpy(float) for _,g in groups]
    if end_xcol and end_xcol in df.columns:
        x_parts.extend([to_float_series(g[end_xcol]).dropna().to_numpy(float) for _,g in groups if end_xcol in g.columns])
    if end_ycol and end_ycol in df.columns:
        y_parts.extend([to_float_series(g[end_ycol]).dropna().to_numpy(float) for _,g in groups if end_ycol in g.columns])
    allx = np.concatenate([v for v in x_parts if len(v)]) if any(len(v) for v in x_parts) else np.array([0,1])
    ally = np.concatenate([v for v in y_parts if len(v)]) if any(len(v) for v in y_parts) else np.array([0,1])
    if coord_mode == "Нормированные 0–1":
        sx, sy = width, height
        x0, y0 = 0, 0
    elif coord_mode == "Проценты 0–100":
        sx, sy = width/100, height/100
        x0, y0 = 0, 0
    elif coord_mode == "Пиксели изображения":
        sx, sy = 1, 1
        x0, y0 = 0, 0
    else:
        xmin, xmax = float(np.nanmin(allx)), float(np.nanmax(allx))
        ymin, ymax = float(np.nanmin(ally)), float(np.nanmax(ally))
        sx = (width*.82) / max(xmax-xmin, 1e-9)
        sy = (height*.82) / max(ymax-ymin, 1e-9)
        # Preserve aspect ratio for coordinate geometry.
        scale = min(sx, sy)
        sx = sy = scale
        x0 = (width - (xmax-xmin)*scale)/2 - xmin*scale
        y0 = (height - (ymax-ymin)*scale)/2 - ymin*scale
    tracks=[]
    for name, g in groups:
        x = g["_x"].to_numpy(float)*sx+x0
        y = g["_y"].to_numpy(float)*sy+y0
        if coord_mode in ("Нормированные 0–1", "Проценты 0–100"):
            # Coordinates are stimulus-relative. Y is already top-origin in most export formats.
            pass
        x = np.clip(x, 0, width-1); y = np.clip(y, 0, height-1)
        end_x = end_y = None
        if end_xcol and end_ycol and end_xcol in g.columns and end_ycol in g.columns:
            raw_ex = to_float_series(g[end_xcol]).to_numpy(float)
            raw_ey = to_float_series(g[end_ycol]).to_numpy(float)
            end_x = np.clip(raw_ex*sx+x0, 0, width-1)
            end_y = np.clip(raw_ey*sy+y0, 0, height-1)
        tracks.append({"name": name, "x": x, "y": y, "end_x": end_x, "end_y": end_y,
                       "t": g["_t"].to_numpy(float), "rows": g.reset_index(drop=True)})
    return tracks, work


# -----------------------------------------------------------------------------
# Rendering engine with artist-facing controls
# -----------------------------------------------------------------------------
PALETTES = {
    "Салиентность": [(183,255,74),(220,245,125),(139,190,85),(235,220,130),(117,160,103)],
    "Тёплая": [(255,90,55),(255,174,75),(255,220,145),(190,74,55),(247,125,105)],
    "Холодная": [(65,205,255),(85,125,255),(125,235,230),(165,180,255),(70,145,190)],
    "Монохромная": [(245,245,245),(180,190,200),(120,135,150),(220,225,230),(90,105,120)],
    "Радужная": [(255,65,85),(255,170,55),(250,230,70),(65,220,130),(65,165,255),(180,90,255)],
}
MODE_INFO = {
    "COMPOSITION": ("Единая композиция", "Соберите одно произведение из слоёв, связанных с доступными данными взгляда."),
    "DATA VISUALIZER": ("Визуализация данных", "Показывает, где и как перемещался взгляд: точки фиксаций, линии саккад и области внимания."),
    "TRAJECTORY ART": ("Искусство траектории", "Превращает путь взгляда в самостоятельную графическую композицию. Исходная фотография может не использоваться."),
    "SOUND": ("Звуковое произведение", "Создаёт звуковую интерпретацию записи. Параметры ниже управляют диапазоном тонов, длительностью и паузами."),
    "LIGHT / COLOR": ("Свет и цвет", "Создаёт световую карту или абстрактную цветовую композицию на основе распределения взгляда."),
    "STIMULUS REMIX": ("Трансформация стимула", "Перерабатывает пиксели исходной фотографии по координатам, длительности фиксаций и векторам реальных саккад."),
    "COMPOSITE": ("Комбинированное произведение", "Объединяет несколько художественных слоёв: трансформированный стимул, траектории и световые следы."),
}
EFFECT_HELP = {
    "BLUR": "Размытие: выбранные области становятся мягкими. Можно оставить резкими области взгляда, а остальную фотографию размыть.",
    "GLITCH": "Цифровой сбой: цветовые каналы расходятся, появляются сдвинутые полосы и помехи.",
    "PIXEL": "Пикселизация: фотография превращается в крупную мозаику. Размер блоков задаёт степень огрубления.",
    "FRAGMENTATION": "Фрагментация: изображение разделяется на небольшие куски, которые немного смещаются относительно исходного места.",
    "DISINTEGRATION": "Дезинтеграция: фрагменты разлетаются, часть из них исчезает, а фотография теряет целостность.",
    "SCATTER": "Разлёт: отдельные фрагменты перемещаются дальше от исходных позиций, создавая ощущение рассыпания.",
    "EROSION": "Эрозия: части изображения постепенно стираются, открывая тёмный фон.",
    "RECONSTRUCTION": "Реконструкция: изображение собирается из разрозненных фрагментов. В динамике можно увидеть процесс сборки.",
    "DISPLACE": "Смещение: строки изображения сдвигаются, создавая волнообразную деформацию.",
    "VHS / ANALOG": "Аналоговые помехи: шум, сканирующие линии и эффект нестабильного видеосигнала.",
    "GHOSTING": "Послесвечение: фиксации оставляют полупрозрачные следы, похожие на остаточное изображение.",
    "NOISE": "Шум: поверх фотографии появляется зернистая цифровая текстура.",
    "FLICKER": "Мерцание: яркость изображения меняется во времени.",
    "DISSOLVE": "Растворение: фотография постепенно распадается на исчезающие фрагменты.",
    "MIRROR": "Зеркало: изображение отражается по горизонтали или вертикали.",
    "INVERT": "Инверсия: светлые и тёмные области меняются местами, цвета становятся негативными.",
    "GAZE PAINT": "Живопись взгляда: фотография пересобирается из цветовых фрагментов, взятых непосредственно в местах фиксаций. Размер и направление мазков зависят от длительности фиксаций и соседних саккад.",
    "GAZE WARP": "Деформация взглядом: реальные фиксации создают локальные поля смещения пикселей. Длительность и повторные посещения усиливают деформацию; тип поля задаёт втягивание, растяжение или вихрь.",
    "SACCADE SHATTER": "Осколки саккад: фрагменты вырезаются около начальных точек реальных саккад и перемещаются по их векторам. Направление и расстояние определяются конечными координатами, а не случайным разлётом.",
    "GAZE COLOR": "Цветовая память взгляда: области фиксаций перекрашиваются по локальной карте длительности и повторных посещений. Сама фотография сохраняется, но её цветовая структура перестраивается по рисунку взгляда.",
}


def draw_glow(draw, x, y, radius, color, alpha=150):
    for mul, a in [(2.6, alpha//5), (1.8, alpha//3), (1.0, alpha)]:
        r = max(1, radius*mul)
        draw.ellipse((x-r,y-r,x+r,y+r), fill=(*color,a))


def blend_overlay(base, overlay):
    if base.mode != "RGBA": base=base.convert("RGBA")
    if overlay.mode != "RGBA": overlay=overlay.convert("RGBA")
    return Image.alpha_composite(base,overlay).convert("RGB")


def draw_tracks(base, tracks, progress=1.0, mode="visual", settings=None):
    settings = settings or {}
    w, h = base.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay, "RGBA")
    palette = PALETTES.get(settings.get("palette", "Салиентность"), PALETTE)
    line_width = int(settings.get("line_width", max(2, int(min(w, h) * .003))))
    point_radius = int(settings.get("point_radius", 7))
    alpha = int(settings.get("opacity", 85)) * 255 // 100
    show_points = settings.get("show_points", True)
    show_lines = settings.get("show_lines", True)
    line_style = settings.get("line_style", "Сплошная")
    trail_fade = float(settings.get("trail_fade", 0.0))
    point_by_duration = bool(settings.get("point_by_duration", False))
    duration_col = settings.get("duration_col")
    min_point = int(settings.get("min_point_radius", max(2, point_radius // 2)))
    max_point = int(settings.get("max_point_radius", point_radius * 2))
    show_arrows = bool(settings.get("show_arrows", False))
    arrow_every = max(2, int(settings.get("arrow_every", 5)))
    show_start_end = bool(settings.get("show_start_end", True))
    show_sequence = bool(settings.get("show_sequence", False))
    glow_strength = int(settings.get("glow_strength", 150))

    for ti, tr in enumerate(tracks):
        color = palette[ti % len(palette)]
        n = max(1, int(len(tr["x"]) * progress))
        xs, ys = tr["x"][:n], tr["y"][:n]
        pts = list(zip(xs.tolist(), ys.tolist()))
        rows = tr.get("rows")
        event_col = settings.get("event_col")
        event_values = []
        typed_events = bool(rows is not None and event_col and event_col in rows.columns)
        if typed_events:
            event_values = rows[event_col].astype(str).str.lower().tolist()[:n]
        has_saccades = typed_events and any("saccade" in v or "саккад" in v for v in event_values)
        end_x = tr.get("end_x")
        end_y = tr.get("end_y")
        if show_lines and len(pts) > 1:
            if has_saccades and end_x is not None and end_y is not None:
                # Draw each recorded saccade from its actual start to end coordinates.
                for j, label in enumerate(event_values):
                    if j >= n or not ("saccade" in label or "саккад" in label):
                        continue
                    if j >= len(end_x) or not np.isfinite(end_x[j]) or not np.isfinite(end_y[j]):
                        continue
                    p1 = pts[j]; p2 = (float(end_x[j]), float(end_y[j]))
                    if line_style == "Пунктирная":
                        dist = max(1.0, math.hypot(p2[0]-p1[0], p2[1]-p1[1]))
                        steps = max(2, int(dist / max(3, line_width*3)))
                        for k in range(0, steps, 2):
                            a0=k/steps; a1=min(1,(k+1)/steps)
                            d.line(((p1[0]+(p2[0]-p1[0])*a0,p1[1]+(p2[1]-p1[1])*a0),
                                    (p1[0]+(p2[0]-p1[0])*a1,p1[1]+(p2[1]-p1[1])*a1)),
                                   fill=(*color,alpha),width=line_width)
                    else:
                        d.line((p1,p2),fill=(*color,alpha),width=line_width)
                    if show_arrows:
                        ang=math.atan2(p2[1]-p1[1],p2[0]-p1[0]); size=max(5,line_width*2.2)
                        left=(p2[0]-size*math.cos(ang-.55),p2[1]-size*math.sin(ang-.55))
                        right=(p2[0]-size*math.cos(ang+.55),p2[1]-size*math.sin(ang+.55))
                        d.polygon([p2,left,right],fill=(*color,alpha))
            elif line_style == "Пунктирная":
                for j in range(len(pts) - 1):
                    if j % 2 == 0:
                        d.line((pts[j], pts[j + 1]), fill=(*color, alpha), width=line_width)
            elif line_style == "Постепенно исчезающая":
                for j in range(len(pts) - 1):
                    a = int(alpha * (1 - trail_fade * (1 - j / max(1, len(pts)-1))))
                    d.line((pts[j], pts[j + 1]), fill=(*color, max(8, a)), width=line_width)
            else:
                d.line(pts, fill=(*color, alpha), width=line_width, joint="curve")
            if show_arrows and not has_saccades:
                for j in range(arrow_every - 1, len(pts), arrow_every):
                    x1, y1 = pts[j-1]; x2, y2 = pts[j]
                    ang = math.atan2(y2-y1, x2-x1)
                    size = max(5, line_width * 2.2)
                    left = (x2-size*math.cos(ang-.55), y2-size*math.sin(ang-.55))
                    right = (x2-size*math.cos(ang+.55), y2-size*math.sin(ang+.55))
                    d.polygon([(x2,y2), left, right], fill=(*color, alpha))

        
        dur_values = None
        if point_by_duration and duration_col and rows is not None and duration_col in rows.columns:
            dur_values = pd.to_numeric(rows[duration_col], errors="coerce").to_numpy()[:n]
            finite = dur_values[np.isfinite(dur_values)]
            if len(finite):
                lo, hi = float(np.min(finite)), float(np.max(finite))
            else:
                lo, hi = 0.0, 1.0
        else:
            lo, hi = 0.0, 1.0

        if show_points:
            for j, (x, y) in enumerate(pts):
                if typed_events and j < len(event_values) and ("saccade" in event_values[j] or "саккад" in event_values[j]):
                    continue
                rad = point_radius + (j % 4 if mode == "trajectory" else 0)
                if dur_values is not None and j < len(dur_values) and np.isfinite(dur_values[j]):
                    frac = (float(dur_values[j]) - lo) / max(1e-9, hi-lo)
                    rad = int(min_point + frac * (max_point - min_point))
                draw_glow(d, x, y, rad, color, min(230, glow_strength))
                d.ellipse((x-rad*.45, y-rad*.45, x+rad*.45, y+rad*.45),
                          fill=(*color, min(255, alpha+55)), outline=(*color, min(255,alpha+90)), width=1)
                if show_sequence and (j == 0 or j == len(pts)-1 or j % max(1,int(settings.get("sequence_every",5))) == 0):
                    d.text((x+rad+3, y-rad-3), str(j+1), fill=(*color, min(255,alpha+50)))

        if pts and show_start_end:
            sx, sy = pts[0]; ex, ey = pts[-1]
            if has_saccades and end_x is not None and len(end_x) and np.isfinite(end_x[min(n-1,len(end_x)-1)]):
                last_i=min(n-1,len(end_x)-1)
                if np.isfinite(end_y[last_i]): ex,ey=float(end_x[last_i]),float(end_y[last_i])
            rr = max(5, point_radius+3)
            d.ellipse((sx-rr,sy-rr,sx+rr,sy+rr), outline=(255,255,255,220), width=2)
            d.rectangle((ex-rr,ey-rr,ex+rr,ey+rr), outline=(255,255,255,220), width=2)

    return blend_overlay(base, overlay)

def make_heatmap(base, tracks, progress=1.0, settings=None):
    settings = settings or {}
    w, h = base.size
    heat = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(heat, "RGBA")
    palette = PALETTES.get(settings.get("palette", "Салиентность"), PALETTE)
    radius = int(settings.get("glow_radius", 46))
    opacity = int(settings.get("opacity", 65))
    core_ratio = float(settings.get("heat_core_ratio", .38))
    spread = float(settings.get("heat_spread", 1.0))
    shape = settings.get("heat_shape", "Круг")
    for ti, tr in enumerate(tracks):
        n = max(1, int(len(tr['x']) * progress))
        color = palette[ti % len(palette)]
        rows = tr.get("rows")
        event_col = settings.get("event_col")
        fixation_mask = None
        if rows is not None and event_col and event_col in rows.columns:
            labels = rows[event_col].astype(str).str.lower().tolist()[:n]
            if any("fixation" in v or "фиксац" in v for v in labels):
                fixation_mask = np.array([("fixation" in v or "фиксац" in v) for v in labels], dtype=bool)
        for idx, (x, y) in enumerate(zip(tr['x'][:n], tr['y'][:n])):
            if fixation_mask is not None and (idx >= len(fixation_mask) or not fixation_mask[idx]):
                continue
            rx = radius * spread
            ry = radius if shape == "Круг" else radius * .62
            d.ellipse((x-rx,y-ry,x+rx,y+ry), fill=(*color, int(opacity*.28)))
            d.ellipse((x-rx*core_ratio,y-ry*core_ratio,x+rx*core_ratio,y+ry*core_ratio),
                      fill=(*color, int(opacity)))
    heat = heat.filter(ImageFilter.GaussianBlur(max(1, int(settings.get("heat_blur", radius//2)))))
    return blend_overlay(base, heat)

def gaze_mask(size, tracks, progress=1.0, radius=58):
    w,h=size; m=Image.new("L",(w,h),0); d=ImageDraw.Draw(m)
    for tr in tracks:
        n=max(1,int(len(tr['x'])*progress))
        for x,y in zip(tr['x'][:n],tr['y'][:n]): d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=255)
    return m.filter(ImageFilter.GaussianBlur(max(1,radius//3)))


def _event_label(row, event_col):
    if not event_col or event_col not in row.index:
        return ""
    return str(row.get(event_col, "")).strip().lower()


def collect_gaze_events(tracks, progress, settings, wanted="fixation"):
    """Collect genuine fixation events from the selected rows; durations weight their influence."""
    result = []
    event_col = settings.get("event_col")
    duration_col = settings.get("duration_col")
    for ti, tr in enumerate(tracks):
        rows = tr.get("rows")
        if rows is None or len(rows) == 0:
            continue
        # Use the recording clock when it is available, rather than an arbitrary row count.
        times = pd.to_numeric(rows["_t"], errors="coerce").to_numpy(float) if "_t" in rows.columns else np.arange(len(rows), dtype=float)
        finite = times[np.isfinite(times)]
        track_t_min = float(np.min(finite)) if len(finite) else 0.0
        track_t_max = float(np.max(finite)) if len(finite) else max(1.0, float(len(rows)-1))
        if "_t" in rows.columns:
            times = pd.to_numeric(rows["_t"], errors="coerce").to_numpy(float)
            finite = times[np.isfinite(times)]
            if len(finite):
                cutoff = float(np.min(finite)) + float(progress) * (float(np.max(finite)) - float(np.min(finite)))
                active_idx = np.where(np.isfinite(times) & (times <= cutoff))[0]
                if len(active_idx) == 0 and progress > 0:
                    active_idx = np.array([int(np.nanargmin(times))])
            else:
                active_idx = np.arange(max(1, min(len(rows), int(math.ceil(len(rows) * float(progress))))))
        else:
            active_idx = np.arange(max(1, min(len(rows), int(math.ceil(len(rows) * float(progress))))))
        for j in active_idx:
            row = rows.iloc[int(j)]
            label = _event_label(row, event_col)
            if wanted == "fixation" and not ("fixation" in label or "фиксац" in label):
                continue
            if wanted == "saccade" and not ("saccade" in label or "саккад" in label):
                continue
            x = float(tr["x"][j]) if j < len(tr["x"]) else np.nan
            y = float(tr["y"][j]) if j < len(tr["y"]) else np.nan
            if not np.isfinite(x) or not np.isfinite(y):
                continue
            dur = 0.15
            if duration_col and duration_col in row.index:
                try:
                    raw = float(row[duration_col])
                    if np.isfinite(raw):
                        dur = raw if "sec" in str(duration_col).lower() else raw / 1000.0
                except Exception:
                    pass
            end_x = end_y = np.nan
            if wanted == "saccade":
                ex = tr.get("end_x"); ey = tr.get("end_y")
                if ex is not None and ey is not None and j < len(ex) and j < len(ey):
                    end_x, end_y = float(ex[j]), float(ey[j])
                if not np.isfinite(end_x) or not np.isfinite(end_y):
                    continue
            amplitude = 0.0
            amp_col = settings.get("amplitude_col")
            if amp_col and amp_col in row.index:
                try: amplitude = float(row[amp_col])
                except Exception: pass
            result.append({"x": x, "y": y, "end_x": end_x, "end_y": end_y,
                           "duration": max(0.01, dur), "amplitude": amplitude, "track": ti,
                           "index": int(j), "total": len(rows), "time": float(times[int(j)]) if int(j) < len(times) and np.isfinite(times[int(j)]) else float(j),
                           "time_min": track_t_min, "time_max": track_t_max})
    return result


def gaze_density_map(size, events, radius=65, duration_weight=True, revisit_weight=True):
    """Continuous pixel-level map built from actual fixation coordinates."""
    w, h = size
    field = np.zeros((h, w), dtype=np.float32)
    if not events:
        return field
    yy, xx = np.mgrid[0:h, 0:w]
    durations = np.array([e["duration"] for e in events], dtype=float)
    d_lo, d_hi = np.nanpercentile(durations, [5, 95]) if len(durations) > 1 else (durations[0], durations[0] + 1)
    revisit = {}
    for e in events:
        key = (int(e["x"] // max(12, radius*.45)), int(e["y"] // max(12, radius*.45)))
        revisit[key] = revisit.get(key, 0) + 1
    for e in events:
        x, y = e["x"], e["y"]
        sigma = max(4.0, radius * (0.65 + min(1.4, e["duration"] / max(.04, d_hi))))
        if duration_weight:
            weight = .35 + .65 * np.clip((e["duration"] - d_lo) / max(1e-6, d_hi-d_lo), 0, 1)
        else:
            weight = 1.0
        key = (int(x // max(12, radius*.45)), int(y // max(12, radius*.45)))
        if revisit_weight:
            weight *= min(2.8, 1.0 + .35 * (revisit.get(key, 1)-1))
        x0, x1 = max(0, int(x-3*sigma)), min(w, int(x+3*sigma+1))
        y0, y1 = max(0, int(y-3*sigma)), min(h, int(y+3*sigma+1))
        if x1 <= x0 or y1 <= y0: continue
        g = np.exp(-((xx[y0:y1, x0:x1]-x)**2 + (yy[y0:y1, x0:x1]-y)**2)/(2*sigma*sigma))
        field[y0:y1, x0:x1] += (g * weight).astype(np.float32)
    if field.max() > 0:
        field /= field.max()
    return field


def _bilinear_sample(rgb, map_x, map_y):
    h, w = rgb.shape[:2]
    x = np.clip(map_x, 0, w-1); y = np.clip(map_y, 0, h-1)
    x0 = np.floor(x).astype(np.int32); y0 = np.floor(y).astype(np.int32)
    x1 = np.minimum(x0+1, w-1); y1 = np.minimum(y0+1, h-1)
    wx = (x-x0)[..., None]; wy = (y-y0)[..., None]
    a = rgb[y0, x0].astype(np.float32); b = rgb[y0, x1].astype(np.float32)
    c = rgb[y1, x0].astype(np.float32); d = rgb[y1, x1].astype(np.float32)
    top = a*(1-wx)+b*wx; bot = c*(1-wx)+d*wx
    return np.clip(top*(1-wy)+bot*wy, 0, 255).astype(np.uint8)


def gaze_warp_art(image, events, settings):
    """Nonlinear inverse pixel remapping centered on actual fixations."""
    rgb = np.asarray(image.convert("RGB"), dtype=np.uint8)
    h, w = rgb.shape[:2]
    amount = float(settings.get("warp_amount", 38))
    radius = float(settings.get("warp_radius", 100))
    style = settings.get("warp_style", "Вихрь")
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx = np.zeros((h, w), dtype=np.float32); dy = np.zeros((h, w), dtype=np.float32)
    if not events: return image.copy()
    durations = np.array([e["duration"] for e in events], dtype=float)
    dmin, dmax = np.percentile(durations, [5,95]) if len(durations)>1 else (durations[0], durations[0]+.1)
    cell = max(12.0, radius * .45)
    revisit_counts = {}
    for e in events:
        key = (int(e["x"] // cell), int(e["y"] // cell))
        revisit_counts[key] = revisit_counts.get(key, 0) + 1
    revisit_weight = float(settings.get("warp_revisit_weight", .45))
    for e in events:
        cx, cy = e["x"], e["y"]
        duration_strength = .25 + .75*np.clip((e["duration"]-dmin)/max(1e-6,dmax-dmin),0,1)
        key = (int(cx // cell), int(cy // cell))
        revisit_strength = 1.0 + revisit_weight * min(2.0, max(0, revisit_counts.get(key, 1)-1))
        strength = min(1.8, duration_strength * revisit_strength)
        rr = radius * (0.7 + strength*.65)
        x0,x1=max(0,int(cx-3*rr)),min(w,int(cx+3*rr+1)); y0,y1=max(0,int(cy-3*rr)),min(h,int(cy+3*rr+1))
        if x1<=x0 or y1<=y0: continue
        X=xx[y0:y1,x0:x1]-cx; Y=yy[y0:y1,x0:x1]-cy
        g=np.exp(-(X*X+Y*Y)/(2*rr*rr))*strength
        if style == "Вихрь":
            dx[y0:y1,x0:x1] += (-Y/rr) * amount * g
            dy[y0:y1,x0:x1] += ( X/rr) * amount * g
        elif style == "Втягивание":
            dx[y0:y1,x0:x1] += (X/rr) * amount * g
            dy[y0:y1,x0:x1] += (Y/rr) * amount * g
        else:  # outward expansion
            dx[y0:y1,x0:x1] -= (X/rr) * amount * g
            dy[y0:y1,x0:x1] -= (Y/rr) * amount * g
    out = _bilinear_sample(rgb, xx+dx, yy+dy)
    return Image.fromarray(out, "RGB")


def gaze_paint_art(image, events, tracks, settings, saccades=None):
    """Rebuild a new canvas from small image samples taken at fixation locations."""
    src = image.convert("RGB")
    w, h = src.size
    surface = settings.get("paint_surface", "Тёмный холст")
    if surface == "Оригинал как подложка":
        canvas = src.copy().convert("RGBA")
    else:
        color = (245,242,230,255) if surface == "Светлая бумага" else (7,10,16,255)
        canvas = Image.new("RGBA", (w,h), color)
    if not events: return canvas.convert("RGB")
    src_rgba = src.convert("RGBA")
    brush_base = int(settings.get("paint_brush", 48))
    scatter = float(settings.get("paint_scatter", .25))
    opacity = int(settings.get("paint_opacity", 90))
    texture = float(settings.get("paint_texture", .35))
    rng = np.random.default_rng(int(settings.get("random_seed",4)))
    durations=np.array([e["duration"] for e in events],dtype=float)
    dmin,dmax=np.percentile(durations,[5,95]) if len(durations)>1 else (durations[0],durations[0]+.1)
    for idx,e in enumerate(events):
        frac=np.clip((e["duration"]-dmin)/max(1e-6,dmax-dmin),0,1)
        size=max(8,int(brush_base*(.55+frac*1.2)))
        x,y=e["x"],e["y"]
        # Sample actual image content at the current fixation, then enlarge it into a brush mark.
        patch=src_rgba.crop((int(x-size*.22),int(y-size*.22),int(x+size*.22),int(y+size*.22)))
        if patch.width<2 or patch.height<2: continue
        patch=patch.resize((size,max(4,int(size*(.35+texture)))),Image.Resampling.BICUBIC)
        # Direction follows the first subsequent measured saccade from this fixation.
        # If no saccade endpoint is available, fall back to the next fixation position.
        angle=0.0
        next_saccade = None
        if saccades:
            candidates = [sc for sc in saccades if sc.get("track") == e.get("track")
                          and sc.get("index", -1) >= e.get("index", -1)]
            if candidates:
                next_saccade = min(candidates, key=lambda sc: sc.get("index", 0))
        if next_saccade is not None:
            angle=math.degrees(math.atan2(next_saccade["end_y"]-y,next_saccade["end_x"]-x))
        elif idx+1<len(events):
            angle=math.degrees(math.atan2(events[idx+1]["y"]-y,events[idx+1]["x"]-x))
        patch=patch.rotate(-angle, resample=Image.Resampling.BICUBIC, expand=True)
        alpha=Image.new("L",patch.size,opacity*255//100)
        mask=Image.new("L",patch.size,0); md=ImageDraw.Draw(mask)
        md.ellipse((1,1,patch.width-2,patch.height-2),fill=255)
        mask=mask.filter(ImageFilter.GaussianBlur(max(1,int(size*.05))))
        mask=ImageChops.multiply(mask,alpha)
        patch.putalpha(mask)
        px=int(x-patch.width/2+rng.normal(0,scatter*size)); py=int(y-patch.height/2+rng.normal(0,scatter*size))
        canvas.alpha_composite(patch,(px,py))
    return canvas.convert("RGB")


def saccade_shatter_art(image, saccades, settings, progress=1.0):
    """Move image tiles along recorded saccade vectors; direction and distance come from measured endpoints."""
    base=image.convert("RGB")
    out=base.copy()
    tile=max(8,int(settings.get("saccade_tile",64)))
    travel=float(settings.get("saccade_travel",1.0))
    rotation=float(settings.get("saccade_rotation",.45))
    fade=float(settings.get("saccade_fade",.15))
    amplitude_weight=float(settings.get("saccade_amplitude_weight",0.0))
    amplitudes=np.array([float(e.get("amplitude",0.0)) for e in saccades],dtype=float)
    finite_amp=amplitudes[np.isfinite(amplitudes) & (amplitudes>=0)]
    amp_min=float(np.min(finite_amp)) if len(finite_amp) else 0.0
    amp_max=float(np.max(finite_amp)) if len(finite_amp) else 1.0
    bg=tuple(settings.get("background_rgb",(5,8,14)))
    active=[]
    # A saccade starts when its timestamp enters the animation. Each fragment then moves
    # along its own measured vector during a short event window.
    for e in saccades:
        total=max(1,int(e.get("total",1)))
        t0=float(e.get("time_min",0.0)); t1=float(e.get("time_max",max(1,total-1)))
        event_p=float(np.clip((float(e.get("time",t0))-t0)/max(1e-9,t1-t0),0,1))
        local=float(np.clip((progress-(event_p-.12))/.12,0,1))
        if progress >= event_p-.12:
            amp=float(e.get("amplitude",0.0))
            amp_norm=float(np.clip((amp-amp_min)/max(1e-9,amp_max-amp_min),0,1)) if np.isfinite(amp) else .5
            event_tile=max(8,int(tile*(1-amplitude_weight+amplitude_weight*(.65+.8*amp_norm))))
            active.append((e,local,event_tile))
    if not active:
        return out
    # Clear the source patches for events that have begun.
    erase=ImageDraw.Draw(out)
    for e,local,event_tile in active:
        sx,sy=e["x"],e["y"]
        rr=event_tile*.48
        erase.rectangle((sx-rr,sy-rr,sx+rr,sy+rr),fill=bg)
    # Re-place each sampled patch according to its own real saccade vector.
    for e,local,event_tile in active:
        sx,sy=e["x"],e["y"]; ex,ey=e["end_x"],e["end_y"]
        dx,dy=ex-sx,ey-sy
        angle=math.degrees(math.atan2(dy,dx))*rotation
        patch=base.crop((int(sx-event_tile/2),int(sy-event_tile/2),int(sx+event_tile/2),int(sy+event_tile/2)))
        if patch.width<3 or patch.height<3: continue
        patch=patch.rotate(-angle,resample=Image.Resampling.BICUBIC,expand=True)
        amp=float(e.get("amplitude",0.0))
        amp_norm=float(np.clip((amp-amp_min)/max(1e-9,amp_max-amp_min),0,1)) if np.isfinite(amp) else .5
        travel_factor=1-amplitude_weight+amplitude_weight*(.65+.7*amp_norm)
        dstx=sx+dx*travel*travel_factor*local; dsty=sy+dy*travel*travel_factor*local
        alpha=Image.new("L",patch.size,int(255*(1-fade*local)))
        out.paste(patch,(int(dstx-patch.width/2),int(dsty-patch.height/2)),alpha)
    return out


def gaze_color_art(image, events, settings):
    """Re-map hue/saturation/lightness under a duration/revisit weighted fixation field."""
    rgb=np.asarray(image.convert("RGB"),dtype=np.float32)
    h,w=rgb.shape[:2]
    field=gaze_density_map((w,h),events,radius=int(settings.get("color_radius",85)),duration_weight=True,revisit_weight=True)
    # Convert RGB to HSV without extra dependencies.
    arr=np.clip(rgb/255.0,0,1)
    mx=arr.max(axis=2); mn=arr.min(axis=2); diff=mx-mn
    hue=np.zeros((h,w),dtype=np.float32)
    nz=diff>1e-6
    r,g,b=arr[:,:,0],arr[:,:,1],arr[:,:,2]
    m=(mx==r)&nz; hue[m]=((g[m]-b[m])/diff[m])%6
    m=(mx==g)&nz; hue[m]=(b[m]-r[m])/diff[m]+2
    m=(mx==b)&nz; hue[m]=(r[m]-g[m])/diff[m]+4
    hue=hue/6.0
    sat=np.where(mx>0,diff/np.maximum(mx,1e-6),0)
    val=mx
    hue=(hue+field*float(settings.get("color_hue_shift",.45)))%1.0
    sat=np.clip(sat*(1+field*float(settings.get("color_saturation",1.3))),0,1)
    val=np.clip(val*(1+field*float(settings.get("color_brightness",.25))),0,1)
    # HSV -> RGB
    i=np.floor(hue*6).astype(int); f=hue*6-i
    p=val*(1-sat); q=val*(1-f*sat); t=val*(1-(1-f)*sat)
    out=np.zeros((h,w,3),dtype=np.float32)
    choices=[(val,t,p),(q,val,p),(p,val,t),(p,q,val),(t,p,val),(val,p,q)]
    for k,(rr,gg,bb) in enumerate(choices):
        mask=(i%6)==k; out[:,:,0][mask]=rr[mask]; out[:,:,1][mask]=gg[mask]; out[:,:,2][mask]=bb[mask]
    transformed=Image.fromarray(np.clip(out*255,0,255).astype(np.uint8),"RGB")
    mix=float(settings.get("color_mix",1.0))
    return Image.blend(image.convert("RGB"),transformed,max(0,min(1,mix)))


def apply_effect(image, effect, tracks, progress=1.0, settings=None, seed=4):
    settings=settings or {}; im=image.convert("RGB").copy(); w,h=im.size
    strength=float(settings.get("strength",.65)); rng=np.random.default_rng(seed)
    if effect in ("GAZE PAINT", "GAZE WARP", "SACCADE SHATTER", "GAZE COLOR"):
        if not settings.get("event_col"):
            raise ValueError("Для этого художественного преобразования укажите столбец типа события (например, type).")
        fixations=collect_gaze_events(tracks,progress,settings,"fixation")
        saccades=collect_gaze_events(tracks,1.0,settings,"saccade")
        if effect=="GAZE PAINT":
            if not fixations: raise ValueError("Для «Живописи взгляда» выберите события fixation / фиксации.")
            return gaze_paint_art(im,fixations,tracks,settings,saccades=saccades)
        if effect=="GAZE WARP":
            if not fixations: raise ValueError("Для деформации нужны события fixation / фиксации.")
            return gaze_warp_art(im,fixations,settings)
        if effect=="SACCADE SHATTER":
            if not saccades: raise ValueError("Для «Осколков саккад» нужны события saccade и конечные координаты end_x / end_y.")
            return saccade_shatter_art(im,saccades,settings,progress)
        if effect=="GAZE COLOR":
            if not fixations: raise ValueError("Для цветового преобразования нужны события fixation / фиксации.")
            return gaze_color_art(im,fixations,settings)
    if effect=="BLUR":
        blurred=im.filter(ImageFilter.GaussianBlur(float(settings.get("blur_radius",14))))
        mask=gaze_mask(im.size,tracks,progress,int(settings.get("influence_radius",58)))
        if settings.get("blur_outside",True): return Image.composite(im,blurred,mask)
        return Image.composite(blurred,im,mask)
    if effect=="GLITCH":
        a=np.asarray(im).copy(); shift=max(2,int(strength*float(settings.get("glitch_shift",26))))
        a[:,:,0]=np.roll(a[:,:,0],shift,axis=1); a[:,:,2]=np.roll(a[:,:,2],-shift,axis=1)
        band_h=max(1,int(settings.get("glitch_band_height",8)))
        for _ in range(max(3,int(strength*float(settings.get("glitch_bands",22))))):
            y=int(rng.integers(0,max(1,h-band_h))); dx=int(rng.integers(-shift*2,shift*2+1)); a[y:y+band_h]=np.roll(a[y:y+band_h],dx,axis=1)
        return Image.fromarray(a)
    if effect=="PIXEL":
        scale=max(3,int(settings.get("pixel_size",18))); small=im.resize((max(1,w//scale),max(1,h//scale)),Image.Resampling.BILINEAR)
        return small.resize((w,h),Image.Resampling.NEAREST)
    if effect in ("FRAGMENTATION","DISINTEGRATION","SCATTER"):
        arr=Image.new("RGB",(w,h),tuple(settings.get("background_rgb",(5,8,14))))
        tile=int(settings.get("fragment_size",48)); tile=max(8,tile)
        gaze_influence=float(settings.get("gaze_influence",.65))
        for y in range(0,h,tile):
            for x in range(0,w,tile):
                patch=im.crop((x,y,min(w,x+tile),min(h,y+tile)))
                cx=x+patch.width/2; cy=y+patch.height/2
                dists=[]
                for tr in tracks:
                    idx=min(len(tr['x'])-1,max(0,int(progress*(len(tr['x'])-1))))
                    dists.append(math.hypot(cx-tr['x'][idx],cy-tr['y'][idx]))
                dist=min(dists,default=9999)
                activation=min(.98, progress*.55 + gaze_influence*(1 if dist<tile*2 else .12))
                activated=rng.random()<activation
                if not activated: arr.paste(patch,(x,y)); continue
                shift_factor = float(settings.get("fragment_shift", .65))
                if effect=="FRAGMENTATION":
                    distance = tile * .12 * strength * shift_factor
                elif effect=="DISINTEGRATION":
                    distance = tile * .65 * strength * shift_factor
                else:
                    distance = tile * 1.35 * strength * shift_factor
                dx=int(rng.normal(0,distance)); dy=int(rng.normal(0,distance))
                # Optional directional drift makes the fragments feel less uniformly random.
                drift = float(settings.get("fragment_drift", 0.0)) * progress * strength * tile
                dy += int(drift)
                rotation = float(settings.get("fragment_rotation", 0.0)) * strength
                if rotation:
                    patch = patch.rotate(float(rng.uniform(-rotation, rotation)), resample=Image.Resampling.BICUBIC)
                vanish=(effect=="DISINTEGRATION" and rng.random()<float(settings.get("vanish_rate",.22))*strength) or (effect=="SCATTER" and rng.random()<float(settings.get("vanish_rate",.12))*strength)
                if effect == "DISINTEGRATION":
                    # The amount of breakup grows through the timeline, not just randomly per frame.
                    vanish = vanish or (rng.random() < max(0.0, progress-.55) * strength * .42)
                if not vanish: arr.paste(patch,(x+dx,y+dy))
        return arr
    if effect=="EROSION":
        mask=Image.new("L",(w,h),255); d=ImageDraw.Draw(mask)
        count=int(settings.get("erosion_count",75)*strength)
        bias=float(settings.get("erosion_gaze_bias",.55))
        centers=[]
        for tr in tracks:
            n=max(1,int(len(tr['x'])*progress))
            centers.extend(list(zip(tr['x'][:n],tr['y'][:n])))
        for _ in range(count):
            if centers and rng.random()<bias:
                cx,cy=centers[int(rng.integers(0,len(centers)))]
                x=int(np.clip(cx+rng.normal(0,w*.08),0,w-1)); y=int(np.clip(cy+rng.normal(0,h*.08),0,h-1))
            else:
                x=int(rng.integers(0,w)); y=int(rng.integers(0,h))
            r=int(rng.integers(3,max(4,int(settings.get("erosion_max_radius",45)*strength))))
            d.ellipse((x-r,y-r,x+r,y+r),fill=0)
        return Image.composite(im,Image.new("RGB",(w,h),tuple(settings.get("background_rgb",(4,7,12)))),mask.filter(ImageFilter.GaussianBlur(int(settings.get("erosion_edge",3)))))
    if effect=="RECONSTRUCTION":
        tile=int(settings.get("fragment_size",48)); patches=[]
        for y in range(0,h,tile):
            for x in range(0,w,tile): patches.append((x,y,im.crop((x,y,min(w,x+tile),min(h,y+tile)))))
        rng.shuffle(patches); out=Image.new("RGB",(w,h),(3,7,12)); reveal=max(1,int(len(patches)*progress))
        for x,y,p in patches[:reveal]: out.paste(p,(x,y))
        return out
    if effect=="DISPLACE":
        src=np.asarray(im); out=np.zeros_like(src); amp=int(settings.get("displace_amount",28)*strength)
        for y in range(h):
            dx=int(math.sin(y*float(settings.get("displace_frequency",.035)))*amp); out[y]=np.roll(src[y],dx,axis=0)
        return Image.fromarray(out)
    if effect=="VHS / ANALOG":
        a=np.asarray(im).astype(float); noise=rng.normal(0,float(settings.get("noise_amount",18))*strength,a.shape[:2])[:,:,None]
        a=np.clip(a+noise,0,255).astype(np.uint8); out=Image.fromarray(a); d=ImageDraw.Draw(out,"RGBA")
        shift=int(settings.get("vhs_color_shift",0)*strength)
        if shift:
            a=np.asarray(out).copy(); a[:,:,0]=np.roll(a[:,:,0],shift,axis=1); a[:,:,2]=np.roll(a[:,:,2],-shift,axis=1); out=Image.fromarray(a)
        d=ImageDraw.Draw(out,"RGBA")
        for y in range(0,h,max(2,int(settings.get("scanline_gap",4)))): d.line((0,y,w,y),fill=(150,210,230,28),width=1)
        return out
    if effect=="GHOSTING":
        out=im.convert("RGBA"); overlay=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(overlay)
        palette=PALETTES.get(settings.get("palette","Салиентность"),PALETTE)
        for ti,tr in enumerate(tracks):
            n=max(1,int(len(tr['x'])*progress)); color=palette[ti%len(palette)]
            for j,(x,y) in enumerate(zip(tr['x'][:n],tr['y'][:n])):
                alpha=int(25+int(settings.get("ghost_opacity",160))*(j/max(1,n-1))); r=int(settings.get("ghost_size",20)*strength)
                d.ellipse((x-r,y-r,x+r,y+r),fill=(*color,alpha))
        return blend_overlay(out,overlay.filter(ImageFilter.GaussianBlur(int(settings.get("ghost_blur",8)))))
    if effect=="NOISE":
        a=np.asarray(im).astype(float); n=rng.normal(0,float(settings.get("noise_amount",28))*strength,a.shape)
        return Image.fromarray(np.clip(a+n,0,255).astype(np.uint8))
    if effect=="FLICKER":
        rate=float(settings.get("flicker_min",.35)) + progress*(float(settings.get("flicker_max",1.35))-float(settings.get("flicker_min",.35)))
        return ImageEnhance.Brightness(im).enhance(max(.02,rate))
    if effect=="DISSOLVE":
        tile=max(4,int(settings.get("fragment_size",28)))
        out=Image.new("RGB",(w,h),tuple(settings.get("background_rgb",(4,7,12))))
        keep=max(0.0,1.0-progress*strength*float(settings.get("dissolve_speed",1.0)))
        for y in range(0,h,tile):
            for x in range(0,w,tile):
                if rng.random()<keep:
                    out.paste(im.crop((x,y,min(w,x+tile),min(h,y+tile))),(x,y))
        return out
    if effect=="MIRROR":
        mirrored=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT if settings.get("mirror_axis","По горизонтали")=="По горизонтали" else Image.Transpose.FLIP_TOP_BOTTOM)
        amount=float(settings.get("mirror_blend",1.0))
        return Image.blend(im,mirrored,max(0,min(1,amount)))
    if effect=="INVERT":
        inverted=Image.fromarray(255-np.asarray(im))
        amount=float(settings.get("invert_blend",1.0))
        return Image.blend(im,inverted,max(0,min(1,amount)))
    return im


def render_frame(base, mode, effect, tracks, progress, settings):
    palette=settings.get("palette","Салиентность")
    if mode=="COMPOSITION":
        return render_composition_frame(base, tracks, progress, settings)
    if mode=="DATA VISUALIZER":
        bg=base if settings.get("show_image",True) else Image.new("RGB",base.size,tuple(settings.get("background_rgb",(4,10,18))))
        if settings.get("show_heatmap",False): bg=make_heatmap(bg,tracks,progress,settings)
        return draw_tracks(bg,tracks,progress,"visual",settings)
    if mode=="TRAJECTORY ART":
        bg=base.copy() if settings.get("show_image",False) else Image.new("RGB",base.size,tuple(settings.get("background_rgb",(4,9,17))))
        if settings.get("show_grid",True):
            d=ImageDraw.Draw(bg,"RGBA"); w,h=bg.size
            spacing=max(8,int(settings.get("grid_spacing",48)))
            for x in range(0,w,spacing): d.line((x,0,x,h),fill=(34,78,103,42),width=1)
            for y in range(0,h,spacing): d.line((0,y,w,y),fill=(34,78,103,42),width=1)
        if settings.get("rings",False):
            ring_layer=Image.new("RGBA",bg.size,(0,0,0,0)); rd=ImageDraw.Draw(ring_layer,"RGBA")
            for tr in tracks:
                n=max(1,int(len(tr["x"])*progress))
                for x,y in zip(tr["x"][:n],tr["y"][:n]):
                    for ri in range(1,int(settings.get("ring_count",3))+1):
                        rr=int(settings.get("point_radius",7)*ri*2)
                        rd.ellipse((x-rr,y-rr,x+rr,y+rr),outline=(130,210,235,max(20,130//ri)),width=1)
            bg=blend_overlay(bg,ring_layer)
        return draw_tracks(bg,tracks,progress,"trajectory",settings)
    if mode=="LIGHT / COLOR":
        if settings.get("show_image",False): bg=ImageEnhance.Brightness(base).enhance(float(settings.get("show_image_brightness",.22)))
        else: bg=Image.new("RGB",base.size,tuple(settings.get("background_rgb",(2,5,12))))
        return make_heatmap(bg,tracks,progress,settings)
    if mode=="STIMULUS REMIX":
        transformed=apply_effect(base,effect,tracks,progress,settings,seed=int(settings.get("random_seed",4)))
        region=settings.get("effect_region","Всё изображение")
        if region != "Всё изображение":
            mask=gaze_mask(base.size,tracks,progress,int(settings.get("influence_radius",90)))
            if region == "Вне областей взгляда": mask=Image.eval(mask,lambda px:255-px)
            transformed=Image.composite(transformed,base,mask)
        return transformed
    if mode=="COMPOSITE":
        out=apply_effect(base,effect,tracks,progress,settings,seed=int(settings.get("random_seed",4))) if settings.get("layer_stimulus",True) else base.copy()
        if settings.get("layer_light",True): out=make_heatmap(out,tracks,progress,settings)
        if settings.get("layer_trajectory",True): out=draw_tracks(out,tracks,progress,"trajectory",settings)
        return out
    if mode=="SOUND":
        canvas=Image.new("RGB",base.size,(2,8,16)); d=ImageDraw.Draw(canvas,"RGBA"); w,h=canvas.size
        d.text((28,25),"GAZEMEDIA / SONIC SCORE",fill=(117,220,255,210))
        for ti,tr in enumerate(tracks):
            n=max(1,int(len(tr['x'])*progress)); col=PALETTES.get(palette,PALETTE)[ti%len(PALETTES.get(palette,PALETTE))]
            vals=np.interp(np.linspace(0,n-1,min(n,160)),np.arange(n),tr['x'][:n]); pts=[]
            for i,v in enumerate(vals):
                xx=25+i*(w-50)/max(1,len(vals)-1); yy=h/2+(v-w/2)*.28; pts.append((xx,yy))
            if len(pts)>1: d.line(pts,fill=(*col,220),width=int(settings.get("line_width",3)))
        return canvas
    return base.copy()



def draw_manual_regions(base, regions, settings=None):
    """Overlay manually annotated polygons without interpreting centroids as gaze events."""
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
        points = []
        for vertex in region.get("vertices") or []:
            try:
                x, y = float(vertex.get("x_px")), float(vertex.get("y_px"))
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


def draw_aoi_events(base, tracks, progress, settings=None):
    """Draw event coordinates coloured by their recorded AOI category; no AOI geometry is inferred."""
    settings = settings or {}
    aoi_col = settings.get("aoi_column")
    if not aoi_col:
        return base.convert("RGB")
    radius = max(2, min(40, int(settings.get("aoi_point_radius", 8))))
    alpha = max(0, min(255, int(settings.get("aoi_opacity", 220))))
    categories = settings.get("aoi_categories") or []
    palette = PALETTES.get(settings.get("aoi_palette", "Салиентность"), PALETTE)
    color_map = {str(value): palette[i % len(palette)] for i, value in enumerate(categories)}
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay, "RGBA")
    for track in tracks:
        rows = track.get("rows")
        if rows is None or aoi_col not in rows.columns:
            continue
        n = min(len(track.get("x", [])), len(rows))
        n = max(0, min(n, int(math.ceil(n * max(0.0, min(1.0, float(progress)))))))
        values = rows[aoi_col].astype("string").fillna("").tolist()
        for i in range(n):
            category = str(values[i]).strip()
            if not category:
                continue
            color = color_map.get(category, palette[0])
            x, y = float(track["x"][i]), float(track["y"][i])
            if not (math.isfinite(x) and math.isfinite(y)):
                continue
            draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=(*color, alpha),
                         outline=(245, 255, 230, min(255, alpha)), width=1)
    return Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")


def render_composition_frame(base, tracks, progress, settings):
    """Build one artwork by stacking independently configurable, data-driven layers."""
    layers = settings.get("composition_layers", [])
    out = base.convert("RGB").copy()
    visual_active = False

    # Layer 1: transform the actual stimulus pixels with selected gaze events.
    if "Преобразование изображения" in layers:
        transformed = apply_effect(
            out, settings.get("effect", "GAZE PAINT"), tracks, progress,
            settings, seed=int(settings.get("random_seed", 4))
        )
        mix = float(settings.get("image_mix", 1.0))
        out = Image.blend(out.convert("RGB"), transformed.convert("RGB"), max(0.0, min(1.0, mix)))
        visual_active = True

    # Layer 2: a fixation density field blended over the current image.
    if "Световое поле точек" in layers:
        light_settings = dict(settings)
        light_settings["opacity"] = int(settings.get("light_opacity", settings.get("opacity", 72)))
        light_settings["palette"] = settings.get("light_palette", settings.get("palette", "Салиентность"))
        out = make_heatmap(out, tracks, progress, light_settings)
        visual_active = True

    # Layer 3: individual paths and recorded saccade vectors.
    if "Графическая траектория" in layers:
        trajectory_settings = dict(settings)
        trajectory_settings["opacity"] = int(settings.get("trajectory_opacity", settings.get("opacity", 82)))
        trajectory_settings["palette"] = settings.get("trajectory_palette", settings.get("palette", "Салиентность"))
        out = draw_tracks(out, tracks, progress, "trajectory", trajectory_settings)
        visual_active = True

    if "События по AOI" in layers:
        out = draw_aoi_events(out, tracks, progress, settings)
        visual_active = True

    # Manual polygons remain geometric annotations, not fixation events.
    if "Ручные области" in layers:
        out = draw_manual_regions(out, settings.get("manual_regions", []), settings)
        visual_active = True

    # A sound-only artwork still gets a small, neutral visual score as its cover/preview.
    if not visual_active and "Звуковая дорожка" in layers:
        out = render_frame(base, "SOUND", "", tracks, progress, settings)

    return out


def generate_composition_frames(base, tracks, settings, frames=24, start_progress=0.0, end_progress=1.0):
    frames_out = []
    for i in range(frames):
        p = start_progress + (end_progress - start_progress) * ((i + 1) / frames)
        frames_out.append(render_composition_frame(base, tracks, p, settings).convert("RGB"))
    return frames_out


def detect_available_sources(data, event_col=None, duration_col=None, end_xcol=None,
                             end_ycol=None, aoi_col=None, xcol=None, ycol=None):
    """Report only modalities supported by real, populated columns in the selected table."""
    columns = list(data.columns)
    numeric = {}
    for col in columns:
        numeric[col] = pd.to_numeric(data[col], errors="coerce").notna().sum() > 0

    labels = data[event_col].dropna().astype(str).str.lower() if event_col and event_col in data.columns else pd.Series(dtype=str)
    has_fix = bool(labels.str.contains(r"fixation|фиксац", regex=True).any())
    has_clicks = bool(labels.str.contains(r"manual_click|^click$", regex=True).any())
    point_events = has_fix or has_clicks
    has_sacc = bool(labels.str.contains(r"saccade|саккад", regex=True).any())
    has_saccade_vectors = bool(has_sacc and end_xcol in columns and end_ycol in columns
                               and numeric.get(end_xcol, False) and numeric.get(end_ycol, False))

    def find_numeric(names):
        for col in columns:
            low = str(col).strip().lower()
            if any(token in low for token in names) and numeric.get(col, False):
                return col
        return None

    pupil_col = find_numeric(("pupil", "diameter", "зрач"))
    blink_col = None
    for col in columns:
        low = str(col).strip().lower()
        if any(token in low for token in ("blink", "морган")):
            blink_col = col
            break

    return {
        "coordinates": bool(xcol in columns and ycol in columns and numeric.get(xcol, False) and numeric.get(ycol, False)),
        "fixations": has_fix,
        "manual_clicks": has_clicks,
        "point_events": point_events,
        "saccades": has_sacc,
        "saccade_vectors": has_saccade_vectors,
        "duration": bool(duration_col in columns and numeric.get(duration_col, False)),
        "aoi": bool(aoi_col in columns and data[aoi_col].notna().any()),
        "amplitude_col": find_numeric(("amplitude_deg", "saccade_amplitude", "амплитуда")),
        "pupil_col": pupil_col,
        "blink_col": blink_col,
        "event_types": sorted(data[event_col].dropna().astype(str).unique().tolist()) if event_col and event_col in columns else [],
    }


def filter_tracks_by_event(tracks, event_col, wanted):
    """Keep only rows of a requested event class without losing coordinates or endpoints."""
    if not event_col:
        return tracks
    filtered = []
    for tr in tracks:
        rows = tr.get("rows")
        if rows is None or event_col not in rows.columns:
            continue
        labels = rows[event_col].astype(str).str.lower()
        if wanted == "fixation":
            mask = labels.str.contains(r"fixation|фиксац", regex=True, na=False).to_numpy()
        elif wanted == "saccade":
            mask = labels.str.contains(r"saccade|саккад", regex=True, na=False).to_numpy()
        else:
            mask = np.ones(len(rows), dtype=bool)
        if not mask.any():
            continue
        cp = dict(tr)
        cp["x"] = np.asarray(tr["x"])[mask]
        cp["y"] = np.asarray(tr["y"])[mask]
        if tr.get("end_x") is not None:
            cp["end_x"] = np.asarray(tr["end_x"])[mask]
            cp["end_y"] = np.asarray(tr["end_y"])[mask]
        cp["rows"] = rows.loc[mask].reset_index(drop=True)
        filtered.append(cp)
    return filtered


def render_composition_controls(sources, data, event_col, duration_col):
    """Compact layer-stacking UI. Controls appear only for data sources actually present."""
    st.markdown("#### Источники, обнаруженные в данных")
    status_cols = st.columns(4)
    source_status = [
        ("Координаты X/Y", sources["coordinates"]),
        ("Фиксации", sources["fixations"]),
        ("Ручные отметки", sources.get("manual_clicks", False)),
        ("Саккады с векторами", sources["saccade_vectors"]),
        ("Длительность", sources["duration"]),
        ("AOI", sources["aoi"]),
        ("Амплитуда саккады", bool(sources["amplitude_col"])),
        ("Диаметр зрачка", bool(sources["pupil_col"])),
        ("Моргания", bool(sources["blink_col"])),
    ]
    for i, (label, available) in enumerate(source_status):
        with status_cols[i % 4]:
            st.markdown(("🟢 **" if available else "⚪ **") + label + "**")
    missing = []
    if not sources["pupil_col"]: missing.append("диаметр зрачка — подходящего числового столбца нет")
    if not sources["blink_col"]: missing.append("моргания — отдельного столбца или событий моргания нет")
    if missing:
        st.caption("Не предлагаются как активные источники: " + "; ".join(missing) + ".")

    layer_options = []
    if sources["coordinates"]:
        layer_options.extend(["Преобразование изображения", "Графическая траектория"])
    if sources.get("point_events", sources["fixations"]):
        layer_options.append("Световое поле точек")
    if sources["fixations"] and sources["duration"]:
        layer_options.append("Звуковая дорожка")
    if sources.get("aoi") and sources.get("coordinates"):
        layer_options.append("События по AOI")
    manual_regions = [item for item in st.session_state.get("gm_manual_clicks", [])
                      if item.get("event_type") == "manual_region" and item.get("vertices")]
    if manual_regions:
        layer_options.append("Ручные области")

    default_layers = [x for x in ("Преобразование изображения", "Графическая траектория") if x in layer_options]
    previous_layers = st.session_state.get("gm_composition_layers")
    if previous_layers is not None and not set(previous_layers).issubset(set(layer_options)):
        st.session_state.pop("gm_composition_layers", None)
    layers = st.multiselect(
        "Добавьте слои в произведение", layer_options, default=default_layers,
        key="gm_composition_layers",
        help="Слои можно сочетать. Изменение фотографии формирует основу; графические и световые слои накладываются поверх неё; звук создаётся отдельно и воспроизводится встроенным плеером."
    )
    st.caption("Порядок наложения: изображение → световое поле → графическая траектория. Звук воспроизводится отдельной дорожкой.")

    cfg = {
        "composition_layers": layers,
        "palette": "Салиентность", "opacity": 82, "line_width": 4, "point_radius": 7,
        "show_points": True, "show_lines": True, "show_arrows": False,
        "glow_radius": 48, "heat_blur": 24, "heat_spread": 1.0,
        "heat_shape": "Круг", "heat_core_ratio": .38,
        "background_rgb": (4, 9, 17), "strength": .75,
        "random_seed": int(st.session_state.get("gm_random_seed", 4)),
        "duration_col": duration_col, "event_col": event_col,
    }

    if "Преобразование изображения" in layers:
        effects = []
        if sources["fixations"]:
            effects.extend(["GAZE PAINT", "GAZE WARP", "GAZE COLOR"])
        if sources["saccade_vectors"]:
            effects.append("SACCADE SHATTER")
        effects.extend(["BLUR", "GLITCH", "PIXEL", "FRAGMENTATION", "DISINTEGRATION", "SCATTER", "EROSION", "RECONSTRUCTION", "DISPLACE", "VHS / ANALOG", "GHOSTING", "NOISE", "DISSOLVE", "MIRROR", "INVERT"])
        st.markdown("#### Слой 1 · Преобразование изображения")
        if st.session_state.get("gm_comp_effect") not in effects:
            st.session_state.pop("gm_comp_effect", None)
        cfg["effect"] = st.selectbox("Как преобразовать фотографию", effects, key="gm_comp_effect",
                                     help="Gaze Paint / Warp / Color доступны только при наличии измеренных фиксаций; Saccade Shatter — при наличии саккад с конечными координатами. Ручные клики остаются отдельным типом точечных отметок.")
        st.info(EFFECT_HELP[cfg["effect"]])
        cfg["image_mix"] = ui_slider("Смешение с оригиналом", 0.0, 1.0, 1.0, .05, "gm_comp_image_mix",
                                      "0 — оставить оригинал, 1 — полностью заменить его преобразованной версией.")
        if cfg["effect"] in ("GAZE PAINT", "GAZE WARP", "GAZE COLOR"):
            if cfg["effect"] == "GAZE PAINT":
                cfg["paint_surface"] = ui_select("Основа живописи", ["Тёмный холст", "Светлая бумага", "Оригинал как подложка"], "gm_comp_paint_surface", "Выберите, останется ли фотография под мазками.")
                cfg["paint_brush"] = ui_slider("Базовый размер мазка", 8, 180, 52, 2, "gm_comp_paint_brush", "Размер мазка до поправки на длительность фиксации.")
                cfg["paint_scatter"] = ui_slider("Нерегулярность размещения", 0.0, 1.5, .25, .05, "gm_comp_paint_scatter", "Сдвигает мазки относительно точных координат фиксаций.")
                cfg["paint_opacity"] = ui_slider("Непрозрачность мазка (%)", 10, 100, 90, 5, "gm_comp_paint_opacity", "Определяет, насколько плотно цветовой фрагмент перекрывает холст.")
                cfg["paint_texture"] = ui_slider("Вытянутость мазка", .2, 2.5, .85, .05, "gm_comp_paint_texture", "Меняет пропорции перенесённых фрагментов.")
            elif cfg["effect"] == "GAZE WARP":
                cfg["warp_style"] = ui_select("Тип деформации", ["Вихрь", "Втягивание", "Растяжение"], "gm_comp_warp_style", "Выберите направление локального смещения пикселей.")
                cfg["warp_amount"] = ui_slider("Сила деформации (px)", 1, 180, 48, 1, "gm_comp_warp_amount", "Максимальная величина перемещения пикселей вокруг фиксаций.")
                cfg["warp_radius"] = ui_slider("Радиус воздействия (px)", 8, 260, 90, 2, "gm_comp_warp_radius", "Размер области вокруг каждой фиксации, где меняется изображение.")
                cfg["warp_revisit_weight"] = ui_slider("Усиление повторных посещений", 0.0, 1.5, .45, .05, "gm_comp_warp_revisit", "Повторные фиксации в близкой области усиливают локальную деформацию.")
            else:
                cfg["color_radius"] = ui_slider("Радиус цветового поля", 8, 240, 85, 2, "gm_comp_color_radius", "Размер цветовой области вокруг фиксаций.")
                cfg["color_hue_shift"] = ui_slider("Сдвиг оттенка", 0.0, 1.0, .45, .02, "gm_comp_color_hue", "Сдвигает оттенок по цветовому кругу в затронутых местах.")
                cfg["color_saturation"] = ui_slider("Усиление насыщенности", 0.0, 3.0, 1.3, .05, "gm_comp_color_sat", "Насколько интенсивно меняется насыщенность.")
                cfg["color_brightness"] = ui_slider("Изменение яркости", -0.8, 1.2, .25, .05, "gm_comp_color_bright", "Изменяет яркость в пределах поля фиксаций.")
                cfg["color_mix"] = ui_slider("Сила цветового преобразования", 0.0, 1.0, 1.0, .05, "gm_comp_color_mix", "Смешивает исходные цвета с результатом преобразования.")
        elif cfg["effect"] == "SACCADE SHATTER":
            cfg["saccade_tile"] = ui_slider("Размер фрагмента", 8, 180, 64, 2, "gm_comp_saccade_tile", "Размер области фотографии, переносимой по вектору саккады.")
            cfg["saccade_travel"] = ui_slider("Длина перемещения", 0.0, 2.5, 1.0, .05, "gm_comp_saccade_travel", "Масштабирует реальное смещение от начальной точки саккады к конечной.")
            cfg["saccade_rotation"] = ui_slider("Поворот фрагмента", 0.0, 1.0, .45, .05, "gm_comp_saccade_rotation", "Доля угла реального вектора, на которую поворачивается фрагмент.")
            cfg["saccade_fade"] = ui_slider("Прозрачность при переносе", 0.0, .9, .15, .05, "gm_comp_saccade_fade", "Насколько фрагмент становится прозрачным по мере перемещения.")
            if sources.get("amplitude_col"):
                cfg["saccade_amplitude_weight"] = ui_slider("Влияние амплитуды саккады", 0.0, 1.0, .55, .05, "gm_comp_saccade_amplitude", "Амплитуда из таблицы меняет масштаб фрагмента: более крупные саккады могут создавать более крупные осколки.")
        else:
            cfg["strength"] = ui_slider("Сила преобразования", 0.0, 1.0, .72, .02, "gm_comp_strength", "Общая выраженность выбранного эффекта.")
            if cfg["effect"] in ("FRAGMENTATION", "DISINTEGRATION", "SCATTER", "DISSOLVE", "RECONSTRUCTION"):
                cfg["fragment_size"] = ui_slider("Размер фрагментов", 6, 150, 28, 2, "gm_comp_fragment_size", "Мелкие фрагменты дают зернистую структуру, крупные — выраженную декомпозицию.")
                cfg["fragment_shift"] = ui_slider("Дальность перемещения", 0.0, 2.5, 1.0, .05, "gm_comp_fragment_shift", "Масштаб смещения фрагментов относительно их исходного положения.")
                cfg["fragment_rotation"] = ui_slider("Максимальный поворот", 0, 180, 45, 5, "gm_comp_fragment_rotation", "Максимальный угол поворота каждого фрагмента.")
                cfg["vanish_rate"] = ui_slider("Доля исчезающих фрагментов", 0.0, .95, .25, .05, "gm_comp_vanish", "Часть фрагментов, которые не возвращаются на холст.")
            elif cfg["effect"] == "BLUR":
                cfg["blur_radius"] = ui_slider("Степень размытия", 1, 90, 24, 1, "gm_comp_blur_radius", "Радиус размытия фотографии.")
                cfg["influence_radius"] = ui_slider("Радиус области взгляда", 8, 260, 75, 2, "gm_comp_blur_influence", "Размер локальной области, связанной с траекторией.")
                cfg["blur_outside"] = st.checkbox("Оставить резкими области взгляда", value=True, key="gm_comp_blur_outside")
            elif cfg["effect"] == "PIXEL":
                cfg["pixel_size"] = ui_slider("Размер пикселя", 2, 120, 24, 2, "gm_comp_pixel_size", "Размер блока при пикселизации.")
            elif cfg["effect"] == "GLITCH":
                cfg["glitch_shift"] = ui_slider("Смещение RGB-каналов", 1, 140, 28, 1, "gm_comp_glitch_shift", "Дистанция расхождения цветовых каналов.")
                cfg["glitch_bands"] = ui_slider("Количество полос", 1, 120, 24, 1, "gm_comp_glitch_bands", "Количество горизонтальных цифровых сбоев.")
                cfg["glitch_band_height"] = ui_slider("Высота полос", 1, 50, 8, 1, "gm_comp_glitch_height", "Высота каждой полосы.")

    if "Графическая траектория" in layers:
        st.markdown("#### Слой 2 · Графическая траектория")
        cfg["trajectory_palette"] = ui_select("Цветовая палитра", list(PALETTES), "gm_comp_palette", "Цвет линий и точек. При нескольких участниках цвета распределяются по дорожкам.")
        cfg["trajectory_opacity"] = ui_slider("Непрозрачность", 5, 100, 82, 5, "gm_comp_traj_opacity", "Плотность линий и точек.")
        cfg["show_lines"] = ui_check("Показывать саккады и соединения", True, "gm_comp_show_lines", "Отображает реальные векторы саккад, если они заданы в таблице; для ручной разметки показывает порядок точек.")
        cfg["show_points"] = ui_check("Показывать фиксации", True, "gm_comp_show_points", "Показывает отдельные точки записи или ручные отметки.")
        cfg["line_width"] = ui_slider("Толщина линии", 1, 24, 4, 1, "gm_comp_line_width", "Толщина графических линий.")
        cfg["point_radius"] = ui_slider("Радиус точки", 1, 36, 7, 1, "gm_comp_point_radius", "Размер узлов фиксаций.")
        cfg["show_arrows"] = ui_check("Стрелки направления", False, "gm_comp_arrows", "Добавляет указатели направления переходов.")

    if "Световое поле точек" in layers:
        st.markdown("#### Слой 3 · Световое поле точек")
        cfg["light_palette"] = ui_select("Палитра света", list(PALETTES), "gm_comp_light_palette", "Палитра световых областей.")
        cfg["glow_radius"] = ui_slider("Радиус свечения", 8, 220, 54, 2, "gm_comp_glow_radius", "Размер области вокруг фиксации.")
        cfg["light_opacity"] = ui_slider("Интенсивность света", 5, 100, 72, 5, "gm_comp_light_opacity", "Насколько заметны световые области.")
        cfg["heat_blur"] = ui_slider("Мягкость границ", 0, 120, 48, 2, "gm_comp_light_blur", "Размывает границы соседних световых областей.")
        cfg["heat_spread"] = ui_slider("Растяжение по горизонтали", .3, 2.5, 1.0, .1, "gm_comp_heat_spread", "Делает пятна шире или уже.")
        cfg["heat_shape"] = ui_select("Форма области", ["Круг", "Овал"], "gm_comp_heat_shape", "Определяет форму светового пятна.")

    if "Звуковая дорожка" in layers:
        st.markdown("#### Слой 4 · Звуковая дорожка")
        cfg["freq_min"] = ui_slider("Нижняя частота (Гц)", 40, 1000, 150, 10, "gm_comp_sound_fmin", "Нижняя граница синтезируемых тонов.")
        cfg["freq_max"] = ui_slider("Верхняя частота (Гц)", 100, 2400, 850, 10, "gm_comp_sound_fmax", "Верхняя граница. Должна быть выше нижней.")
        if cfg["freq_max"] <= cfg["freq_min"]: cfg["freq_max"] = cfg["freq_min"] + 100
        cfg["frequency_mapping"] = ui_select("Что управляет высотой тона", ["По координате X", "По координате Y", "По длительности фиксации", "По скорости перемещения"], "gm_comp_sound_mapping", "Связывает координаты или длительность событий с высотой тона.")
        cfg["waveform"] = ui_select("Форма волны", ["Синусоидальная", "Треугольная", "Прямоугольная", "Пилообразная"], "gm_comp_sound_wave", "Выберите характер тембра.")
        cfg["duration_scale"] = ui_slider("Масштаб длительности", .1, 4.0, 1.0, .05, "gm_comp_sound_duration", "Увеличивает или сокращает звуковые события.")
        cfg["event_gap"] = ui_slider("Пауза между событиями (сек.)", 0.0, .5, .035, .005, "gm_comp_sound_gap", "Промежуток тишины между звуковыми событиями.")
        cfg["volume"] = ui_slider("Громкость", .05, 1.0, .65, .05, "gm_comp_sound_volume", "Общий уровень звука.")
        cfg["harmonic"] = ui_slider("Дополнительный обертон", 0.0, 1.0, .2, .05, "gm_comp_sound_harmonic", "Добавляет второй частотный компонент.")
        cfg["pan_width"] = ui_slider("Ширина стереопанорамы", 0.0, 1.0, 1.0, .05, "gm_comp_sound_pan", "Распределяет события между левым и правым каналом по координате X.")

    if "События по AOI" in layers:
        st.markdown("#### Слой · События по AOI")
        aoi_col = st.session_state.get("gm_aoi_field")
        aoi_values = sorted(data[aoi_col].dropna().astype(str).unique().tolist()) if aoi_col and aoi_col in data.columns else []
        cfg["aoi_column"] = aoi_col
        cfg["aoi_categories"] = aoi_values
        cfg["aoi_point_radius"] = ui_slider("Размер маркера AOI", 2, 40, 8, 1, "gm_aoi_radius", "Радиус маркера в пикселях изображения.")
        cfg["aoi_opacity"] = ui_slider("Непрозрачность маркеров AOI", 10, 255, 220, 5, "gm_aoi_opacity", "Интенсивность цветных маркеров.")
        cfg["aoi_palette"] = ui_select("Палитра категорий AOI", list(PALETTES.keys()), "gm_aoi_palette", "Категории получают последовательные цвета выбранной палитры.")
        st.caption("Цвета кодируют значения столбца AOI. Границы областей не создаются, если их геометрии нет в исходных данных.")

    if "Ручные области" in layers:
        st.markdown("#### Слой 6 · Ручные области")
        st.caption(f"В композицию добавлено областей: {len(manual_regions)}. Геометрия не интерпретируется как фиксации.")
        cfg["region_opacity"] = ui_slider("Непрозрачность заливки", 0, 180, 34, 2, "gm_region_opacity", "Прозрачная заливка выделенных областей.")
        cfg["region_outline_opacity"] = ui_slider("Яркость контура", 0, 255, 220, 5, "gm_region_outline_opacity", "Интенсивность контура полигона.")
        cfg["region_line_width"] = ui_slider("Толщина контура", 1, 16, 3, 1, "gm_region_line_width", "Толщина границы области в пикселях.")
        cfg["region_show_labels"] = ui_check("Показывать подписи областей", True, "gm_region_show_labels", "Использует метку области или тип разметки.")
        cfg["manual_regions"] = manual_regions

    return cfg

def generate_animation_frames(base, mode, effect, tracks, settings, frames=24, start_progress=0.0, end_progress=1.0):
    frames_out=[]
    for i in range(frames):
        p=start_progress + (end_progress-start_progress) * ((i+1)/frames)
        frames_out.append(render_frame(base,mode,effect,tracks,p,settings).convert("RGB"))
    return frames_out


def generate_gif_from_frames(frames, frame_duration=100):
    imgs=[im.convert("P",palette=Image.Palette.ADAPTIVE) for im in frames]
    bio=io.BytesIO()
    imgs[0].save(bio,format="GIF",save_all=True,append_images=imgs[1:],duration=int(frame_duration),loop=0,optimize=True)
    bio.seek(0)
    return bio.getvalue()


def generate_mp4_from_frames(frames, fps=12):
    """Encode H.264 MP4 for an inline player with play/pause controls."""
    import imageio_ffmpeg
    if not frames:
        raise ValueError("Нет кадров для видео")
    w,h=frames[0].size
    fd,path=tempfile.mkstemp(suffix=".mp4")
    os.close(fd)
    writer=None
    try:
        writer=imageio_ffmpeg.write_frames(
            path, (w,h), fps=int(fps), codec="libx264", pix_fmt_in="rgb24",
            pix_fmt_out="yuv420p", macro_block_size=2,
            ffmpeg_log_level="error", quality=8
        )
        writer.send(None)
        for frame in frames:
            if frame.size != (w,h):
                frame=frame.resize((w,h),Image.Resampling.LANCZOS)
            writer.send(np.asarray(frame.convert("RGB"),dtype=np.uint8))
        writer.close(); writer=None
        with open(path,"rb") as f:
            return f.read()
    finally:
        if writer is not None:
            try: writer.close()
            except Exception: pass
        try: os.remove(path)
        except OSError: pass


def make_wav(tracks, duration_col, settings):
    import wave
    sample_rate=int(settings.get("sample_rate",44100))
    fmin=int(settings.get("freq_min",180)); fmax=int(settings.get("freq_max",800))
    duration_scale=float(settings.get("duration_scale",1.0)); gap=float(settings.get("event_gap",.035))
    volume=float(settings.get("volume",.7)); attack=float(settings.get("attack",.012)); release=float(settings.get("release",.04))
    harmonic=float(settings.get("harmonic",.2)); pan_width=float(settings.get("pan_width",1.0))
    waveform=settings.get("waveform","Синусоидальная")
    mapping=settings.get("frequency_mapping","По координате X")
    max_events=int(settings.get("max_events",2000))
    events=[]
    for ti,tr in enumerate(tracks):
        rows=tr["rows"]
        xs=tr["x"]; ys=tr["y"]
        for i,(x,y) in enumerate(zip(xs,ys)):
            if len(events)>=max_events: break
            if duration_col and duration_col in rows.columns:
                try: dur=float(pd.to_numeric(rows.iloc[i][duration_col],errors="coerce"))
                except Exception: dur=180
                if str(duration_col).lower().endswith("_sec") or "sec" in str(duration_col).lower():
                    dur=np.clip(dur if np.isfinite(dur) else .18,.04,2.0)*duration_scale
                else:
                    dur=np.clip(dur if np.isfinite(dur) else 180,40,2000)/1000*duration_scale
            else: dur=.13*duration_scale
            xnorm=np.clip(x/max(1,settings.get("image_width",960)),0,1)
            ynorm=np.clip(y/max(1,settings.get("image_height",600)),0,1)
            if mapping=="По координате Y": mapped=ynorm
            elif mapping=="По длительности фиксации" and duration_col and duration_col in rows.columns:
                raw=pd.to_numeric(rows.iloc[i][duration_col],errors="coerce")
                mapped=float(np.clip((raw if np.isfinite(raw) else 0)/1000,0,1.5)/1.5)
            elif mapping=="По скорости перемещения" and i>0:
                dx=float(xs[i]-xs[i-1]); dy=float(ys[i]-ys[i-1]); mapped=float(np.clip(math.hypot(dx,dy)/max(1,math.hypot(settings.get("image_width",960),settings.get("image_height",600)))*8,0,1))
            else: mapped=xnorm
            freq=fmin+mapped*(fmax-fmin)
            amp=volume*(.28+.72*(1-ynorm))
            pan=np.clip((xnorm-.5)*2*pan_width,-1,1)
            events.append((float(freq),float(dur),float(amp),float(pan)))
        if len(events)>=max_events: break
    if not events: events=[(220,.2,.15,0)]
    chunks=[]
    for freq,dur,amp,pan in events:
        n=max(1,int(dur*sample_rate)); t=np.arange(n)/sample_rate
        atk=max(1,int(attack*sample_rate)); rel=max(1,int(release*sample_rate))
        env=np.ones(n,dtype=np.float32)
        env[:min(n,atk)]=np.linspace(0,1,min(n,atk),endpoint=False)
        env[max(0,n-rel):]=np.minimum(env[max(0,n-rel):],np.linspace(1,0,min(n,rel)))
        phase=2*np.pi*freq*t
        if waveform=="Треугольная": fundamental=(2/np.pi)*np.arcsin(np.sin(phase))
        elif waveform=="Прямоугольная": fundamental=np.sign(np.sin(phase))
        elif waveform=="Пилообразная": fundamental=2*((freq*t)%1)-1
        else: fundamental=np.sin(phase)
        tone=amp*env*(fundamental+harmonic*np.sin(2*np.pi*freq*2.01*t))
        left_gain=math.sqrt((1-pan)/2); right_gain=math.sqrt((1+pan)/2)
        stereo=np.column_stack((tone*left_gain,tone*right_gain)).astype(np.float32)
        chunks.append(stereo)
        chunks.append(np.zeros((int(gap*sample_rate),2),dtype=np.float32))
    audio=np.concatenate(chunks,axis=0)
    peak=max(1.0,float(np.max(np.abs(audio))))
    pcm=np.int16(np.clip(audio/peak,-1,1)*32767)
    b=io.BytesIO()
    with wave.open(b,'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sample_rate); wf.writeframes(pcm.tobytes())
    return b.getvalue()

def get_upload_bytes(upload):
    if upload is None: return None
    upload.seek(0); return upload.read()


def read_data_from_bytes(filename, raw):
    if not raw: return make_demo_data()
    if filename.lower().endswith('.csv'):
        errors=[]
        for encoding in ('utf-8-sig','utf-8','cp1251'):
            try:
                sample = raw[:8192].decode(encoding, errors="ignore")  # The sample may end mid-way through a multibyte UTF-8 character.
                try:
                    delimiter = csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
                except csv.Error as exc:
                    raise ValueError('Не удалось определить разделитель CSV') from exc
                frame=pd.read_csv(io.BytesIO(raw),sep=delimiter,encoding=encoding)
                if frame.shape[1]<2: raise ValueError('CSV распознан как один столбец')
                return frame
            except Exception as exc: errors.append(str(exc))
        raise ValueError('Не удалось прочитать CSV: '+' | '.join(errors[-2:]))
    if filename.lower().endswith(('.xlsx','.xls')): return pd.read_excel(io.BytesIO(raw))
    raise ValueError('Поддерживаются CSV и XLSX')


def add_help(label, explanation):
    st.caption(f"ⓘ {explanation}")


def ui_slider(label, min_value, max_value, value, step, key, explanation):
    v=st.slider(label,min_value,max_value,value,step,key=key,help=explanation)
    add_help(label,explanation)
    return v


def ui_select(label, options, key, explanation, index=0):
    v=st.selectbox(label,options,index=index,key=key,help=explanation)
    add_help(label,explanation)
    return v


def ui_check(label, value, key, explanation):
    v=st.checkbox(label,value,key=key,help=explanation)
    add_help(label,explanation)
    return v


def render_controls(mode):
    cfg={"palette":"Салиентность","opacity":82,"line_width":4,"point_radius":7,"show_points":True,"show_lines":True,
         "glow_radius":48,"show_image":False,"show_grid":True,"strength":.65,"fragment_size":48,
         "gaze_influence":.65,"blur_radius":14,"influence_radius":58,"blur_outside":True,
         "pixel_size":18,"glitch_shift":26,"glitch_bands":22,"erosion_count":75,
         "displace_amount":28,"noise_amount":25,"ghost_size":20,"ghost_opacity":160,"ghost_blur":8,
         "layer_stimulus":True,"layer_light":True,"layer_trajectory":True,
         "freq_min":180,"freq_max":800,"duration_scale":1.0,"event_gap":.035,
         "frame_duration":100,"background_rgb":(4,9,17), "line_style":"Сплошная",
         "show_arrows":False,"show_start_end":True,"show_sequence":False,"trail_fade":0.0,
         "point_by_duration":False,"min_point_radius":4,"max_point_radius":16,
         "heat_core_ratio":.38,"heat_spread":1.0,"heat_blur":24,"heat_shape":"Круг",
         "fragment_shift":.65,"fragment_rotation":0.0,"fragment_drift":0.0,"vanish_rate":.22,
         "erosion_gaze_bias":.55,"erosion_max_radius":45,"erosion_edge":3,
         "effect_region":"Всё изображение","frequency_mapping":"По координате X",
         "waveform":"Синусоидальная","volume":.7,"attack":.012,"release":.04,
         "harmonic":.2,"pan_width":1.0,"max_events":2000}

    visual_modes=("DATA VISUALIZER","TRAJECTORY ART","LIGHT / COLOR","COMPOSITE")
    if mode in visual_modes:
        with st.expander("Цвет, фон и прозрачность",expanded=True):
            cfg["palette"]=ui_select("Цветовая палитра",list(PALETTES),f"{mode}_palette","Цвета назначаются линиям, точкам и участникам. Для нескольких участников используются последовательные цвета палитры.")
            cfg["opacity"]=ui_slider("Прозрачность следов",10,100,82,5,f"{mode}_opacity","Насколько плотными и заметными будут траектории и световые следы.")
            if mode in ("DATA VISUALIZER","COMPOSITE"):
                bg_name=ui_select("Цвет фона",["Тёмный сине-чёрный","Чёрный","Светлый","Пользовательский"],f"{mode}_bg","Фон влияет на контраст и общее настроение композиции.")
                bg_map={"Тёмный сине-чёрный":"#050A12","Чёрный":"#000000","Светлый":"#EEF1F2"}
                if bg_name=="Пользовательский":
                    bg_hex=st.color_picker("Свой цвет фона","#050A12",key=f"{mode}_custom_bg",help="Выберите любой цвет фона.")
                    add_help("Свой цвет фона","Цвет подложки, на которой будет построена композиция.")
                else: bg_hex=bg_map[bg_name]
                cfg["background_rgb"]=tuple(int(bg_hex[i:i+2],16) for i in (1,3,5))

    # Common controls for graphic layers.
    if mode in ("DATA VISUALIZER","TRAJECTORY ART","COMPOSITE"):
        with st.expander("Линии, точки и траектория",expanded=True):
            cfg["show_lines"]=ui_check("Показывать линии траектории",True,f"{mode}_show_lines","Соединяет последовательные точки и показывает непрерывность движения.")
            cfg["show_points"]=ui_check("Показывать точки фиксаций",True,f"{mode}_show_points","Отображает положения взгляда как отдельные узлы.")
            cfg["line_width"]=ui_slider("Толщина линии",1,30,5,1,f"{mode}_line_width","Увеличивает или уменьшает визуальную массу траектории.")
            cfg["line_style"]=ui_select("Стиль линии",["Сплошная","Пунктирная","Постепенно исчезающая"],f"{mode}_line_style","Выберите непрерывную линию, пунктир или след с плавным затуханием.")
            cfg["trail_fade"]=ui_slider("Сила затухания следа",0.0,1.0,.45,.05,f"{mode}_trail_fade","Работает для линии с постепенным исчезновением: старые участки становятся менее заметными.")
            cfg["point_radius"]=ui_slider("Размер точек",1,30,7,1,f"{mode}_point_radius","Базовый размер узлов, отмечающих координаты взгляда.")
            cfg["point_by_duration"]=ui_check("Размер точки зависит от длительности фиксации",False,f"{mode}_point_duration","Долгие фиксации будут отмечены более крупными точками. Нужен столбец длительности.")
            cfg["min_point_radius"]=ui_slider("Минимальный размер точки",2,20,4,1,f"{mode}_min_point","Нижняя граница размера точки при кодировании длительности фиксации.")
            cfg["max_point_radius"]=ui_slider("Максимальный размер точки",5,40,18,1,f"{mode}_max_point","Верхняя граница размера точки при кодировании длительности фиксации.")
            cfg["show_arrows"]=ui_check("Добавить стрелки направления",False,f"{mode}_arrows","Стрелки помогают визуально подчеркнуть направление последовательных переходов.")
            cfg["arrow_every"]=ui_slider("Частота стрелок",2,20,5,1,f"{mode}_arrow_every","Через сколько отрезков траектории появляется стрелка.")
            cfg["show_start_end"]=ui_check("Выделять начало и конец",True,f"{mode}_start_end","Начало отмечается окружностью, конец — квадратом.")
            cfg["show_sequence"]=ui_check("Показывать номера точек",False,f"{mode}_sequence","Добавляет номера рядом с частью координат. Может быть полезно для небольших записей.")
            cfg["sequence_every"]=ui_slider("Шаг нумерации",1,20,5,1,f"{mode}_seq_every","Номер будет показан через заданное количество точек.")
            cfg["glow_strength"]=ui_slider("Интенсивность свечения узлов",20,230,150,5,f"{mode}_glow","Определяет яркость ореола вокруг точек.")

    if mode=="DATA VISUALIZER":
        with st.expander("Состав визуализации",expanded=True):
            cfg["show_image"]=ui_check("Показывать исходную фотографию",True,"dv_image","Включено — данные накладываются на стимул. Выключено — они рисуются на цветном фоне.")
            cfg["show_heatmap"]=ui_check("Добавить тепловые области",False,"dv_heat","Добавляет мягкие области вокруг мест фиксаций.")
            cfg["glow_radius"]=ui_slider("Радиус тепловой области",8,180,48,2,"dv_gr","Размер области, которую занимает одна фиксация на тепловой карте.")
            cfg["heat_blur"]=ui_slider("Размытие тепловых областей",0,100,24,2,"dv_heat_blur","Большое значение объединяет соседние пятна в более плавные цветовые массы.")
            cfg["heat_shape"]=ui_select("Форма пятна",["Круг","Овал"],"dv_heat_shape","Определяет геометрию тепловых областей.")
            cfg["heat_spread"]=ui_slider("Растяжение пятен",0.3,2.5,1.0,.1,"dv_heat_spread","Увеличивает ширину тепловых областей.")
            cfg["heat_core_ratio"]=ui_slider("Размер яркого центра",0.1,.9,.38,.05,"dv_heat_core","Отношение яркого центра к внешней области пятна.")

    elif mode=="TRAJECTORY ART":
        with st.expander("Художественная форма траектории",expanded=True):
            bg=ui_select("Основа композиции",["Тёмный фон","Светлый фон","Пользовательский цвет","Исходная фотография"],"ta_bg","Выберите фон для самостоятельного рисунка траектории.")
            cfg["show_image"]=(bg=="Исходная фотография")
            if bg=="Светлый фон": cfg["background_rgb"]=(238,241,242)
            elif bg=="Пользовательский цвет":
                bg_hex=st.color_picker("Свой цвет фона","#050A12",key="ta_custom_bg",help="Выберите цвет подложки для графической траектории.")
                cfg["background_rgb"]=tuple(int(bg_hex[i:i+2],16) for i in (1,3,5))
            cfg["show_grid"]=ui_check("Координатная сетка",True,"ta_grid","Тонкая сетка создаёт вид технического чертежа или навигационной карты.")
            cfg["grid_spacing"]=ui_slider("Шаг сетки",12,120,48,4,"ta_grid_spacing","Расстояние между линиями координатной сетки.")
            cfg["rings"]=ui_check("Кольца вокруг точек",False,"ta_rings","Добавляет концентрические кольца вокруг точек фиксаций.")
            cfg["ring_count"]=ui_slider("Количество колец",1,6,3,1,"ta_ring_count","Количество концентрических контуров вокруг каждой точки.")

    elif mode=="LIGHT / COLOR":
        with st.expander("Световая композиция",expanded=True):
            bg=ui_select("Основа",["Чёрный фон","Пользовательский цвет","Исходная фотография затемнённая"],"lc_bg","Световые области можно разместить на чёрной подложке, выбранном цвете или поверх затемнённого стимула.")
            cfg["show_image"]=bg.startswith("Исходная")
            if bg=="Пользовательский цвет":
                bg_hex=st.color_picker("Цвет подложки","#02050C",key="lc_custom_bg",help="Выберите оттенок фона для световой композиции.")
                cfg["background_rgb"]=tuple(int(bg_hex[i:i+2],16) for i in (1,3,5))
            cfg["glow_radius"]=ui_slider("Радиус свечения",8,200,56,2,"lc_radius","Размер световых пятен: маленький радиус создаёт локальные точки, большой — широкие сияющие облака.")
            cfg["opacity"]=ui_slider("Интенсивность свечения",10,100,70,5,"lc_opacity","Насколько ярко проявляются световые области.")
            cfg["heat_blur"]=ui_slider("Мягкость границ",0,120,48,2,"lc_blur","Управляет размытием границ между световыми пятнами.")
            cfg["heat_spread"]=ui_slider("Растяжение по горизонтали",0.3,2.5,1.0,.1,"lc_spread","Делает световые пятна шире или уже.")
            cfg["heat_shape"]=ui_select("Форма света",["Круг","Овал"],"lc_shape","Определяет геометрию световых областей.")
            cfg["show_image_brightness"]=ui_slider("Яркость фотографии под светом",0.05,.8,.22,.05,"lc_base_brightness","Настраивает видимость исходного изображения под световыми областями.")

    elif mode=="STIMULUS REMIX":
        with st.expander("Выбор эффекта и область воздействия",expanded=True):
            effects=list(EFFECT_HELP)
            effect=ui_select("Художественный эффект",effects,"sr_effect","Выберите способ изменения фотографии. Краткое описание также появится ниже.",index=3)
            st.info(EFFECT_HELP[effect])
            if effect in ("GAZE PAINT", "GAZE WARP", "SACCADE SHATTER", "GAZE COLOR"):
                st.success("Это преобразование управляется событиями записи и меняет пиксели исходного изображения, а не только добавляет поверх него графику.")
            cfg["strength"]=ui_slider("Общая сила эффекта",0.0,1.0,.65,.05,"sr_strength","От едва заметного изменения до сильного искажения или разрушения изображения.")
            cfg["effect_region"]=ui_select("Где применять эффект",["Всё изображение","Рядом с траекторией взгляда","Вне областей взгляда"],"sr_region","Эффект можно применить ко всей фотографии, только возле следов взгляда или, наоборот, за их пределами.")
            cfg["influence_radius"]=ui_slider("Радиус области влияния взгляда",10,240,90,5,"sr_influence_radius","Определяет размер области вокруг точек взгляда, которая будет затронута эффектом.")
            cfg["background_rgb"]=(5,8,14)
        if effect == "GAZE PAINT":
            with st.expander("Параметры живописи взгляда",expanded=True):
                cfg["paint_surface"]=ui_select("Поверхность",["Тёмный холст","Светлая бумага","Оригинал как подложка"],"sr_paint_surface","Выберите, будет ли фотография подложкой или холст будет собран почти полностью из цветовых мазков, взятых в местах фиксаций.")
                cfg["paint_brush"]=ui_slider("Размер мазка",8,150,48,2,"sr_paint_brush","Размер фрагмента исходной фотографии, который переносится на холст в месте фиксации.")
                cfg["paint_scatter"]=ui_slider("Свободное отклонение мазков",0.0,1.5,.25,.05,"sr_paint_scatter","Небольшое отклонение делает композицию менее похожей на точную карту координат.")
                cfg["paint_opacity"]=ui_slider("Непрозрачность мазков",10,100,90,5,"sr_paint_opacity","Насколько плотно цветовые фрагменты перекрывают холст.")
                cfg["paint_texture"]=ui_slider("Вытянутость мазков",.2,2.5,1.0,.1,"sr_paint_texture","Меняет форму мазка от короткого пятна до длинного мазка.")
        elif effect == "GAZE WARP":
            with st.expander("Параметры деформации пикселей",expanded=True):
                cfg["warp_style"]=ui_select("Характер деформации",["Вихрь","Втягивание","Растяжение наружу"],"sr_warp_style","Каждая фиксация становится центром локального поля, которое закручивает, втягивает или растягивает окружающие пиксели.")
                cfg["warp_amount"]=ui_slider("Сила смещения пикселей",0,180,48,2,"sr_warp_amount","Максимальный сдвиг пикселей вокруг центров фиксаций.")
                cfg["warp_radius"]=ui_slider("Радиус деформации",12,260,100,4,"sr_warp_radius","Размер области вокруг фиксации, в которой изображение изгибается.")
        elif effect == "SACCADE SHATTER":
            with st.expander("Параметры фрагментов саккад",expanded=True):
                cfg["saccade_tile"]=ui_slider("Размер вырезаемого фрагмента",12,180,64,4,"sr_saccade_tile","Размер фрагмента, который берётся возле начала каждой реальной саккады.")
                cfg["saccade_travel"]=ui_slider("Перемещение по вектору саккады",0.0,2.5,1.0,.05,"sr_saccade_travel","Насколько далеко фрагмент перемещается в направлении фактической конечной точки саккады.")
                cfg["saccade_rotation"]=ui_slider("Влияние направления на поворот",0.0,1.5,.45,.05,"sr_saccade_rotation","Направление саккады задаёт угол поворота переносимого фрагмента.")
                cfg["saccade_fade"]=ui_slider("Прозрачность перемещённого фрагмента",0.0,.9,.15,.05,"sr_saccade_fade","Позволяет фрагментам оставаться плотными или становиться призрачными.")
        elif effect == "GAZE COLOR":
            with st.expander("Параметры цветовой памяти",expanded=True):
                cfg["color_radius"]=ui_slider("Радиус цветового влияния",8,240,85,4,"sr_color_radius","Определяет область, в которой длительность и повторные посещения фиксаций меняют цвет.")
                cfg["color_hue_shift"]=ui_slider("Сдвиг оттенка",0.0,1.0,.45,.02,"sr_color_hue","Меняет цветовой тон в областях, затронутых фиксациями.")
                cfg["color_saturation"]=ui_slider("Усиление насыщенности",0.0,3.0,1.3,.1,"sr_color_sat","Усиливает насыщенность в зонах более выраженного взгляда.")
                cfg["color_brightness"]=ui_slider("Изменение яркости",-0.8,1.2,.25,.05,"sr_color_bright","Осветляет или затемняет участки в зависимости от карты фиксаций.")
                cfg["color_mix"]=ui_slider("Смешение с оригиналом",0.0,1.0,1.0,.05,"sr_color_mix","Нулевая величина сохраняет оригинал, единица полностью применяет цветовое преобразование.")
        if effect in ("FRAGMENTATION","DISINTEGRATION","SCATTER","RECONSTRUCTION","DISSOLVE"):
            with st.expander("Параметры фрагментов",expanded=True):
                cfg["fragment_size"]=ui_slider("Размер фрагментов",4,160,40,4,"sr_tile","Мелкие фрагменты дают зернистое рассыпание, крупные — заметную мозаику.")
                cfg["fragment_shift"]=ui_slider("Дальность смещения",0.0,2.5,.9,.05,"sr_frag_shift","Насколько далеко фрагменты отходят от исходных мест.")
                cfg["fragment_rotation"]=ui_slider("Поворот фрагментов",0,180,18,2,"sr_frag_rotation","Максимальный случайный угол поворота отдельных фрагментов.")
                cfg["fragment_drift"]=ui_slider("Общее направление распада",-1.0,1.0,0.0,.05,"sr_frag_drift","Добавляет направленное движение фрагментов вверх или вниз.")
                cfg["gaze_influence"]=ui_slider("Влияние траектории взгляда",0.0,1.0,.65,.05,"sr_gaze","Насколько сильно фрагменты активируются рядом с положением взгляда.")
                cfg["vanish_rate"]=ui_slider("Доля исчезающих фрагментов",0.0,.9,.25,.05,"sr_vanish","Увеличивает число фрагментов, которые не остаются в кадре.")
                if effect=="DISSOLVE": cfg["dissolve_speed"]=ui_slider("Скорость растворения",0.1,2.5,1.0,.1,"sr_dissolve_speed","Определяет, насколько быстро части изображения исчезают по ходу динамической последовательности.")
        elif effect=="BLUR":
            with st.expander("Параметры размытия",expanded=True):
                cfg["blur_radius"]=ui_slider("Степень размытия",1,70,18,1,"sr_blur","Чем выше значение, тем сильнее размывается фотография.")
                cfg["influence_radius"]=ui_slider("Размер области взгляда",10,240,70,5,"sr_infl","Размер области, которая остаётся резкой или, наоборот, размытой.")
                cfg["blur_outside"]=ui_select("Что оставить резким?",["Области взгляда","Всё вне взгляда"],"sr_blurdir","Выберите, какие участки сохранят исходную резкость.")=="Области взгляда"
        elif effect=="PIXEL":
            with st.expander("Пикселизация",expanded=True):
                cfg["pixel_size"]=ui_slider("Размер пикселя",2,100,18,2,"sr_pixel","Увеличение размера блоков делает изображение более грубым и абстрактным.")
        elif effect=="GLITCH":
            with st.expander("Цифровой сбой",expanded=True):
                cfg["glitch_shift"]=ui_slider("Смещение цветовых каналов",1,120,26,1,"sr_glitch","Расстояние между смещёнными цветовыми каналами.")
                cfg["glitch_bands"]=ui_slider("Количество полос",1,100,22,1,"sr_bands","Количество горизонтальных полос цифрового сбоя.")
                cfg["glitch_band_height"]=ui_slider("Высота полос",1,40,8,1,"sr_band_height","Толщина каждой горизонтальной полосы-помехи.")
        elif effect=="EROSION":
            with st.expander("Разрушение и стирание",expanded=True):
                cfg["erosion_count"]=ui_slider("Количество разрушаемых участков",5,300,90,5,"sr_erosion","Количество отдельных пятен стирания изображения.")
                cfg["erosion_max_radius"]=ui_slider("Максимальный размер разрыва",5,120,45,5,"sr_erosion_radius","Максимальный радиус стираемых участков.")
                cfg["erosion_gaze_bias"]=ui_slider("Привязка разрушения к взгляду",0.0,1.0,.55,.05,"sr_erosion_bias","При высоком значении стирание чаще возникает рядом с точками взгляда.")
                cfg["erosion_edge"]=ui_slider("Мягкость края разрушения",0,24,3,1,"sr_erosion_edge","Резкие края напоминают вырезанные фрагменты, мягкие — растворение.")
        elif effect=="DISPLACE":
            with st.expander("Деформация изображения",expanded=True):
                cfg["displace_amount"]=ui_slider("Амплитуда смещения",1,120,28,1,"sr_displace","Максимальная величина сдвига строк изображения.")
                cfg["displace_frequency"]=ui_slider("Частота волны",0.005,.12,.035,.005,"sr_displace_freq","Частота волнообразной деформации: меньше — длинные волны, больше — частые колебания.")
        elif effect in ("NOISE","VHS / ANALOG"):
            with st.expander("Аналоговая фактура",expanded=True):
                cfg["noise_amount"]=ui_slider("Интенсивность шума",1,100,25,1,"sr_noise","Управляет количеством зерна и помех.")
                if effect=="VHS / ANALOG":
                    cfg["scanline_gap"]=ui_slider("Шаг сканирующих линий",2,16,4,1,"sr_scanline","Расстояние между горизонтальными линиями.")
                    cfg["vhs_color_shift"]=ui_slider("Цветовое смещение",0,30,8,1,"sr_vhs_shift","Дополнительное расхождение цветовых каналов для VHS-эффекта.")
        elif effect=="GHOSTING":
            with st.expander("Послесвечение и следы",expanded=True):
                cfg["ghost_size"]=ui_slider("Размер следа",2,90,20,1,"sr_ghost_size","Размер полупрозрачных пятен вокруг фиксаций.")
                cfg["ghost_opacity"]=ui_slider("Непрозрачность следа",10,240,160,5,"sr_ghost_opacity","Насколько ярко видны оставленные следы.")
                cfg["ghost_blur"]=ui_slider("Мягкость следа",0,50,8,1,"sr_ghost_blur","Размывает границы полупрозрачных следов.")
        elif effect=="FLICKER":
            with st.expander("Ритм мерцания",expanded=True):
                cfg["flicker_min"]=ui_slider("Минимальная яркость",0.0,1.0,.25,.05,"sr_flicker_min","Нижняя граница яркости во время затемнения.")
                cfg["flicker_max"]=ui_slider("Максимальная яркость",0.2,2.0,1.35,.05,"sr_flicker_max","Верхняя граница яркости во время вспышки.")
        elif effect=="MIRROR":
            with st.expander("Зеркальное преобразование",expanded=True):
                cfg["mirror_axis"]=ui_select("Ось отражения",["По горизонтали","По вертикали"],"sr_mirror_axis","Выберите направление зеркального отражения.")
                cfg["mirror_blend"]=ui_slider("Сила отражения",0.0,1.0,1.0,.05,"sr_mirror_blend","Смешивает оригинал и отражённую версию.")
        elif effect=="INVERT":
            with st.expander("Цветовая инверсия",expanded=True):
                cfg["invert_blend"]=ui_slider("Сила инверсии",0.0,1.0,1.0,.05,"sr_invert_blend","От частичного изменения цветов до полного негатива.")
        cfg["effect"]=effect

    elif mode=="COMPOSITE":
        with st.expander("Слои произведения",expanded=True):
            cfg["effect"]=ui_select("Преобразование фотографии",list(EFFECT_HELP),"co_effect","Выберите эффект нижнего слоя — исходной фотографии.",index=3)
            st.info(EFFECT_HELP[cfg["effect"]])
            cfg["strength"]=ui_slider("Сила преобразования",0.0,1.0,.55,.05,"co_strength","Интенсивность изменения фотографии.")
            cfg["layer_stimulus"]=ui_check("Показывать преобразованное изображение",True,"co_stim","Нижний слой — фотография с выбранным эффектом.")
            cfg["layer_light"]=ui_check("Добавить световые области",True,"co_light","Добавляет поверх изображения мягкие цветовые пятна.")
            cfg["layer_trajectory"]=ui_check("Добавить траектории и точки",True,"co_traj","Добавляет линии и узлы, отображающие движение взгляда.")
            cfg["glow_radius"]=ui_slider("Радиус световых областей",8,180,42,2,"co_glow","Размер световых пятен на композиции.")
            cfg["heat_blur"]=ui_slider("Мягкость световых областей",0,100,30,2,"co_heat_blur","Размытие границ светового слоя.")
            cfg["audio_layer"]=ui_check("Добавить звуковой слой",False,"co_audio","После настройки композиции ниже появится встроенный аудиоплеер.")

    elif mode=="SOUND":
        with st.expander("Тоновая палитра",expanded=True):
            cfg["freq_min"]=ui_slider("Нижняя граница частоты (Гц)",40,1000,180,10,"so_fmin","Минимальная высота тона, который может появиться в композиции.")
            cfg["freq_max"]=ui_slider("Верхняя граница частоты (Гц)",100,2400,800,10,"so_fmax","Максимальная высота тона. Должна быть выше нижней границы.")
            if cfg["freq_max"]<=cfg["freq_min"]: cfg["freq_max"]=cfg["freq_min"]+100
            cfg["frequency_mapping"]=ui_select("Что управляет высотой тона",["По координате X","По координате Y","По длительности фиксации","По скорости перемещения"],"so_mapping","Выберите характеристику данных, которая будет менять высоту звукового события.")
            cfg["waveform"]=ui_select("Форма звуковой волны",["Синусоидальная","Треугольная","Прямоугольная","Пилообразная"],"so_wave","Синус — мягкий чистый тон; треугольная волна — более округлый тембр; прямоугольная и пилообразная — более резкое звучание.")
        with st.expander("Ритм и длительность",expanded=True):
            cfg["duration_scale"]=ui_slider("Масштаб длительности событий",0.1,4.0,1.0,.05,"so_dur","Увеличивает или уменьшает длительность звуков, связанных с фиксациями.")
            cfg["event_gap"]=ui_slider("Пауза между событиями (сек.)",0.0,1.0,.035,.005,"so_gap","Определяет промежуток тишины между двумя звуковыми событиями.")
            cfg["max_events"]=ui_slider("Максимум звуковых событий",20,5000,2000,20,"so_max_events","Ограничивает длину композиции, если в записи очень много точек.")
            cfg["attack"]=ui_slider("Плавность появления звука (сек.)",0.001,.15,.012,.001,"so_attack","Задаёт, насколько мягко звук начинается.")
            cfg["release"]=ui_slider("Плавность затухания (сек.)",0.005,.3,.04,.005,"so_release","Задаёт, насколько мягко заканчивается каждое звуковое событие.")
        with st.expander("Тембр и пространство",expanded=True):
            cfg["volume"]=ui_slider("Громкость композиции",0.05,1.0,.65,.05,"so_volume","Общая громкость создаваемого звука.")
            cfg["harmonic"]=ui_slider("Дополнительный обертон",0.0,1.0,.2,.05,"so_harmonic","Добавляет к основному тону второй обертон и делает звук богаче.")
            cfg["pan_width"]=ui_slider("Ширина стереопанорамы",0.0,1.0,1.0,.05,"so_pan","Распределяет события по левому и правому каналу в зависимости от положения взгляда по горизонтали.")

    # General geometric adjustments: intentionally outside effect-specific groups.
    if mode in visual_modes or mode in ("STIMULUS REMIX",):
        with st.expander("Дополнительное управление данными",expanded=False):
            cfg["track_scale"]=ui_slider("Масштаб траектории",0.5,1.5,1.0,.05,f"{mode}_track_scale","Увеличивает или уменьшает расположение всех точек относительно центра изображения.")
            cfg["track_shift_x"]=ui_slider("Сдвиг по горизонтали (%)",-25,25,0,1,f"{mode}_shift_x","Сдвигает всю траекторию влево или вправо.")
            cfg["track_shift_y"]=ui_slider("Сдвиг по вертикали (%)",-25,25,0,1,f"{mode}_shift_y","Сдвигает всю траекторию вверх или вниз.")
            cfg["mirror_tracks"]=ui_check("Зеркально отразить траектории",False,f"{mode}_mirror_tracks","Отражает расположение координат относительно вертикальной оси изображения.")
    return cfg


def transform_tracks_for_art(tracks, settings, width, height):
    scale=float(settings.get("track_scale",1.0))
    sx=float(settings.get("track_shift_x",0))/100*width
    sy=float(settings.get("track_shift_y",0))/100*height
    mirror=bool(settings.get("mirror_tracks",False))
    out=[]
    for tr in tracks:
        cp={k:v for k,v in tr.items()}
        x=np.asarray(tr["x"],dtype=float).copy(); y=np.asarray(tr["y"],dtype=float).copy()
        cx,cy=width/2,height/2
        x=(x-cx)*scale+cx+sx; y=(y-cy)*scale+cy+sy
        if mirror: x=width-1-x
        cp["x"]=np.clip(x,0,width-1); cp["y"]=np.clip(y,0,height-1)
        if tr.get("end_x") is not None and tr.get("end_y") is not None:
            ex=(np.asarray(tr["end_x"],dtype=float)-cx)*scale+cx+sx
            ey=(np.asarray(tr["end_y"],dtype=float)-cy)*scale+cy+sy
            if mirror: ex=width-1-ex
            cp["end_x"]=np.clip(ex,0,width-1); cp["end_y"]=np.clip(ey,0,height-1)
        out.append(cp)
    return out


# -----------------------------------------------------------------------------
# Two-stage workflow: source selection -> creative studio
# -----------------------------------------------------------------------------
if "gm_step" not in st.session_state: st.session_state.gm_step="source"
if "gm_mode" not in st.session_state: st.session_state.gm_mode="COMPOSITION"

step=st.session_state.gm_step
workflow_steps = [
    ("source", "01", "SOURCE"),
    ("annotate", "02", "ANNOTATE"),
    ("studio", "03", "COMPOSITION"),
    ("export", "04", "EXPORT"),
]
active_index = {"source": 0, "annotate": 1, "studio": 2, "export": 3}.get(step, 2)
workflow_html = "<div class='gm-workflow'>"
for wi, (key, number, label) in enumerate(workflow_steps):
    state = "active" if wi == active_index else ("done" if wi < active_index else "")
    workflow_html += f"<div class='gm-step {state}'><span class='num'>{number}</span><span>{label}</span></div>"
    if wi < len(workflow_steps)-1:
        workflow_html += "<span class='gm-connector'></span>"
workflow_html += "</div>"
st.markdown(workflow_html, unsafe_allow_html=True)

# Portable project save/restore. This block runs before page widgets are created.
with st.expander("PROJECT FILE / Сохранить или открыть проект", expanded=False):
    st.caption("Один архив .gazemedia содержит исходное изображение, исходную таблицу, ручную разметку и настройки рабочего пространства. Исходные файлы сохраняются без преобразования.")
    current_df = st.session_state.get("gm_data_frame")
    project_bytes = build_project(
        st.session_state.get("gm_image_bytes"),
        st.session_state.get("gm_data_bytes"), current_df,
        dict(st.session_state),
        st.session_state.get("gm_image_name", "stimulus"),
        st.session_state.get("gm_data_name", "data.csv"),
    )
    st.download_button("↓ СОХРАНИТЬ ПРОЕКТ .GAZEMEDIA", data=project_bytes,
                       file_name="VESTIFORMA_project.gazemedia", mime="application/zip",
                       use_container_width=True, key="gm_project_download")
    project_upload = st.file_uploader("Открыть проект VESTIFORMA", type=["gazemedia", "zip"],
                                      key="gm_project_upload")
    if project_upload is not None:
        if st.button("ОТКРЫТЬ ВЫБРАННЫЙ ПРОЕКТ", type="primary", key="gm_project_restore"):
            try:
                restored = read_project(project_upload.getvalue())
                for key, value in restored["state"].items():
                    if key.startswith("gm_") and key not in {"gm_project_upload", "gm_project_restore"}:
                        st.session_state[key] = value
                st.session_state["gm_image_bytes"] = restored["image_bytes"]
                st.session_state["gm_image_name"] = restored["image_name"]
                if restored["data_bytes"]:
                    st.session_state["gm_data_bytes"] = restored["data_bytes"]
                    st.session_state["gm_data_name"] = restored["data_name"]
                    st.session_state["gm_data_frame"] = read_data_from_bytes(restored["data_name"], restored["data_bytes"])
                st.session_state["gm_step"] = restored["state"].get("gm_step", "source")
                st.success("Проект проверен и открыт. Исходные файлы и контрольные суммы совпадают.")
                st.rerun()
            except Exception as exc:
                st.error(f"Не удалось открыть проект: {exc}")

if step=="source":
    st.markdown("## Источники данных")
    st.write("Сначала загрузите фотографию-стимул и запись айтрекинга. Затем проверьте, какие столбцы содержат координаты и временные метки.")
    c1,c2=st.columns([1,1],gap="large")
    with c1:
        st.markdown("<div class='gm-kicker'>01A / STIMULUS IMAGE</div>",unsafe_allow_html=True)
        image_upload=st.file_uploader("Выберите изображение",type=["png","jpg","jpeg","webp"],key="gm_image_upload",help="Исходная фотография, которую рассматривал участник. В первой версии поддерживаются отдельные изображения, не видео.")
        if image_upload:
            raw_image=get_upload_bytes(image_upload); base_image=Image.open(io.BytesIO(raw_image)).convert("RGB")
            st.image(base_image,caption=f"{image_upload.name} · {base_image.width} × {base_image.height} px",use_container_width=True)
            st.session_state["gm_image_bytes"]=raw_image; st.session_state["gm_image_name"]=image_upload.name
        elif "gm_image_bytes" in st.session_state:
            base_image=Image.open(io.BytesIO(st.session_state["gm_image_bytes"])).convert("RGB")
            st.image(base_image,caption=f"{st.session_state.get('gm_image_name','Изображение')} · {base_image.width} × {base_image.height} px",use_container_width=True)
        else:
            base_image=make_demo_image(); st.image(base_image,caption="Демонстрационное изображение — замените его своей фотографией",use_container_width=True)
            st.warning("Загружено демонстрационное изображение. Для художественной обработки используйте именно ту картинку, которую рассматривал участник.")
    with c2:
        st.markdown("<div class='gm-kicker'>01B / EYE-TRACKING DATA</div>",unsafe_allow_html=True)
        data_upload=st.file_uploader("Выберите таблицу с данными",type=["csv","xlsx","xls"],key="gm_data_upload",help="Таблица с координатами взгляда. CSV с разделителями запятая или точка с запятой поддерживаются.")
        data_error=None
        if data_upload:
            raw_data=get_upload_bytes(data_upload); filename=data_upload.name
            st.session_state["gm_data_bytes"]=raw_data; st.session_state["gm_data_name"]=filename
        elif "gm_data_bytes" in st.session_state:
            raw_data=st.session_state["gm_data_bytes"]; filename=st.session_state.get("gm_data_name","data.csv")
        else:
            raw_data=None; filename="demo.csv"
        try: data=read_data_from_bytes(filename,raw_data)
        except Exception as exc: data=make_demo_data(); data_error=str(exc)
        if data_error: st.error(data_error)
        st.caption(f"{len(data):,} строк · {len(data.columns)} столбцов".replace(","," "))
        st.dataframe(data.head(8),use_container_width=True,height=210)
        stimulus_col = guess_optional_col(list(data.columns), ["stimulus", "image", "стимул", "изображение"])
        if stimulus_col and data[stimulus_col].notna().any():
            stimulus_names = sorted(data[stimulus_col].dropna().astype(str).unique().tolist())
            st.caption("В таблице указанный стимул: " + ", ".join(stimulus_names[:4]))
            loaded_image_name = st.session_state.get("gm_image_name")
            if loaded_image_name and stimulus_names and not any(loaded_image_name.lower() == str(v).lower() for v in stimulus_names):
                st.warning("Имя загруженного изображения не совпадает с названием стимула в таблице. Проверьте, что выбран правильный файл.")

    st.markdown("### Сопоставление данных")
    st.caption("Программа попробует определить столбцы автоматически. Проверьте выбор перед переходом в студию.")
    cols=list(data.columns)
    x_guess=guess_col(cols,["x_px","gaze_x","x_pos","point_x","x"])
    y_guess=guess_col(cols,["y_px","gaze_y","y_pos","point_y","y"])
    t_guess=guess_col(cols,["start_sec","timestamp","time_ms","time","start"])
    p_guess=guess_col(cols,["participant","subject","char_имя","result_name","user","id"])
    d_guess=guess_col(cols,["dur_sec","duration_ms","duration","fixation_duration"])
    a,b,c,d,e=st.columns(5)
    with a: xcol=st.selectbox("Координата X",cols,index=cols.index(x_guess) if x_guess in cols else 0,key="gm_xcol",help="Горизонтальная координата точки взгляда.")
    with b: ycol=st.selectbox("Координата Y",cols,index=cols.index(y_guess) if y_guess in cols else min(1,len(cols)-1),key="gm_ycol",help="Вертикальная координата точки взгляда.")
    with c: participant_col=st.selectbox("Столбец участника",["— нет —"]+cols,index=(cols.index(p_guess)+1 if p_guess in cols else 0),key="gm_participant_col",help="Нужен для выбора одного участника или группового произведения.")
    with d: time_col=st.selectbox("Время / порядок",["— нет —"]+cols,index=(cols.index(t_guess)+1 if t_guess in cols else 0),key="gm_time_col",help="Определяет порядок появления координат во времени.")
    with e: duration_col=st.selectbox("Длительность события",["— нет —"]+cols,index=(cols.index(d_guess)+1 if d_guess in cols else 0),key="gm_duration_col",help="Используется в звуковом режиме, если в таблице есть длительности фиксаций.")
    with st.expander("Дополнительные поля: саккады, типы событий и области (AOI)",expanded=False):
        event_guess=guess_optional_col(cols,["type","event_type","event"])
        endx_guess=guess_optional_col(cols,["end_x_px","end_x","x_end","x2"])
        endy_guess=guess_optional_col(cols,["end_y_px","end_y","y_end","y2"])
        aoi_guess=guess_optional_col(cols,["aoi","area_of_interest"])
        q1,q2,q3,q4=st.columns(4)
        with q1: event_col=st.selectbox("Тип события",["— нет —"]+cols,index=(cols.index(event_guess)+1 if event_guess in cols else 0),key="gm_event_col",help="Позволяет отличать фиксации, саккады и другие события. При наличии столбца type саккады будут рисоваться по начальной и конечной координатам.")
        with q2: end_xcol=st.selectbox("Конечная X саккады",["— нет —"]+cols,index=(cols.index(endx_guess)+1 if endx_guess in cols else 0),key="gm_end_x_col",help="Координата завершения саккады. Используется для точного изображения направления и длины движения.")
        with q3: end_ycol=st.selectbox("Конечная Y саккады",["— нет —"]+cols,index=(cols.index(endy_guess)+1 if endy_guess in cols else 0),key="gm_end_y_col",help="Вертикальная координата завершения саккады.")
        with q4: aoi_col=st.selectbox("Столбец AOI",["— нет —"]+cols,index=(cols.index(aoi_guess)+1 if aoi_guess in cols else 0),key="gm_aoi_col",help="Позволяет строить произведение по выбранной области интереса.")
    _x_numeric = pd.to_numeric(data[xcol], errors="coerce").dropna()
    _y_numeric = pd.to_numeric(data[ycol], errors="coerce").dropna()
    _pixel_fit = bool(len(_x_numeric) and len(_y_numeric) and _x_numeric.min() >= 0 and _y_numeric.min() >= 0
                       and _x_numeric.max() < base_image.width and _y_numeric.max() < base_image.height)
    _coord_default = 0 if _pixel_fit else 3
    coord_mode=st.radio("Система координат",["Пиксели изображения","Нормированные 0–1","Проценты 0–100","Автомасштабирование"],horizontal=True,index=_coord_default,help="Выберите, в каких единицах записаны координаты. Если пиксельные координаты выходят за размер картинки, приложение предлагает автомасштабирование.",key="gm_coord_mode")
    if coord_mode == "Пиксели изображения" and not _pixel_fit:
        st.warning(f"Часть координат выходит за границы загруженного изображения {base_image.width} × {base_image.height}. Проверьте размер стимула или выберите автомасштабирование.")
    st.caption("Подсказка: если координаты уже заданы в пикселях исходной фотографии, выберите «Пиксели изображения». Если значения лежат между 0 и 1, выберите нормированный диапазон.")

    test_tracks=[]; test_error=None
    try:
        test_tracks,_=prepare_tracks(data,xcol,ycol,None,"Сохранить индивидуальность",None,None if time_col=="— нет —" else time_col,
                                     coord_mode,base_image.width,base_image.height)
    except Exception as exc: test_error=str(exc)
    good=sum(len(t["x"]) for t in test_tracks)
    m1,m2,m3=st.columns(3)
    m1.metric("Распознано координат",good)
    m2.metric("Участников / дорожек",len(test_tracks))
    m3.metric("Размер стимула",f"{base_image.width} × {base_image.height}")
    if test_error: st.error(f"Не удалось проверить координаты: {test_error}")
    elif good==0: st.warning("Не найдены пригодные числовые координаты. Проверьте X и Y.")
    else: st.success("Данные распознаны. Можно переходить к настройке художественного результата.")

    if st.button("ОТКРЫТЬ ХУДОЖЕСТВЕННУЮ СТУДИЮ →",type="primary",use_container_width=True,disabled=(good==0 or test_error is not None)):
        st.session_state["gm_data_frame"]=data
        # Copy widget values to non-widget keys before changing workflow step.
        # Streamlit does not allow assigning gm_xcol/gm_ycol after their selectboxes
        # have been instantiated in this run. Widget keys may also be cleaned up
        # when the source screen is no longer rendered, so keep durable copies.
        st.session_state["gm_selected_xcol"]=xcol
        st.session_state["gm_selected_ycol"]=ycol
        st.session_state["gm_participant_field"]=None if participant_col=="— нет —" else participant_col
        st.session_state["gm_time_field"]=None if time_col=="— нет —" else time_col
        st.session_state["gm_duration_field"]=None if duration_col=="— нет —" else duration_col
        st.session_state["gm_event_field"]=None if event_col=="— нет —" else event_col
        st.session_state["gm_end_x_field"]=None if end_xcol=="— нет —" else end_xcol
        st.session_state["gm_end_y_field"]=None if end_ycol=="— нет —" else end_ycol
        st.session_state["gm_aoi_field"]=None if aoi_col=="— нет —" else aoi_col
        st.session_state["gm_coord_field"]=coord_mode
        st.session_state["gm_data_origin"]="eye_tracking"
        st.session_state["gm_step"]="studio"; st.rerun()

    st.markdown("---")
    st.markdown("### Нет айтрекинга? Можно разметить изображение вручную")
    st.write("Расставляйте точки кликами. Каждая отметка сохраняется с координатами, порядком, категорией и инструкцией — например, как субъективно замеченная область или объект, который нужно было найти по заданию.")
    if st.button("РАСКЛИКАТЬ ИЗОБРАЖЕНИЕ →", use_container_width=True, key="gm_open_click_annotation"):
        st.session_state["gm_data_origin"]="manual_clicks"
        st.session_state["gm_manual_clicks"]=[]
        st.session_state["gm_click_started_at"]=time.time()
        st.session_state["gm_step"]="annotate"
        st.rerun()

elif step=="annotate":
    st.markdown("## Ручная разметка")
    st.write(
        "Отмечайте точки на изображении. Каждая отметка сохраняется как ручной выбор "
        "по инструкции или субъективная отметка — не как измеренная фиксация взгляда."
    )
    if not st.session_state.get("gm_image_bytes"):
        st.warning("Сначала загрузите изображение на предыдущем экране.")
        if st.button("← Вернуться к выбору изображения"):
            st.session_state["gm_step"] = "source"
            st.rerun()
    else:
        raw_bytes = st.session_state["gm_image_bytes"]
        base_image = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
        image_hash = hashlib.sha256(raw_bytes).hexdigest()
        clicks = st.session_state.setdefault("gm_manual_clicks", [])
        st.session_state.setdefault("gm_annotation_session_id", str(uuid.uuid4()))
        saved_image_hash = st.session_state.get("gm_annotation_image_sha256")
        row_hashes = {str(item.get("image_sha256")) for item in clicks if item.get("image_sha256")}
        image_mismatch = bool(
            clicks and (
                (saved_image_hash and saved_image_hash != image_hash)
                or (row_hashes and row_hashes != {image_hash})
            )
        )
        if clicks and not saved_image_hash and not row_hashes:
            # Legacy annotations had no image fingerprint; require explicit reset rather than guessing.
            image_mismatch = True
        if not clicks:
            st.session_state["gm_annotation_image_sha256"] = image_hash
        st.session_state.setdefault("gm_annotation_started_at", time.time())
        st.session_state.setdefault("gm_annotation_batch_id", 1)
        st.session_state.setdefault("gm_annotation_batch_started_at", time.time())
        st.session_state.setdefault("gm_last_click_time", None)

        left, right = st.columns([1.35, 1], gap="large")
        with right:
            if image_mismatch:
                st.error(
                    "Загружено другое изображение, чем то, на котором были поставлены текущие отметки. "
                    "Чтобы не смешать координаты разных стимулов, новые клики заблокированы. "
                    "Скачайте старую разметку при необходимости, затем нажмите «Очистить все отметки»."
                )

            st.markdown("### Восстановить ранее сохранённую разметку")
            restore_file = st.file_uploader(
                "Импорт CSV или JSON разметки", type=["csv", "json"],
                key="gm_annotation_restore_upload",
                help="Импортированные точки будут добавлены к текущей сессии только если они относятся к этому же изображению."
            )
            if restore_file is not None:
                try:
                    raw_restore = restore_file.getvalue()
                    if restore_file.name.lower().endswith(".json"):
                        payload = json.loads(raw_restore.decode("utf-8-sig"))
                        restored = payload if isinstance(payload, list) else payload.get("annotations", [])
                        meta = payload.get("image", {}) if isinstance(payload, dict) else {}
                        restore_hash = meta.get("sha256")
                        dimensions_match = (
                            not meta or (
                                int(meta.get("width_px", base_image.width)) == base_image.width
                                and int(meta.get("height_px", base_image.height)) == base_image.height
                            )
                        )
                        if restore_hash and restore_hash != image_hash:
                            st.error("JSON-файл относится к другому изображению (SHA-256 не совпадает).")
                        elif not dimensions_match:
                            st.error("Размеры изображения в JSON не совпадают с текущим файлом.")
                        elif not isinstance(restored, list):
                            st.error("В JSON не найден список annotations.")
                        else:
                            st.session_state["gm_restore_candidate"] = restored
                            st.success(f"Найдено объектов: {len(restored)}. Проверьте и подтвердите импорт.")
                    else:
                        restored_df = pd.read_csv(io.BytesIO(raw_restore))
                        required = {"x_px", "y_px"}
                        hashes = restored_df["image_sha256"].dropna().astype(str).unique().tolist() if "image_sha256" in restored_df.columns else []
                        dims_ok = True
                        for dim_col, expected in (("image_width_px", base_image.width), ("image_height_px", base_image.height)):
                            if dim_col in restored_df.columns:
                                vals = pd.to_numeric(restored_df[dim_col], errors="coerce").dropna().unique().tolist()
                                if vals and any(int(v) != expected for v in vals):
                                    dims_ok = False
                        if not required.issubset(restored_df.columns):
                            st.error("В CSV обязательны столбцы x_px и y_px.")
                        elif hashes and hashes != [image_hash]:
                            st.error("CSV относится к другому изображению (SHA-256 не совпадает).")
                        elif not dims_ok:
                            st.error("Размеры изображения в CSV не совпадают с текущим файлом.")
                        else:
                            records = restored_df.to_dict(orient="records")
                            for rec in records:
                                if isinstance(rec.get("vertices"), str) and rec["vertices"].strip():
                                    try: rec["vertices"] = json.loads(rec["vertices"])
                                    except Exception: rec["vertices"] = None
                                if isinstance(rec.get("vertices"), float) and pd.isna(rec["vertices"]):
                                    rec["vertices"] = None
                            st.session_state["gm_restore_candidate"] = records
                            st.success(f"Найдено объектов: {len(records)}. Проверьте и подтвердите импорт.")
                except Exception as exc:
                    st.error(f"Не удалось прочитать файл разметки: {exc}")
            candidate = st.session_state.get("gm_restore_candidate")
            if candidate is not None:
                rc1, rc2 = st.columns(2)
                with rc1:
                    if st.button("Добавить импортированные отметки", use_container_width=True):
                        valid = []
                        for item in candidate:
                            try:
                                item = dict(item)
                                x = float(item["x_px"]); y = float(item["y_px"])
                                if not (0 <= x < base_image.width and 0 <= y < base_image.height):
                                    continue
                                if item.get("event_type") == "manual_region":
                                    verts = item.get("vertices")
                                    if not isinstance(verts, list) or len(verts) < 3:
                                        continue
                                    parsed = []
                                    for vertex in verts:
                                        vx, vy = float(vertex["x_px"]), float(vertex["y_px"])
                                        if not (0 <= vx < base_image.width and 0 <= vy < base_image.height):
                                            raise ValueError("vertex outside image")
                                        parsed.append({"x_px": vx, "y_px": vy})
                                    item["vertices"] = parsed
                                item.setdefault("order", len(clicks) + len(valid) + 1)
                                item.setdefault("batch_id", 1)
                                item.setdefault("event_type", "manual_click")
                                item.setdefault("annotation_type", "Импортированная отметка")
                                item.setdefault("instruction", "")
                                item.setdefault("label", "")
                                item.setdefault("participant", "P01")
                                item.setdefault("elapsed_ms", None)
                                item.setdefault("batch_elapsed_ms", None)
                                item.setdefault("timestamp", None)
                                item.setdefault("image_width_px", base_image.width)
                                item.setdefault("image_height_px", base_image.height)
                                item.setdefault("image_sha256", image_hash)
                                item.setdefault("x_norm", round(x / max(1, base_image.width - 1), 7))
                                item.setdefault("y_norm", round(y / max(1, base_image.height - 1), 7))
                                valid.append(item)
                            except (KeyError, TypeError, ValueError):
                                continue
                        st.session_state["gm_manual_clicks"] = clicks + valid
                        st.session_state["gm_annotation_image_sha256"] = image_hash
                        st.session_state.pop("gm_restore_candidate", None)
                        st.session_state["gm_click_widget_nonce"] = st.session_state.get("gm_click_widget_nonce", 0) + 1
                        st.rerun()
                with rc2:
                    if st.button("Отменить импорт", use_container_width=True):
                        st.session_state.pop("gm_restore_candidate", None)
                        st.rerun()

            st.markdown("### 1. Настройки текущей серии отметок")
            annotation_mode = st.radio(
                "Способ разметки",
                ["Точка", "Прямоугольная область", "Произвольный контур"],
                horizontal=True, key="gm_annotation_mode",
                help="Для прямоугольника поставьте два угловых клика. Для контура — не менее трёх точек, затем завершите область."
            )
            st.session_state.setdefault("gm_pending_region_points", [])
            pending = st.session_state["gm_pending_region_points"]
            if annotation_mode != "Точка":
                st.caption(
                    "Клики добавляются в черновик области. После завершения область сохранится как один объект, "
                    "а не как набор фиксаций или отдельных кликов."
                )
                p1, p2 = st.columns(2)
                with p1:
                    if st.button("Завершить область", disabled=(len(pending) < (2 if annotation_mode == "Прямоугольная область" else 3)), use_container_width=True):
                        pts = pending[:]
                        if annotation_mode == "Прямоугольная область":
                            (x1,y1),(x2,y2)=pts[0],pts[1]
                            polygon=[(min(x1,x2),min(y1,y2)),(max(x1,x2),min(y1,y2)),(max(x1,x2),max(y1,y2)),(min(x1,x2),max(y1,y2))]
                            shape_type="rectangle"
                        else:
                            polygon=pts
                            shape_type="polygon"
                        xs=[q[0] for q in polygon]; ys=[q[1] for q in polygon]
                        cross=[polygon[k][0]*polygon[(k+1)%len(polygon)][1]-polygon[(k+1)%len(polygon)][0]*polygon[k][1] for k in range(len(polygon))]
                        signed_area=sum(cross)/2
                        area=abs(signed_area)
                        if area < 1:
                            st.error("Контур слишком мал или вершины лежат на одной прямой. Добавьте точки и попробуйте снова.")
                            st.stop()
                        centroid_x=sum((polygon[k][0]+polygon[(k+1)%len(polygon)][0])*cross[k] for k in range(len(polygon)))/(6*signed_area)
                        centroid_y=sum((polygon[k][1]+polygon[(k+1)%len(polygon)][1])*cross[k] for k in range(len(polygon)))/(6*signed_area)
                        now=time.time()
                        rec={
                            "order":len(clicks)+1,"batch_id":int(st.session_state["gm_annotation_batch_id"]),
                            "event_type":"manual_region","geometry_type":shape_type,
                            "vertices":[{"x_px":round(x,2),"y_px":round(y,2)} for x,y in polygon],
                            "x_px":round(centroid_x,2),"y_px":round(centroid_y,2),
                            "x_norm":round(centroid_x/max(1,base_image.width-1),7),
                            "y_norm":round(centroid_y/max(1,base_image.height-1),7),
                            "bbox_x_px":round(min(xs),2),"bbox_y_px":round(min(ys),2),
                            "bbox_width_px":round(max(xs)-min(xs),2),"bbox_height_px":round(max(ys)-min(ys),2),
                            "area_px2":round(area,2),"image_width_px":base_image.width,"image_height_px":base_image.height,
                            "image_sha256":image_hash,"timestamp":datetime.now().astimezone().isoformat(timespec="milliseconds"),
                            "annotation_type":annotation_type,"instruction":instruction.strip(),"label":label.strip(),
                            "participant":participant.strip() or "P01","batch_note":source_note.strip()
                        }
                        clicks.append(rec)
                        st.session_state["gm_manual_clicks"]=clicks
                        st.session_state["gm_pending_region_points"]=[]
                        st.session_state["gm_click_widget_nonce"]=st.session_state.get("gm_click_widget_nonce",0)+1
                        st.rerun()
                with p2:
                    if st.button("Очистить черновик", disabled=not pending, use_container_width=True):
                        st.session_state["gm_pending_region_points"]=[]
                        st.session_state["gm_click_widget_nonce"]=st.session_state.get("gm_click_widget_nonce",0)+1
                        st.rerun()
                st.caption(f"Точек в черновике области: {len(pending)}")
            annotation_type = st.selectbox(
                "Что отмечаете?",
                ["Субъективно заметил(а)", "Объект по инструкции", "Свободная отметка", "Другое"],
                key="gm_annotation_type",
                help="Выберите смысл отметки. Этот тип будет сохранён для каждой следующей точки."
            )
            instruction = st.text_area(
                "Инструкция участнику / вопрос",
                key="gm_annotation_instruction",
                height=85,
                placeholder="Например: отметьте объекты, которые первыми привлекли ваше внимание."
            )
            label = st.text_input(
                "Категория или название объекта",
                key="gm_annotation_label",
                placeholder="Например: лицо, окно, красный предмет"
            )
            participant = st.text_input(
                "Код участника / автора", value="P01", key="gm_annotation_participant"
            )
            source_note = st.text_input(
                "Комментарий к серии (необязательно)", key="gm_annotation_note",
                placeholder="Например: повторный просмотр, условие B"
            )
            if annotation_type == "Объект по инструкции" and not instruction.strip():
                st.warning("Для отметок по инструкции желательно заполнить текст инструкции.")

            st.markdown("### 2. Серии отметок")
            st.caption(
                "Каждая новая серия получает отдельный номер. Так можно, например, сначала отметить "
                "субъективно заметные области, а затем — объекты по другой инструкции. "
                "Временные поля фиксируют время получения клика приложением и не являются точным временем реакции."
            )
            b1, b2 = st.columns(2)
            with b1:
                if st.button("＋ Начать новую серию", use_container_width=True):
                    st.session_state["gm_annotation_batch_id"] += 1
                    st.session_state["gm_annotation_batch_started_at"] = time.time()
                    st.session_state["gm_last_click_time"] = None
                    st.session_state["gm_click_widget_nonce"] = st.session_state.get("gm_click_widget_nonce", 0) + 1
                    st.rerun()
            with b2:
                if st.button("↶ Удалить последнюю", disabled=not clicks, use_container_width=True):
                    clicks.pop()
                    st.session_state["gm_manual_clicks"] = clicks
                    st.session_state["gm_last_click_time"] = None
                    st.session_state["gm_click_widget_nonce"] = st.session_state.get("gm_click_widget_nonce", 0) + 1
                    st.rerun()

            if st.button("Очистить все отметки", disabled=not clicks, use_container_width=True):
                st.session_state["gm_manual_clicks"] = []
                st.session_state["gm_pending_region_points"] = []
                st.session_state["gm_annotation_image_sha256"] = image_hash
                st.session_state["gm_annotation_session_id"] = str(uuid.uuid4())
                st.session_state["gm_annotation_started_at"] = time.time()
                st.session_state["gm_annotation_batch_id"] = 1
                st.session_state["gm_annotation_batch_started_at"] = time.time()
                st.session_state["gm_last_click_time"] = None
                st.session_state["gm_click_widget_nonce"] = st.session_state.get("gm_click_widget_nonce", 0) + 1
                st.rerun()

            st.markdown("### 3. Текущий результат")
            n_regions=sum(1 for item in clicks if item.get("event_type") == "manual_region")
            n_points=len(clicks)-n_regions
            st.metric("Всего объектов разметки", len(clicks), help=f"Точек: {n_points}; областей: {n_regions}")
            if clicks:
                cdf = pd.DataFrame(clicks)
                st.caption(f"Серий: {cdf['batch_id'].nunique()} · Участников: {cdf['participant'].nunique()}")
                batch_options = ["Все серии"] + [f"Серия {int(v)}" for v in sorted(cdf["batch_id"].unique())]
                batch_filter = st.selectbox("Показать в таблице", batch_options, key="gm_annotation_batch_filter")
                shown = cdf if batch_filter == "Все серии" else cdf[cdf["batch_id"] == int(batch_filter.split()[-1])]
                visible_cols = ["order", "batch_id", "x_px", "y_px", "annotation_type", "label", "instruction", "elapsed_ms", "server_receive_interval_ms"]
                visible_cols = [c for c in visible_cols if c in shown.columns]
                st.dataframe(shown[visible_cols], use_container_width=True, height=230, hide_index=True)

                csv_export = cdf.copy()
                if "vertices" in csv_export.columns:
                    csv_export["vertices"] = csv_export["vertices"].apply(
                        lambda value: json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value
                    )
                csv_bytes = csv_export.to_csv(index=False).encode("utf-8-sig")
                bundle = {
                    "schema": "gazemedia.manual_annotations.v2",
                    "session_id": st.session_state["gm_annotation_session_id"],
                    "image": {
                        "filename": st.session_state.get("gm_image_name", "uploaded_image"),
                        "width_px": base_image.width,
                        "height_px": base_image.height,
                        "sha256": image_hash
                    },
                    "coordinate_system": {
                        "x_px_y_px": "pixel coordinates in original uploaded image, origin at top-left",
                        "x_norm_y_norm": "normalized coordinates from 0 to 1"
                    },
                    "interpretation_note": "Manual clicks and manually outlined regions are user annotations, not measured eye-tracking fixations or saccades. Region centroid is a geometric descriptor only.",
                "timing_note": "elapsed_ms and server_receive_interval_ms are server-side receipt times; they are not precise client-side reaction times or fixation durations.",
                    "annotations": clicks
                }
                json_bytes = json.dumps(bundle, ensure_ascii=False, indent=2).encode("utf-8")
                d1, d2 = st.columns(2)
                with d1:
                    st.download_button("Скачать CSV", csv_bytes, "gazemedia_annotations.csv", "text/csv", use_container_width=True)
                with d2:
                    st.download_button("Скачать JSON + метаданные", json_bytes, "gazemedia_annotations.json", "application/json", use_container_width=True)

                marked = base_image.copy()
                md = ImageDraw.Draw(marked, "RGBA")
                colors = [(255, 80, 170, 235), (70, 220, 255, 235), (255, 205, 70, 235), (120, 235, 130, 235)]
                for item in clicks:
                    color = colors[(int(item["batch_id"]) - 1) % len(colors)]
                    if item.get("event_type") == "manual_region" and isinstance(item.get("vertices"), list):
                        poly=[(float(v["x_px"]),float(v["y_px"])) for v in item["vertices"]]
                        md.polygon(poly, fill=(*color[:3],55), outline=(color[0],color[1],color[2],245), width=max(2, int(min(base_image.size)*0.002)))
                        tx,ty=poly[0]
                        md.text((tx+3,ty+3),str(item["order"]),fill=(255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,210))
                    else:
                        x, y = float(item["x_px"]), float(item["y_px"])
                        r = max(5, int(min(base_image.size) * 0.008))
                        md.ellipse((x-r, y-r, x+r, y+r), fill=color, outline=(255,255,255,255), width=max(1, r//4))
                        md.text((x+r+2, y-r), str(item["order"]), fill=(255,255,255,255), stroke_width=2, stroke_fill=(0,0,0,210))
                png_io = io.BytesIO()
                marked.save(png_io, format="PNG")
                st.download_button("Скачать изображение с отметками", png_io.getvalue(), "gazemedia_annotated_image.png", "image/png", use_container_width=True)
            else:
                st.info("Пока нет отметок. Выберите способ разметки и инструкцию, затем работайте с изображением.")

        with left:
            st.markdown("### Изображение для раскликивания")
            maxw = 1100
            display_w = min(maxw, base_image.width)
            display_h = max(1, int(base_image.height * display_w / base_image.width))
            preview = base_image.resize((display_w, display_h))
            overlay = ImageDraw.Draw(preview, "RGBA")
            palette = [(255, 80, 170, 235), (70, 220, 255, 235), (255, 205, 70, 235), (120, 235, 130, 235)]
            for item in clicks:
                if item.get("event_type") == "manual_region" and item.get("vertices"):
                    poly=[(int(float(v["x_px"])*display_w/base_image.width),int(float(v["y_px"])*display_h/base_image.height)) for v in item["vertices"]]
                    col=palette[(int(item["batch_id"])-1)%len(palette)]
                    overlay.polygon(poly, fill=(*col[:3],55), outline=(*col[:3],245), width=3)
                    overlay.text(poly[0], str(item["order"]), fill=(255,255,255,255), stroke_width=2, stroke_fill=(0,0,0,210))
                    continue
                x = int(float(item["x_px"]) * display_w / base_image.width)
                y = int(float(item["y_px"]) * display_h / base_image.height)
                rr = 7
                col = palette[(int(item["batch_id"]) - 1) % len(palette)]
                overlay.ellipse((x-rr, y-rr, x+rr, y+rr), fill=col, outline=(255,255,255,255), width=2)
                overlay.text((x+10, y-9), str(item["order"]), fill=(255,255,255,255), stroke_width=2, stroke_fill=(0,0,0,210))

            pending_pts=st.session_state.get("gm_pending_region_points", [])
            if pending_pts:
                scaled=[(int(x*display_w/base_image.width),int(y*display_h/base_image.height)) for x,y in pending_pts]
                for q in scaled:
                    overlay.ellipse((q[0]-5,q[1]-5,q[0]+5,q[1]+5),fill=(255,255,255,240),outline=(0,0,0,255),width=2)
                if len(scaled)>1:
                    overlay.line(scaled,fill=(255,255,255,220),width=2)
            st.caption(
                f"Оригинал: {base_image.width} × {base_image.height} px. "
                f"Координаты будут пересчитаны в пиксели оригинала независимо от размера показа."
            )
            nonce = st.session_state.get("gm_click_widget_nonce", 0)
            try:
                coords = None
                if not image_mismatch:
                    coords = streamlit_image_coordinates(
                        preview, key=f"gm_click_canvas_v08_{st.session_state['gm_annotation_session_id']}_{nonce}_{len(clicks)}"
                    )
                else:
                    st.info("Расстановка новых точек отключена до очистки старой разметки.")
                if coords and coords.get("x") is not None and coords.get("y") is not None:
                    sx = base_image.width / display_w
                    sy = base_image.height / display_h
                    x_px = float(np.clip(float(coords["x"]) * sx, 0, base_image.width - 1))
                    y_px = float(np.clip(float(coords["y"]) * sy, 0, base_image.height - 1))
                    now = time.time()
                    session_start = st.session_state["gm_annotation_started_at"]
                    batch_start = st.session_state["gm_annotation_batch_started_at"]
                    last_click = st.session_state.get("gm_last_click_time")
                    elapsed_ms = int((now - session_start) * 1000)
                    batch_elapsed_ms = int((now - batch_start) * 1000)
                    interval_ms = None if last_click is None else int((now - last_click) * 1000)
                    if annotation_mode != "Точка":
                        st.session_state["gm_pending_region_points"].append((round(x_px,2),round(y_px,2)))
                        st.session_state["gm_click_widget_nonce"] = nonce + 1
                        st.rerun()
                    record = {
                        "order": len(clicks) + 1,
                        "batch_id": int(st.session_state["gm_annotation_batch_id"]),
                        "x_px": round(x_px, 2), "y_px": round(y_px, 2),
                        "x_norm": round(x_px / max(1, base_image.width - 1), 7),
                        "y_norm": round(y_px / max(1, base_image.height - 1), 7),
                        "image_width_px": base_image.width, "image_height_px": base_image.height,
                        "image_sha256": image_hash,
                        "elapsed_ms": elapsed_ms, "batch_elapsed_ms": batch_elapsed_ms,
                        "server_receive_interval_ms": interval_ms,
                        "timestamp": datetime.now().astimezone().isoformat(timespec="milliseconds"),
                        "event_type": "manual_click",
                        "annotation_type": annotation_type,
                        "instruction": instruction.strip(),
                        "label": label.strip(),
                        "participant": participant.strip() or "P01",
                        "batch_note": source_note.strip()
                    }
                    clicks.append(record)
                    st.session_state["gm_manual_clicks"] = clicks
                    st.session_state["gm_last_click_time"] = now
                    st.session_state["gm_click_widget_nonce"] = nonce + 1
                    st.rerun()
            except Exception as exc:
                st.error(
                    "Не удалось открыть интерактивное изображение. Проверьте установку "
                    "streamlit-image-coordinates. Подробности: " + str(exc)
                )

        st.markdown("---")
        c_use, c_back = st.columns([1.5, 1])
        with c_use:
            st.caption("В координатные слои композиции передаются только точечные отметки. Области остаются отдельной геометрией и не интерпретируются как фиксации.")
            has_manual_points = any(item.get("event_type") == "manual_click" for item in st.session_state.get("gm_manual_clicks", []))
            if st.button("ИСПОЛЬЗОВАТЬ ТОЧКИ В КОМПОЗИЦИИ →", type="primary",
                         use_container_width=True, disabled=not has_manual_points):
                annotation_df = pd.DataFrame(st.session_state["gm_manual_clicks"])
                st.session_state["gm_manual_region_annotations"] = (
                    annotation_df[annotation_df.get("event_type", pd.Series(index=annotation_df.index, dtype=str)).eq("manual_region")].copy()
                    if not annotation_df.empty else pd.DataFrame()
                )
                click_df = annotation_df[
                    annotation_df.get("event_type", pd.Series(index=annotation_df.index, dtype=str)).eq("manual_click")
                ].copy()
                if click_df.empty:
                    st.warning("В композицию как координатные события можно передать только точечные отметки. Области сохранены отдельно и доступны в JSON/CSV/PNG; они не будут подменены центроидами фиксаций.")
                    st.stop()
                st.session_state["gm_data_frame"] = click_df
                st.session_state["gm_selected_xcol"] = "x_px"
                st.session_state["gm_selected_ycol"] = "y_px"
                st.session_state["gm_participant_field"] = "participant"
                st.session_state["gm_time_field"] = "elapsed_ms"
                st.session_state["gm_duration_field"] = None
                st.session_state["gm_event_field"] = "event_type"
                st.session_state["gm_end_x_field"] = None
                st.session_state["gm_end_y_field"] = None
                st.session_state["gm_aoi_field"] = "label"
                st.session_state["gm_coord_field"] = "Пиксели изображения"
                st.session_state["gm_data_origin"] = "manual_annotations"
                st.session_state["gm_step"] = "studio"
                st.rerun()
        with c_back:
            if st.button("← К исходным материалам", key="gm_back_from_annotate", use_container_width=True):
                st.session_state["gm_step"] = "source"
                st.rerun()

else:
    data=st.session_state.get("gm_data_frame",make_demo_data())
    base_image=Image.open(io.BytesIO(st.session_state["gm_image_bytes"])).convert("RGB") if st.session_state.get("gm_image_bytes") else make_demo_image()
    xcol=st.session_state.get("gm_selected_xcol",st.session_state.get("gm_xcol",guess_col(list(data.columns),["x_px","gaze_x","x"])))
    ycol=st.session_state.get("gm_selected_ycol",st.session_state.get("gm_ycol",guess_col(list(data.columns),["y_px","gaze_y","y"])))
    participant_col=st.session_state.get("gm_participant_field")
    time_col=st.session_state.get("gm_time_field")
    duration_col=st.session_state.get("gm_duration_field")
    event_col=st.session_state.get("gm_event_field")
    end_xcol=st.session_state.get("gm_end_x_field")
    end_ycol=st.session_state.get("gm_end_y_field")
    aoi_col=st.session_state.get("gm_aoi_field")
    coord_mode=st.session_state.get("gm_coord_field","Автомасштабирование")

    topa,topb=st.columns([4,1])
    with topa:
        st.markdown("## 02 — Художественная студия")
        st.write("Соберите единое произведение: добавляйте слои, связывайте их с доступными данными взгляда и наблюдайте результат в одном окне.")
    with topb:
        if st.button("← ИЗМЕНИТЬ ИСХОДНЫЕ ДАННЫЕ",use_container_width=True):
            st.session_state["gm_step"]="source"; st.rerun()

    st.markdown("<div class='gm-kicker'>02A / BUILD ONE ARTWORK</div>",unsafe_allow_html=True)
    mode="COMPOSITION"
    st.session_state.gm_mode="COMPOSITION"
    st.markdown("### Единая композиция")
    st.caption("Сначала добавьте источники и слои, затем настраивайте их в одной рабочей области. Отдельные режимы оставлены только для проверки и сравнения.")
    with st.expander("Открыть отдельный режим для самостоятельного тестирования", expanded=False):
        legacy_modes=[m for m in MODE_INFO.keys() if m not in ("COMPOSITION",)]
        legacy_choice=st.selectbox("Тестовый режим", ["Единая композиция"]+legacy_modes, key="gm_legacy_mode_choice",
                                   help="Основной маршрут — единая композиция. Этот список нужен только для изолированной проверки отдельного способа визуализации.")
        if legacy_choice!="Единая композиция":
            mode=legacy_choice

    st.markdown("---")
    settings_col,preview_col=st.columns([.92,1.45],gap="large")
    with settings_col:
        st.markdown("<div class='gm-kicker'>02B / COMPOSITION SETTINGS</div>",unsafe_allow_html=True)
        st.markdown(f"### {MODE_INFO[mode][0]}")
        st.info(MODE_INFO[mode][1])
        composition_sources = detect_available_sources(data, event_col, duration_col, end_xcol, end_ycol, aoi_col, xcol, ycol)
        if mode != "COMPOSITION":
            preset_catalog={
                "STIMULUS REMIX": {
                    "Разрушение / дезинтеграция":{"sr_effect":"DISINTEGRATION","sr_strength":0.85,"sr_tile":24,"sr_frag_shift":1.45,"sr_frag_rotation":52,"sr_gaze":0.85,"sr_vanish":0.42},
                    "Цифровой сбой":{"sr_effect":"GLITCH","sr_strength":0.8,"sr_glitch":54,"sr_bands":44,"sr_band_height":12},
                    "Мягкое размытие":{"sr_effect":"BLUR","sr_strength":0.4,"sr_blur":28,"sr_infl":92},
                    "Аналоговая запись":{"sr_effect":"VHS / ANALOG","sr_strength":0.6,"sr_noise":34,"sr_scanline":3,"sr_vhs_shift":14},
                    "Пиксельная декомпозиция":{"sr_effect":"PIXEL","sr_strength":0.75,"sr_pixel":34},
                },
                "TRAJECTORY ART": {
                    "Технический чертёж":{"ta_grid":True,"ta_grid_spacing":28,"ta_rings":True,"ta_ring_count":5,"TRAJECTORY ART_line_width":2,"TRAJECTORY ART_line_style":"Пунктирная","TRAJECTORY ART_palette":"Холодная"},
                    "Неоновая карта":{"ta_grid":False,"ta_rings":True,"ta_ring_count":4,"TRAJECTORY ART_line_width":7,"TRAJECTORY ART_palette":"Салиентность"},
                },
                "DATA VISUALIZER": {
                    "Тепловая карта":{"dv_image":True,"dv_heat":True,"dv_gr":76,"dv_heat_blur":50,"dv_heat_shape":"Круг"},
                    "Чистая траектория":{"dv_image":True,"dv_heat":False,"DATA VISUALIZER_line_width":3,"DATA VISUALIZER_point_radius":5},
                },
                "LIGHT / COLOR": {
                    "Световые облака":{"lc_bg":"Чёрный фон","lc_radius":96,"lc_opacity":82,"lc_blur":70,"lc_spread":1.6,"lc_shape":"Овал"},
                    "Локальные импульсы":{"lc_bg":"Чёрный фон","lc_radius":28,"lc_opacity":92,"lc_blur":14,"lc_spread":0.7,"lc_shape":"Круг"},
                },
                "SOUND": {
                    "Низкая атмосферная композиция":{"so_fmin":70,"so_fmax":320,"so_mapping":"По длительности фиксации","so_wave":"Синусоидальная","so_dur":1.8,"so_gap":0.09,"so_harmonic":0.12,"so_pan":0.35},
                    "Резкая цифровая последовательность":{"so_fmin":260,"so_fmax":1600,"so_mapping":"По скорости перемещения","so_wave":"Пилообразная","so_dur":0.55,"so_gap":0.01,"so_harmonic":0.55,"so_pan":1.0},
                },
                "COMPOSITE": {
                    "Полная многослойная композиция":{"co_effect":"DISINTEGRATION","co_strength":0.65,"co_stim":True,"co_light":True,"co_traj":True,"co_glow":58,"co_heat_blur":42},
                    "Только свет и траектория":{"co_stim":False,"co_light":True,"co_traj":True,"co_glow":80,"co_heat_blur":56},
                },
            }
            available_presets=preset_catalog.get(mode,{})
            if available_presets:
                with st.expander("Быстрые художественные пресеты",expanded=False):
                    preset_name=st.selectbox("Начальный вариант",list(available_presets),key=f"gm_preset_{mode}",help="Пресет задаёт стартовую комбинацию параметров. После применения любые значения можно менять вручную.")
                    if st.button("ПРИМЕНИТЬ ПРЕСЕТ",key=f"gm_apply_preset_{mode}",use_container_width=True):
                        for key,value in available_presets[preset_name].items(): st.session_state[key]=value
                        st.session_state["gm_preset_applied_name"]=preset_name
                        st.rerun()
        st.markdown("#### Отбор экспериментальных данных")
        studio_data=data.copy()
        event_filter_label="Все события"
        chosen_types=[]
        chosen_aois=[]
        if event_col and event_col in studio_data.columns:
            event_values=sorted(studio_data[event_col].dropna().astype(str).unique().tolist())
            if mode == "COMPOSITION":
                st.caption("В единой композиции фиксации и саккады не отбрасываются общим фильтром: каждый слой использует подходящие ему события отдельно.")
            else:
                event_filter_label=st.selectbox("Какие события использовать",["Все события","Только фиксации","Только саккады","Выбрать типы вручную"],key="gm_event_filter",help="Отделяет фиксации от саккад. При выборе всех событий программа использует явные конечные координаты саккад, если они заданы.")
                if event_filter_label=="Только фиксации":
                    studio_data=studio_data[studio_data[event_col].astype(str).str.lower().str.contains("fixation|фиксац",regex=True,na=False)]
                elif event_filter_label=="Только саккады":
                    studio_data=studio_data[studio_data[event_col].astype(str).str.lower().str.contains("saccade|саккад",regex=True,na=False)]
                elif event_filter_label=="Выбрать типы вручную":
                    chosen_types=st.multiselect("Типы событий",event_values,default=event_values,key="gm_selected_event_types",help="Оставьте только выбранные типы событий.")
                    studio_data=studio_data[studio_data[event_col].astype(str).isin(chosen_types)]
        if aoi_col and aoi_col in studio_data.columns:
            aoi_values=sorted(studio_data[aoi_col].dropna().astype(str).unique().tolist())
            chosen_aois=st.multiselect("Области интереса (AOI)",aoi_values,default=aoi_values,key="gm_selected_aois",help="Можно собрать отдельную работу только из событий, относящихся к выбранным AOI.")
            if chosen_aois:
                studio_data=studio_data[studio_data[aoi_col].astype(str).isin(chosen_aois)]
            else:
                studio_data=studio_data.iloc[0:0]
        st.caption(f"После отбора: {len(studio_data)} событий из {len(data)} строк")
        st.markdown("#### Участники и формат")
        participant_options = ["Один участник", "Сохранить индивидуальность"] if mode == "COMPOSITION" else ["Один участник", "Групповое усреднение", "Сохранить индивидуальность"]
        participant_mode=st.selectbox("Чьи данные использовать",participant_options,index=(1 if mode == "COMPOSITION" else 2),key="gm_participant_mode",help="Один участник — отдельная работа. Сохранить индивидуальность — каждый участник остаётся отдельным слоем. Групповое усреднение в отдельных режимах пока является упрощённым представлением траекторий.")
        if mode == "COMPOSITION":
            st.caption("Групповое усреднение временно не предлагается в конструкторе: сначала нужно согласовать фиксации и саккады по событиям, не теряя их типы и длительности.")
        selected_person=None
        if participant_col:
            people=sorted(studio_data[participant_col].dropna().astype(str).unique().tolist())
            if participant_mode=="Один участник" and people:
                selected_person=st.selectbox("Выберите участника",people,key="gm_selected_person",help="Выберите запись, которая станет основой произведения.")
        coord_tracks,clean_data=prepare_tracks(studio_data,xcol,ycol,participant_col,participant_mode,selected_person,time_col,
                                               coord_mode,base_image.width,base_image.height,end_xcol,end_ycol)
        output_type=st.radio("Формат результата",["STATIC — один кадр","DYNAMIC — анимация"],horizontal=False,key="gm_output_type",help="Статичный вариант объединяет всю запись в один кадр. Динамический показывает, как работа развивается по ходу записи.")
        frames=st.slider("Количество кадров анимации",8,72,30,2,key="gm_frames",help="Больше кадров дают более плавную динамику, но требуют больше времени на создание предпросмотра.") if output_type.startswith("DYNAMIC") else 1
        if mode == "COMPOSITION":
            settings = render_composition_controls(composition_sources, studio_data, event_col, duration_col)
        else:
            settings=render_controls(mode)
        settings["image_width"]=base_image.width; settings["image_height"]=base_image.height
        settings["duration_col"]=duration_col
        settings["event_col"]=event_col
        amp_candidates=[c for c in data.columns if str(c).lower() in ("amplitude_deg","saccade_amplitude","амплитуда")]
        settings["amplitude_col"]=amp_candidates[0] if amp_candidates else None
        settings["random_seed"]=int(st.session_state.get("gm_random_seed",4))
        with st.expander("Повторяемость и случайные вариации",expanded=False):
            st.caption("Для Glitch, Disintegration, Scatter и Noise можно повторять одну и ту же композицию или получать новые варианты.")
            old_seed=int(st.session_state.get("gm_seed_input",st.session_state.get("gm_random_seed",4)))
            if st.button("СОЗДАТЬ НОВЫЙ СЛУЧАЙНЫЙ ВАРИАНТ",key="gm_new_seed",use_container_width=True):
                st.session_state["gm_seed_input"]=min(999999,old_seed+1)
                st.session_state["gm_random_seed"]=min(999999,old_seed+1)
                st.rerun()
            current_seed=st.number_input("Seed варианта",min_value=0,max_value=999999,value=old_seed,step=1,key="gm_seed_input")
            st.session_state["gm_random_seed"]=int(current_seed)
        settings["random_seed"]=int(st.session_state.get("gm_random_seed",4))
        settings["frame_duration"]=st.slider("Длительность кадра (мс)",40,300,100,10,key="gm_frame_duration",help="Меньшее значение ускоряет анимацию, большее — замедляет.") if output_type.startswith("DYNAMIC") else 100
        settings["fps"]=max(3,min(30,int(1000/settings["frame_duration"])))
        if output_type.startswith("DYNAMIC"):
            with st.expander("Временная структура анимации",expanded=False):
                settings["animation_start"]=st.slider("Начало записи (%)",0,95,0,1,key="gm_anim_start",help="С какой части записи начнётся анимация.")/100
                settings["animation_end"]=st.slider("Конец записи (%)",5,100,100,1,key="gm_anim_end",help="На какой части записи завершится анимация.")/100
                settings["loop_preview"]=st.checkbox("Зациклить предпросмотр",True,key="gm_loop_preview",help="После окончания анимация начнётся заново в плеере.")
        else:
            settings["animation_start"]=0.0; settings["animation_end"]=1.0
            settings["static_progress"]=st.slider("Показать запись до (%)",5,100,100,5,key="gm_static_progress",help="Позволяет смотреть, как формируется статичная композиция по мере поступления данных.")/100
        st.caption("В режимах GAZE PAINT, GAZE WARP, SACCADE SHATTER и GAZE COLOR преобразование пикселей рассчитывается по событиям записи. Это художественные правила, а не психологическая диагностика.")

    with preview_col:
        st.markdown("<div class='gm-kicker'>02C / LIVE ARTWORK PREVIEW</div>",unsafe_allow_html=True)
        st.markdown('<div class="gm-screen">',unsafe_allow_html=True)
        gif_bytes=None; mp4_bytes=None; wav=None; preview=base_image
        # Apply artist-facing coordinate transforms after participant selection.
        art_tracks=transform_tracks_for_art(coord_tracks,settings,base_image.width,base_image.height) if coord_tracks else []
        if not art_tracks:
            st.warning("Для выбранных настроек не найдено пригодных координат. Вернитесь к выбору данных.")
        elif mode == "COMPOSITION" and not settings.get("composition_layers"):
            st.info("Добавьте хотя бы один слой в панели слева, чтобы увидеть произведение.")
            preview = base_image.copy()
            st.image(preview, use_container_width=True, caption="Исходное изображение — слои ещё не добавлены")
        else:
            effect=settings.get("effect","FRAGMENTATION")
            try:
                if output_type.startswith("DYNAMIC"):
                    if mode == "COMPOSITION":
                        animation_frames=generate_composition_frames(
                            base_image,art_tracks,settings,frames,
                            settings.get("animation_start",0.0),settings.get("animation_end",1.0)
                        )
                    else:
                        animation_frames=generate_animation_frames(
                            base_image,mode,effect,art_tracks,settings,frames,
                            settings.get("animation_start",0.0),settings.get("animation_end",1.0)
                        )
                    preview=animation_frames[-1]
                    gif_bytes=generate_gif_from_frames(animation_frames,settings.get("frame_duration",100))
                    try:
                        mp4_bytes=generate_mp4_from_frames(animation_frames,settings.get("fps",12))
                        st.video(mp4_bytes,format="video/mp4",loop=settings.get("loop_preview",True))
                        st.caption("Встроенный видеоплеер: можно воспроизвести, поставить на паузу и перемотать без сохранения файла.")
                    except Exception as video_exc:
                        st.warning(f"Не удалось собрать MP4-плеер ({video_exc}). Ниже доступна анимированная GIF-версия.")
                        b64=base64.b64encode(gif_bytes).decode("ascii")
                        st.markdown(f'<img src="data:image/gif;base64,{b64}" style="width:100%;height:auto;border-radius:5px" alt="Динамическое произведение">',unsafe_allow_html=True)
                else:
                    if mode == "COMPOSITION":
                        preview=render_composition_frame(base_image,art_tracks,settings.get("static_progress",1.0),settings)
                    else:
                        preview=render_frame(base_image,mode,effect,art_tracks,settings.get("static_progress",1.0),settings)
                    st.image(preview,use_container_width=True,caption="STATIC ARTWORK / итоговый кадр")
                wants_sound = (mode == "COMPOSITION" and "Звуковая дорожка" in settings.get("composition_layers", [])) or (mode in ("SOUND", "COMPOSITE") and (mode == "SOUND" or settings.get("audio_layer", False)))
                if wants_sound:
                    sound_tracks = filter_tracks_by_event(art_tracks, event_col, "fixation") if composition_sources.get("point_events", composition_sources.get("fixations")) else art_tracks
                    wav=make_wav(sound_tracks,duration_col,settings)
                    st.markdown("#### Воспроизведение звука")
                    st.audio(wav,format="audio/wav")
                    st.caption("Звук можно прослушать прямо здесь. Скачивание WAV для воспроизведения не требуется.")
            except Exception as exc:
                gif_bytes=None; mp4_bytes=None; preview=base_image; st.error(f"Не удалось создать предпросмотр: {exc}")
        st.markdown('</div>',unsafe_allow_html=True)
        info1,info2,info3=st.columns(3)
        info1.metric("Дорожек",len(art_tracks))
        info2.metric("Координат",sum(len(t["x"]) for t in art_tracks))
        info3.metric("Стимул",f"{base_image.width} × {base_image.height}")
        st.markdown("#### Сравнить варианты A / B")
        st.caption("Сохраняйте удачные результаты в два слота, чтобы сравнивать разные эффекты и настройки рядом.")
        cmp_a,cmp_b,cmp_clear=st.columns(3)
        current_png=io.BytesIO(); preview.save(current_png,format="PNG")
        current_info=f"{mode} · {settings.get('effect','слои: '+', '.join(settings.get('composition_layers',[])))} · seed {settings.get('random_seed',4)}"
        if cmp_a.button("СОХРАНИТЬ КАК A",key="gm_save_a",use_container_width=True):
            st.session_state["gm_compare_a"]=current_png.getvalue(); st.session_state["gm_compare_a_info"]=current_info
            st.rerun()
        if cmp_b.button("СОХРАНИТЬ КАК B",key="gm_save_b",use_container_width=True):
            st.session_state["gm_compare_b"]=current_png.getvalue(); st.session_state["gm_compare_b_info"]=current_info
            st.rerun()
        if cmp_clear.button("ОЧИСТИТЬ A/B",key="gm_clear_ab",use_container_width=True):
            st.session_state.pop("gm_compare_a",None); st.session_state.pop("gm_compare_b",None)
            st.session_state.pop("gm_compare_a_info",None); st.session_state.pop("gm_compare_b_info",None)
            st.rerun()
        if st.session_state.get("gm_compare_a") or st.session_state.get("gm_compare_b"):
            ab1,ab2=st.columns(2)
            with ab1:
                st.markdown("**ВАРИАНТ A**")
                if st.session_state.get("gm_compare_a"):
                    st.image(st.session_state["gm_compare_a"],use_container_width=True)
                    st.caption(st.session_state.get("gm_compare_a_info",""))
                else: st.caption("Слот A пока пуст.")
            with ab2:
                st.markdown("**ВАРИАНТ B**")
                if st.session_state.get("gm_compare_b"):
                    st.image(st.session_state["gm_compare_b"],use_container_width=True)
                    st.caption(st.session_state.get("gm_compare_b_info",""))
                else: st.caption("Слот B пока пуст.")
        st.markdown("#### Сохранить произведение")
        if art_tracks:
            if output_type.startswith("DYNAMIC") and gif_bytes:
                st.download_button("⇩ СОХРАНИТЬ АНИМАЦИЮ · GIF",gif_bytes,file_name="gazemedia_artwork.gif",mime="image/gif",use_container_width=True)
                if mp4_bytes:
                    st.download_button("⇩ СОХРАНИТЬ ВИДЕО · MP4",mp4_bytes,file_name="gazemedia_artwork.mp4",mime="video/mp4",use_container_width=True)
                png=io.BytesIO(); preview.save(png,format="PNG")
                st.download_button("⇩ СОХРАНИТЬ ИТОГОВЫЙ КАДР · PNG",png.getvalue(),file_name="gazemedia_artwork_final.png",mime="image/png",use_container_width=True)
            else:
                png=io.BytesIO(); preview.save(png,format="PNG")
                st.download_button("⇩ СОХРАНИТЬ ИЗОБРАЖЕНИЕ · PNG",png.getvalue(),file_name="gazemedia_artwork.png",mime="image/png",use_container_width=True)
            if wav:
                st.download_button("♫ СОХРАНИТЬ ЗВУК · WAV",wav,file_name="gazemedia_sonification.wav",mime="audio/wav",use_container_width=True)
            config_payload={"mode":mode,"composition_layers":settings.get("composition_layers",[]),"participant_mode":participant_mode,"output_type":output_type,
                            "event_filter":event_filter_label,"selected_event_types":chosen_types,
                            "aoi_column":aoi_col,"selected_aois":chosen_aois,"event_column":event_col,
                            "settings":{k:(list(v) if isinstance(v,tuple) else v) for k,v in settings.items()
                                        if isinstance(v,(str,int,float,bool,tuple))}}
            import json
            st.download_button("⚙ СОХРАНИТЬ НАСТРОЙКИ ПРОЕКТА · JSON",
                               json.dumps(config_payload,ensure_ascii=False,indent=2).encode("utf-8"),
                               file_name="gazemedia_settings.json",mime="application/json",use_container_width=True)
        with st.expander("Что именно я сейчас вижу?"):
            st.write(f"**Режим:** {MODE_INFO[mode][0]}")
            st.write(f"**Участники:** {participant_mode}")
            st.write(f"**Формат:** {output_type}")
            if "effect" in settings: st.write(f"**Эффект:** {settings['effect']}")
            st.write("Предпросмотр строится по выбранным параметрам. Измените любую настройку слева — результат обновится автоматически.")

    with st.expander("Проверить исходную таблицу и распознанные данные"):
        st.write(f"X: `{xcol}` · Y: `{ycol}` · Время: `{time_col or 'не выбрано'}` · Участник: `{participant_col or 'не выбран'}`")
        st.dataframe(data.head(30),use_container_width=True)

st.markdown("<div class='gm-small' style='text-align:center;padding:22px'>VESTIFORMA · DATA BECOMES FORM · WORKSPACE 1.5</div>",unsafe_allow_html=True)
