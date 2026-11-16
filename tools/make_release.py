"""Pack a built mod into a shareable zip with VANILLA icons (FPS Map overrides replaced back).

usage: python make_release.py <factor> <built_mod_dir> <out_zip> [fps_map_dir]
"""
import os, sys, zipfile, tempfile, shutil
from upscale_tex import collect, job

F = float(sys.argv[1])
mod = sys.argv[2]
out_zip = sys.argv[3]
fps = sys.argv[4] if len(sys.argv) > 4 else None
name = os.path.basename(mod.rstrip('/\\'))

overlay = tempfile.mkdtemp()
replaced = set()
if fps:
    frames = collect()
    for dp, dn, fn in os.walk(os.path.join(fps, 'gfx', 'interface')):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), fps).replace(os.sep, '/')
            if rel.lower() in frames:
                st, r = job((frames[rel.lower()][0], frames[rel.lower()][1], F, overlay))
                if st == 'ok':
                    replaced.add(r.lower())

descriptor = open(os.path.join(mod, 'descriptor.mod'), encoding='utf-8').read()
with zipfile.ZipFile(out_zip, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for dp, dn, fn in os.walk(mod):
        for f in fn:
            ab = os.path.join(dp, f)
            rel = os.path.relpath(ab, mod).replace(os.sep, '/')
            src = os.path.join(overlay, rel) if rel.lower() in replaced else ab
            z.write(src, name + '/' + rel)
    z.writestr(name + '.mod', descriptor + 'path="mod/%s"\n' % name)
shutil.rmtree(overlay, ignore_errors=True)
print('packed', out_zip, 'vanilla icons restored:', len(replaced))
