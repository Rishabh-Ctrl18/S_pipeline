#!/usr/bin/env python3
"""Render one plan into -yt/-ig/-fb mp4s. Usage: build_from_plan.py queue/x.json out"""
import json, os, shutil, subprocess, sys
from PIL import Image

plan_path, out_dir = sys.argv[1], sys.argv[2]
plan = json.load(open(plan_path, encoding='utf-8'))
slug = plan['slug']
assert len(plan['lines']) >= 5, 'a plan needs at least 5 lines'
HOME = os.path.expanduser('~')
S = HOME + '/skills/faceless-shorts'
REPO = os.getcwd()
OUT = os.path.abspath(out_dir)
ENV = dict(os.environ, CHROME=os.environ.get('CHROME', '/usr/bin/google-chrome'))
os.makedirs(OUT, exist_ok=True)

def run(cmd, cwd=None):
    print('+', ' '.join(cmd), flush=True)
    subprocess.check_call(cmd, cwd=cwd, env=ENV)

def brightness(png):
    return Image.open(png).convert('L').resize((1, 1)).getpixel((0, 0))

root = HOME + '/faceless-shorts'
os.makedirs(root, exist_ok=True)
run(['bash', S + '/scripts/new_video.sh', 'paper-atlas', slug], cwd=root)
proj = root + '/' + slug

script = {
    'title': plan['title'], 'voice': 'am_michael', 'speed': 1.0, 'lead': 0.45, 'outro': 1.1,
    'gap': 0.25, 'music': plan.get('music', 'bed'), 'sources': plan.get('sources', []),
    'lines': [{'text': l['text'], 'caps': l['caps']} for l in plan['lines']],
}
json.dump(script, open(proj + '/script.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
with open(proj + '/src/plan.js', 'w', encoding='utf-8') as f:
    f.write('export default ' + json.dumps({'lines': [{'text': l['text'], 'scene': l.get('scene', {})} for l in plan['lines']]}, ensure_ascii=False) + ';\n')
shutil.copy(REPO + '/tools/renderer/shots.js', proj + '/src/shots.js')

py = S + '/scripts/py'
run([py, S + '/scripts/voice.py', '.'], cwd=proj)
run([py, S + '/scripts/words.py', '.'], cwd=proj)
run(['node', 'tools/capture.mjs', 'check'], cwd=proj)
run(['node', 'tools/capture.mjs', 'cues'], cwd=proj)
run([py, 'tools/mix.py', '.'], cwd=proj)
os.makedirs(proj + '/renders', exist_ok=True)
run(['node', 'tools/capture.mjs', 'sheet', 'review/all.jpg', '2', '8'], cwd=proj)
run(['node', 'tools/capture.mjs', 'video', 'renders/raw.mp4'], cwd=proj)

raw, final = proj + '/renders/raw.mp4', proj + '/renders/final.mp4'
for ts in ('1.0', '1.6', '2.2'):
    run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', ts, '-i', raw, '-frames:v', '1', '/tmp/cover.png'])
    if brightness('/tmp/cover.png') > 40:
        break
run(['ffmpeg', '-loglevel', 'error', '-y', '-i', raw, '-i', '/tmp/cover.png', '-filter_complex',
     "[0:v][1:v]overlay=enable='lt(t,0.1)'", '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22',
     '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', final])
run(['python3', REPO + '/tools/endcard.py', final, OUT, slug])
shutil.copy(proj + '/review/all.jpg', OUT + '/sheet.jpg')
shutil.copy(plan_path, OUT + '/plan.json')
print('DONE', os.listdir(OUT))
