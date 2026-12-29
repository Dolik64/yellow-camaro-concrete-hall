"""Turns the downloaded car into the one in the picture and puts it in the hall.

blender -b --python scripts/build_car.py -- FOLDER_WITH_THE_DOWNLOAD OUT.blend

FOLDER_WITH_THE_DOWNLOAD is the unpacked Sketchfab archive (it contains source/ and textures/).
The download itself is not changed; the work happens in a temporary folder.
"""
import bpy, os, shutil, subprocess, sys, tempfile

if "--" not in sys.argv or len(sys.argv[sys.argv.index("--") + 1:]) != 2:
    sys.exit(__doc__)
src, out = (os.path.abspath(p) for p in sys.argv[sys.argv.index("--") + 1:])
here = os.path.dirname(os.path.abspath(__file__))
car = os.path.join(src, "source", "1977CamaroBee.blend")
tex = os.path.join(src, "textures")
for p in (car, tex):
    if not os.path.exists(p):
        sys.exit("Not found: " + p)
if not out.endswith(".blend") or os.path.exists(out):
    sys.exit("OUT must be a new .blend file: " + out)

STAGES = [  # input file, script
    ("source/source/1977CamaroBee.blend", "build"),
    ("Camaro.blend", "geometry"),
    ("Camaro_v2.blend", "look"),
    ("Camaro_v3.blend", "controls"),
    ("Camaro_v3.blend", "panels"),
    ("Camaro_v4.blend", "realism"),
    ("Camaro_v5.blend", "doors"),
    ("Camaro_v6.blend", "patina"),
]
with tempfile.TemporaryDirectory() as work:
    shutil.copytree(os.path.join(here, "stages"), os.path.join(work, "scripts"))
    os.makedirs(os.path.join(work, "source", "source"))
    shutil.copy(car, os.path.join(work, "source", "source"))
    shutil.copytree(tex, os.path.join(work, "source", "textures"))
    shutil.copytree(os.path.join(here, "..", "textures"), os.path.join(work, "textures"))
    env = dict(os.environ, FINAL="1")
    for i, (blend, script) in enumerate(STAGES, 1):
        print(f"[{i}/{len(STAGES)}] {script}", flush=True)
        r = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--disable-autoexec",
                            "--python-exit-code", "1", blend, "-P", f"scripts/{script}.py"],
                           cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if r.returncode:
            sys.exit(r.stdout[-3000:] + f"\nStage {script} failed.")
    shutil.copy(os.path.join(work, "Camaro_v7.blend"), out)
print("Saved", out)
