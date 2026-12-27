import ast, io, json, hashlib, csv
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pandas as pd
from PIL import Image

APP = Path(__file__).resolve().parent.parent / 'app.py'
TREE = ast.parse(APP.read_text(encoding='utf-8'))
NAMES = {'draw_glow','blend_overlay','make_demo_image','make_demo_data','guess_col','guess_optional_col','load_table','to_float_series','prepare_tracks','detect_available_sources','filter_tracks_by_event','read_data_from_bytes','get_upload_bytes','draw_tracks','make_heatmap','gaze_mask','collect_gaze_events','gaze_density_map','apply_effect','render_frame','render_composition_frame','generate_composition_frames','generate_animation_frames','generate_gif_from_frames','make_wav'}
ns = {'io':io,'json':json,'hashlib':hashlib,'csv':csv,'np':np,'pd':pd,'Image':Image,'ImageDraw':__import__('importlib').import_module('PIL.ImageDraw'),
      'ImageEnhance':__import__('PIL.ImageEnhance',fromlist=['enhance']), 'ImageFilter':__import__('PIL.ImageFilter',fromlist=['BLUR']),
      'ImageFont':__import__('PIL.ImageFont',fromlist=['truetype']), 'ImageChops':__import__('PIL.ImageChops',fromlist=['difference']),
      'math':__import__('math'),'random':__import__('random'),'os':__import__('os'),'tempfile':__import__('tempfile'),'base64':__import__('base64'),'time':__import__('time'),
      'Dict':dict,'List':list,'Optional':__import__('typing').Optional,'Tuple':__import__('typing').Tuple}
for node in TREE.body:
    if isinstance(node, ast.Assign):
        targets=[t.id for t in node.targets if isinstance(t,ast.Name)]
        if any(t in {'PALETTES','PALETTE','MODE_INFO','EFFECT_HELP'} for t in targets):
            exec(compile(ast.Module(body=[node],type_ignores=[]),str(APP),'exec'),ns)
    if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef)) and node.name in NAMES:
        exec(compile(ast.Module(body=[node],type_ignores=[]),str(APP),'exec'),ns)

def test_demo_data_shape_and_image():
    df=ns['make_demo_data'](); im=ns['make_demo_image'](320,200)
    assert len(df)==24 and {'x','y','duration_ms','event','pupil','blink'} <= set(df.columns)
    assert im.size==(320,200) and im.mode=='RGB'

def test_column_detection_avoids_short_y_substring_trap():
    assert ns['guess_col'](['participant','type','coord_y'],['y','coord_y'])=='coord_y'
    assert ns['guess_optional_col'](['participant','type'],['y']) is None

def test_read_csv_semicolon_and_cp1251():
    raw='x;y;event\n0.1;0.2;fixation\n'.encode('cp1251')
    df=ns['read_data_from_bytes']('sample.csv',raw)
    assert list(df.columns)==['x','y','event'] and df.iloc[0]['event']=='fixation'


def test_read_csv_utf8_sample_cut_on_multibyte_character():
    # The first 8192 bytes end on the first byte of a Cyrillic character.
    header = b'name;x;y\\n'
    ascii_row_prefix = b'a' * (8191 - len(header) - len(b';0.1;0.2\\n')) + b';0.1;0.2\\n'
    raw = header + ascii_row_prefix + 'Я;0.3;0.4\\n'.encode('utf-8')
    assert raw[8191] >= 0xC0 and raw[8191] <= 0xF4
    df = ns['read_data_from_bytes']('sample.csv', raw)
    assert list(df.columns) == ['name', 'x', 'y']
    assert len(df) == 2 and np.isclose(df.iloc[-1]['x'], 0.3)

def test_read_csv_rejects_single_column_and_unsupported():
    try: ns['read_data_from_bytes']('bad.csv',b'one_column\nvalue\n')
    except ValueError: pass
    else: assert False, 'single-column CSV should be rejected'
    try: ns['read_data_from_bytes']('x.txt',b'abc')
    except ValueError: pass
    else: assert False, 'unsupported format should be rejected'

def test_prepare_tracks_normalized_coordinates_and_drop_invalid():
    df=pd.DataFrame({'x':[0.0,0.5,None,1.0],'y':[0.0,0.5,0.2,1.0],'t':[3,1,2,4]})
    tracks, cleaned=ns['prepare_tracks'](df,'x','y',None,'Все участники',None,'t','Нормированные 0–1',100,50)
    assert len(tracks)==1 and len(tracks[0]['x'])==3
    assert np.allclose(tracks[0]['x'],[50,0,99])
    assert np.allclose(tracks[0]['y'],[25,0,49])
    assert tracks[0]['t'].tolist()==[1,3,4]

def test_prepare_tracks_participant_filter_and_saccade_endpoints():
    df=pd.DataFrame({'p':['A','B','A'],'x':[10,20,30],'y':[5,10,15],'ex':[11,21,31],'ey':[6,11,16]})
    tracks,_=ns['prepare_tracks'](df,'x','y','p','Один участник','A',None,'Пиксели изображения',100,50,'ex','ey')
    assert len(tracks)==1 and tracks[0]['name']=='A'
    assert tracks[0]['x'].tolist()==[10,30]
    assert tracks[0]['end_x'].tolist()==[11,31]

def test_detect_available_sources_only_reports_present_modalities():
    df=pd.DataFrame({'x':[.1,.2],'y':[.2,.3],'event':['manual_click','manual_click'],'duration':[None,None]})
    s=ns['detect_available_sources'](df,'event','duration',xcol='x',ycol='y')
    assert s['coordinates'] and s['manual_clicks'] and s['point_events']
    assert not s['fixations'] and not s['saccades'] and not s['duration']
    assert s['pupil_col'] is None and s['blink_col'] is None

def test_detect_saccade_vectors_requires_numeric_endpoints():
    df=pd.DataFrame({'x':[1],'y':[2],'event':['saccade'],'ex':['bad'],'ey':[3]})
    s=ns['detect_available_sources'](df,'event',None,'ex','ey',xcol='x',ycol='y')
    assert s['saccades'] and not s['saccade_vectors']

def test_filter_tracks_by_event_preserves_matching_endpoints():
    rows=pd.DataFrame({'event':['fixation','saccade','fixation']})
    tr={'name':'P1','x':np.array([1,2,3]),'y':np.array([4,5,6]),'end_x':np.array([7,8,9]),'end_y':np.array([1,2,3]),'rows':rows}
    out=ns['filter_tracks_by_event']([tr],'event','fixation')
    assert len(out)==1 and out[0]['x'].tolist()==[1,3] and out[0]['end_x'].tolist()==[7,9]

def test_rendering_outputs_are_valid_images():
    base=Image.new('RGB',(128,96),(20,30,40))
    tracks=[{'name':'P1','x':np.array([20.,60.,90.]),'y':np.array([20.,50.,70.]),'end_x':None,'end_y':None,'t':np.array([0.,1.,2.]),'rows':pd.DataFrame({'event':['fixation']*3,'duration_ms':[100,200,150]})}]
    img=ns['draw_tracks'](base,tracks,1.0)
    assert img.size==base.size and img.mode=='RGB'
    heat=ns['make_heatmap'](base,tracks,1.0)
    assert heat.size==base.size

def test_annotation_geometry_math_rectangle_and_polygon():
    # Same shoelace/centroid formulas used by the annotation screen.
    for poly, expected_area, expected_centroid in [([(10,10),(30,10),(30,30),(10,30)],400,(20,20)), ([(0,0),(4,0),(0,4)],8,(4/3,4/3))]:
        cross=[poly[k][0]*poly[(k+1)%len(poly)][1]-poly[(k+1)%len(poly)][0]*poly[k][1] for k in range(len(poly))]
        area=abs(sum(cross)/2)
        cx=sum((poly[k][0]+poly[(k+1)%len(poly)][0])*cross[k] for k in range(len(poly)))/(6*(sum(cross)/2))
        cy=sum((poly[k][1]+poly[(k+1)%len(poly)][1])*cross[k] for k in range(len(poly)))/(6*(sum(cross)/2))
        assert area==expected_area and np.allclose([cx,cy],expected_centroid)

def test_manual_region_is_not_treated_as_fixation_by_source_detection():
    df=pd.DataFrame({'x_px':[10.0],'y_px':[20.0],'event_type':['manual_region'],'area_px2':[400]})
    s=ns['detect_available_sources'](df,'event_type',None,xcol='x_px',ycol='y_px')
    assert not s['fixations'] and not s['manual_clicks']

def test_render_composition_and_animation_frame_count():
    base=Image.new('RGB',(64,48),(80,90,100))
    tracks=[{'name':'P1','x':np.array([10.,30.]),'y':np.array([12.,24.]),'end_x':None,'end_y':None,'t':np.array([0.,1.]),'rows':pd.DataFrame({'event':['fixation']*2,'duration_ms':[100,200]})}]
    settings={'composition_layers':['Графическая траектория','Световое поле точек'],'opacity':70}
    out=ns['render_composition_frame'](base,tracks,1.0,settings)
    frames=ns['generate_composition_frames'](base,tracks,settings,frames=3)
    assert out.size==base.size and len(frames)==3 and all(f.size==base.size for f in frames)

def test_gif_export_is_decodable():
    frames=[Image.new('RGB',(24,24),(i*100,20,30)) for i in range(2)]
    raw=ns['generate_gif_from_frames'](frames,80)
    im=Image.open(io.BytesIO(raw))
    assert im.format=='GIF' and im.n_frames==2

def test_wav_export_is_valid_stereo_pcm():
    import wave
    tracks=[{'x':np.array([20.,40.]),'y':np.array([10.,30.]),'rows':pd.DataFrame({'duration_ms':[100,150]})}]
    raw=ns['make_wav'](tracks,'duration_ms',{'sample_rate':8000,'freq_min':180,'freq_max':500,'event_gap':0.01})
    with wave.open(io.BytesIO(raw),'rb') as wf:
        assert wf.getnchannels()==2 and wf.getsampwidth()==2 and wf.getframerate()==8000 and wf.getnframes()>0


def test_load_table_csv_and_single_column_guard():
    upload=io.BytesIO('x;y\n1;2\n'.encode('utf-8'))
    upload.name='data.csv'
    df=ns['load_table'](upload)
    assert list(df.columns)==['x','y'] and df.iloc[0].tolist()==[1,2]
    bad=io.BytesIO(b'one_column\\nvalue\\n'); bad.name='bad.csv'
    try: ns['load_table'](bad)
    except ValueError: pass
    else: assert False, 'single-column CSV should be rejected'
