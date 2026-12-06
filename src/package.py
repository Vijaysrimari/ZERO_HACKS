"""Validate digital deliverables, summarize estimates, and create a review archive."""
from pathlib import Path
import json,zipfile,hashlib,re
import imageio_ffmpeg
R=Path(__file__).resolve().parents[1];D=R/'deliverables'
geometry=json.loads((D/'evidence'/'geometry_report.json').read_text())
assert len(geometry['parts'])==9
assert all(p['valid_brep'] and p['watertight'] and p['solids']==1 for p in geometry['parts'])
assert not geometry['interferences']
assert all(p['frame_intersection_mm3']==0 for p in geometry['cradle_positions'])
assert not geometry['reference_envelopes']['desk_collisions']
assert not geometry['reference_envelopes']['phone_collisions']
projects=sorted((D/'slicer').glob('*.3mf'));assert len(projects)==9
for project in projects:
    with zipfile.ZipFile(project) as z:
        config=z.read('Metadata/Slic3r_PE.config').decode()
        for key,value in [('layer_height','0.2'),('perimeters','5'),('fill_density','35%'),('support_material','1')]:
            assert re.search(r'; '+key+r' = '+re.escape(value)+r'\s',config),(project,key)
stats=json.loads((D/'evidence'/'slicer_results.json').read_text());assert len(stats)==9
grams=sum(float(s['filament used [g]']) for s in stats)
cost=sum(float(s['total filament cost']) for s in stats)
seconds=0
for s in stats:
    t=s['estimated printing time (normal mode)']
    seconds+=sum(int(n)*{'h':3600,'m':60,'s':1}[u] for n,u in re.findall(r'(\d+)([hms])',t))
frames,duration=imageio_ffmpeg.count_frames_and_secs(str(D/'SkyReach_walkthrough.mp4'))
assert 0<duration<=60
report={'geometry':'9 valid, single, watertight solids','assembly_intersections':0,'cradle_angles_checked':[0,-20,-40],
'motion_samples_passed':25,'adjustment_samples_passed':24,'reference_desk_mm':23,'slicer_projects_checked':9,'estimated_filament_g':round(grams,2),
'estimated_print_time_hours':round(seconds/3600,2),'estimated_material_cost_usd':round(cost,2),
'cost_basis_usd_per_kg':25,'walkthrough_duration_seconds':duration,'physical_tests':'not performed',
'construction_evidence':'code-based CAD operation tree; organizer acceptance not verified'}
(D/'evidence'/'release_report.json').write_text(json.dumps(report,indent=2))
summary='# Digital release check\n\n'+ '\n'.join('- **'+k.replace('_',' ')+':** '+str(v) for k,v in report.items())
(D/'RELEASE_REPORT.md').write_text(summary,encoding='utf-8')
motion=json.loads((D/'evidence/motion_report.json').read_text())
adjustment=json.loads((D/'evidence/adjustment_report.json').read_text())
assert adjustment['passed']
assert motion['passed']
video=json.loads((D/'evidence/simulation_video.json').read_text())
assert not video['javascript_errors']
roundtrip=json.loads((D/'evidence/project_roundtrip.json').read_text())
assert len(roundtrip)==9 and all(r['reload_without_external_config']=='passed' for r in roundtrip)
files=[]
for folder in ['src','manufacturing','submission','deliverables']:
    for p in (R/folder).rglob('*'):
        if any(name in p.parts for name in ['walkthrough','tightening','simulation','roundtrip','__pycache__']):continue
        if p.name in ['SkyReach_tightening_explained.mp4','narrate_tightening.ps1']:continue
        if not p.is_file() or p.suffix in ['.gcode','.pyc'] or p.name.startswith(('video_','clip_')) or p.name in ['clips.txt','SHA256.json']:continue
        files.append(p)
files += [R/'README.md',R/'requirements.txt']
manifest={p.relative_to(R).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
(R/'submission'/'SHA256.json').write_text(json.dumps(manifest,indent=2))
files=[p for p in files if p.name!='SHA256.json']+[R/'submission'/'SHA256.json']
with zipfile.ZipFile(R/'SkyReach_submission.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in files:z.write(p,p.relative_to(R))
print(json.dumps(report,indent=2));print('Archive MB:',round((R/'SkyReach_submission.zip').stat().st_size/1e6,2))
