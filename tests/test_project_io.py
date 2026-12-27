import io, json, zipfile
import pandas as pd
import pytest
from PIL import Image
from project_io import build_project, read_project


def sample_image():
    b = io.BytesIO()
    Image.new('RGB', (32, 24), (20, 40, 60)).save(b, format='PNG')
    return b.getvalue()


def test_project_roundtrip_keeps_sources_and_state():
    image = sample_image()
    data = b'x_px,y_px\n10,12\n'
    state = {'gm_step': 'studio', 'gm_manual_clicks': [{'event_type': 'manual_region', 'vertices': [{'x_px': 2, 'y_px': 3}, {'x_px': 8, 'y_px': 3}, {'x_px': 5, 'y_px': 9}], 'label': 'AOI'}], 'other': 'ignored'}
    archive = build_project(image, data, None, state, 'stimulus.png', 'gaze.csv')
    restored = read_project(archive)
    assert restored['image_bytes'] == image
    assert restored['data_bytes'] == data
    assert restored['state']['gm_step'] == 'studio'
    assert restored['state']['gm_manual_clicks'][0]['vertices'][1]['x_px'] == 8
    assert 'other' not in restored['state']
    assert restored['image_name'] == 'stimulus.png'


def test_project_can_store_dataframe_when_original_csv_missing():
    df = pd.DataFrame({'x_px': [1, 2], 'y_px': [3, 4]})
    restored = read_project(build_project(None, None, df, {}))
    assert b'x_px,y_px' in restored['data_bytes']


def test_project_rejects_non_project_zip():
    b = io.BytesIO()
    with zipfile.ZipFile(b, 'w') as z:
        z.writestr('hello.txt', 'hello')
    with pytest.raises(ValueError, match='описание проекта'):
        read_project(b.getvalue())


def test_project_rejects_tampered_member():
    archive = build_project(sample_image(), None, None, {})
    source = io.BytesIO(archive)
    out = io.BytesIO()
    with zipfile.ZipFile(source) as zin, zipfile.ZipFile(out, 'w') as zout:
        for item in zin.infolist():
            raw = zin.read(item.filename)
            if item.filename == 'sources/stimulus':
                raw += b'tamper'
            zout.writestr(item.filename, raw)
    with pytest.raises(ValueError, match='Контрольная сумма'):
        read_project(out.getvalue())


def test_project_rejects_unsupported_version():
    archive = build_project(None, None, None, {})
    source, out = io.BytesIO(archive), io.BytesIO()
    with zipfile.ZipFile(source) as zin, zipfile.ZipFile(out, 'w') as zout:
        for item in zin.infolist():
            raw = zin.read(item.filename)
            if item.filename == 'project.json':
                doc = json.loads(raw)
                doc['manifest']['format_version'] = 999
                raw = json.dumps(doc).encode()
            zout.writestr(item.filename, raw)
    with pytest.raises(ValueError, match='не поддерживается'):
        read_project(out.getvalue())


def test_project_rejects_duplicate_archive_members():
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, 'w') as z:
        z.writestr('project.json', json.dumps({'manifest': {'format': 'gazemedia-project', 'format_version': 1}}))
        z.writestr('project.json', '{}')
    with pytest.raises(ValueError, match='повторяющиеся'):
        read_project(archive.getvalue())


def test_project_rejects_unsafe_member_path_in_manifest():
    archive = io.BytesIO()
    doc = {'manifest': {'format': 'gazemedia-project', 'format_version': 1,
                        'members': {'../outside.txt': {'sha256': 'x', 'size': 1}}}, 'state': {}}
    with zipfile.ZipFile(archive, 'w') as z:
        z.writestr('project.json', json.dumps(doc))
        z.writestr('../outside.txt', 'x')
    with pytest.raises(ValueError, match='небезопасный путь'):
        read_project(archive.getvalue())
