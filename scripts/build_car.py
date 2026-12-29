"""Turns the downloaded car into the one in the pictures and puts it in the hall or the meadow.

blender -b --python scripts/build_car.py -- FOLDER_WITH_THE_DOWNLOAD OUT.blend [meadow]

FOLDER_WITH_THE_DOWNLOAD is the unpacked Sketchfab archive (it contains source/ and textures/).
With "meadow" the car stands in the meadow at sunset; the first run downloads about 225 MB from Poly Haven.
The download itself is not changed; the work happens in a temporary folder.
"""
import bpy, os, shutil, subprocess, sys, tempfile

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
meadow = args[2:] == ["meadow"]
if len(args) != 2 and not meadow:
    sys.exit(__doc__)
src, out = (os.path.abspath(p) for p in args[:2])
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
assets = os.path.join(here, "..", "meadow_assets")
if meadow:
    STAGES.append(("Camaro_v7.blend", "meadow"))
    r = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--python-exit-code", "1",
                        "-P", os.path.join(here, "get_meadow_assets.py")])
    if r.returncode:
        sys.exit("Downloading the meadow assets failed.")
with tempfile.TemporaryDirectory() as work:
    shutil.copytree(os.path.join(here, "stages"), os.path.join(work, "scripts"))
    os.makedirs(os.path.join(work, "source", "source"))
    shutil.copy(car, os.path.join(work, "source", "source"))
    shutil.copytree(tex, os.path.join(work, "source", "textures"))
    shutil.copytree(os.path.join(here, "..", "textures"), os.path.join(work, "textures"))
    if meadow:
        shutil.copytree(assets, os.path.join(work, "assets_polyhaven"))
    env = dict(os.environ, FINAL="1")
    for i, (blend, script) in enumerate(STAGES, 1):
        print(f"[{i}/{len(STAGES)}] {script}", flush=True)
        r = subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "--disable-autoexec",
                            "--python-exit-code", "1", blend, "-P", f"scripts/{script}.py"],
                           cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if r.returncode:
            sys.exit(r.stdout[-3000:] + f"\nStage {script} failed.")
    shutil.copy(os.path.join(work, "Camaro_v8.blend" if meadow else "Camaro_v7.blend"), out)
print("Saved", out)
