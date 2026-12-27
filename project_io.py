"""Portable, integrity-checked VESTIFORMA project archives (.gazemedia)."""
from __future__ import annotations
import hashlib, io, json, zipfile
from datetime import datetime, timezone
from pathlib import PurePosixPath
from typing import Any
import pandas as pd
from PIL import Image

FORMAT = "gazemedia-project"
FORMAT_VERSION = 1
MAX_MEMBER_BYTES = 250 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 500 * 1024 * 1024


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_safe(value: Any):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()
                if isinstance(v, (str, int, float, bool, list, tuple, dict)) or v is None}
    return None


def build_project(image_bytes: bytes | None, data_bytes: bytes | None,
                  data_frame: pd.DataFrame | None, state: dict,
                  image_name: str = "stimulus", data_name: str = "data.csv") -> bytes:
    """Create a .gazemedia ZIP. Original inputs are retained byte-for-byte."""
    files: dict[str, bytes] = {}
    if image_bytes:
        Image.open(io.BytesIO(image_bytes)).verify()
        files["sources/stimulus"] = image_bytes
    if data_bytes:
        files["sources/data_original"] = data_bytes
    elif data_frame is not None and not data_frame.empty:
        buf = io.StringIO()
        data_frame.to_csv(buf, index=False)
        files["sources/data.csv"] = buf.getvalue().encode("utf-8-sig")
    safe_state = {k: _json_safe(v) for k, v in state.items()
                  if k.startswith("gm_") and k not in {"gm_image_bytes", "gm_data_bytes", "gm_data_frame"}}
    manifest = {
        "format": FORMAT, "format_version": FORMAT_VERSION,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "image_name": image_name, "data_name": data_name,
        "image_sha256": _sha(image_bytes) if image_bytes else None,
        "data_sha256": _sha(data_bytes) if data_bytes else None,
        "members": {name: {"sha256": _sha(payload), "size": len(payload)} for name, payload in files.items()},
    }
    files["project.json"] = json.dumps({"manifest": manifest, "state": safe_state},
                                        ensure_ascii=False, indent=2).encode("utf-8")
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, payload in files.items():
            zf.writestr(name, payload)
    return out.getvalue()


def read_project(payload: bytes) -> dict:
    """Validate archive paths, sizes, hashes, image and tabular data before returning."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(payload), "r")
    except Exception as exc:
        raise ValueError("Файл не является корректным архивом VESTIFORMA.") from exc
    with zf:
        infos = zf.infolist()
        names = [info.filename for info in infos]
        if len(names) > 100:
            raise ValueError("В проекте слишком много файлов.")
        if len(names) != len(set(names)):
            raise ValueError("Архив содержит повторяющиеся имена файлов.")
        total_uncompressed = 0
        for info in infos:
            p = PurePosixPath(info.filename)
            if (p.is_absolute() or ".." in p.parts or "\\" in info.filename
                    or info.file_size > MAX_MEMBER_BYTES):
                raise ValueError("Архив содержит небезопасный путь или слишком большой файл.")
            total_uncompressed += info.file_size
            if total_uncompressed > MAX_TOTAL_UNCOMPRESSED_BYTES:
                raise ValueError("Распакованный проект превышает допустимый общий размер.")
        if "project.json" not in names:
            raise ValueError("В архиве отсутствует описание проекта.")
        try:
            doc = json.loads(zf.read("project.json"))
        except Exception as exc:
            raise ValueError("Не удалось прочитать описание проекта.") from exc
        if not isinstance(doc, dict):
            raise ValueError("Описание проекта имеет неверный формат.")
        manifest = doc.get("manifest", {})
        if not isinstance(manifest, dict):
            raise ValueError("Манифест проекта имеет неверный формат.")
        if manifest.get("format") != FORMAT or manifest.get("format_version") != FORMAT_VERSION:
            raise ValueError("Формат проекта не поддерживается этой версией VESTIFORMA.")
        members = manifest.get("members", {})
        if not isinstance(members, dict):
            raise ValueError("Список файлов проекта имеет неверный формат.")
        content = {}
        for name, meta in members.items():
            member_path = PurePosixPath(str(name))
            if (not isinstance(name, str) or name not in names or name == "project.json"
                    or member_path.is_absolute() or ".." in member_path.parts or "\\" in name
                    or not isinstance(meta, dict)):
                raise ValueError(f"В проекте отсутствует или некорректно описан файл: {name}")
            raw = zf.read(name)
            if len(raw) != meta.get("size") or _sha(raw) != meta.get("sha256"):
                raise ValueError(f"Контрольная сумма не совпадает: {name}")
            content[name] = raw
        image = content.get("sources/stimulus")
        if image:
            try:
                Image.open(io.BytesIO(image)).verify()
            except Exception as exc:
                raise ValueError("Исходное изображение повреждено.") from exc
        data_raw = content.get("sources/data_original") or content.get("sources/data.csv")
        state = doc.get("state", {})
        if not isinstance(state, dict):
            raise ValueError("Состояние рабочего пространства имеет неверный формат.")
        return {"manifest": manifest, "state": state,
                "image_bytes": image, "data_bytes": data_raw,
                "image_name": manifest.get("image_name", "stimulus"),
                "data_name": manifest.get("data_name", "data.csv")}
