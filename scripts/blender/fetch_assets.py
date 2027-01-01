"""Downloads the CC0 Poly Haven assets the scenes use into assets-inbox/polyhaven (ignored by git)."""
import json
import pathlib
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2] / "assets-inbox" / "polyhaven"
MODELS = ["brass_diya_lantern", "brass_pot_01", "brass_pot_02", "brass_goblets", "brass_vase_01", "brass_vase_03", "brass_pan_01", "lantern_chandelier_01"]
TEXTURES = ["red_sandstone_wall", "white_sandstone_blocks_02", "marble_01", "rosewood_veneer1", "velour_velvet", "yellow_plaster"]
HDRIS = ["qwantani_dawn_puresky", "qwantani_mid_morning_puresky"]


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "invite-render-script"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def save(url, path):
    path = path.resolve()
    if ROOT.resolve() not in path.parents:
        raise ValueError(f"refusing to write outside the asset folder: {path}")
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(get(url))


def files(asset):
    return json.loads(get(f"https://api.polyhaven.com/files/{asset}"))


for name in MODELS:
    entry = files(name)["gltf"]["2k"]["gltf"]
    save(entry["url"], ROOT / name / f"{name}.gltf")
    for relative, item in entry["include"].items():
        save(item["url"], ROOT / name / relative)
    print("model", name)

for name in TEXTURES:
    info = files(name)
    for key, short in (("Diffuse", "diff"), ("nor_gl", "nor"), ("Rough", "rough")):
        if key in info:
            save(info[key]["2k"]["jpg"]["url"], ROOT / name / f"{short}.jpg")
    print("texture", name, sorted(p.name for p in (ROOT / name).iterdir()))

for name in HDRIS:
    save(files(name)["hdri"]["2k"]["hdr"]["url"], ROOT / "hdri" / f"{name}.hdr")
    print("hdri", name)
