"""Denizaltı sahnesi (Blender içinde). blender -b -P derin.py -- is.json
Ölçü birimi metre. Su, ışık ve renk derinliğe göre değişir; canlılar gerçek boyunda durur."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *
import derin_yardim as D
from mathutils import Quaternion

IS = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
S = IS["sahne"]
s = kur(IS["ornek"], IS["olcek"], IS["fps"], "AgX", "AgX - Medium High Contrast")
s.cycles.volume_bounces, s.cycles.diffuse_bounces = 0, 2
s.view_settings.exposure = .25
D.su_grubu()
D.dunya()
der = [tuple(q) for q in S.get("derinlik", [[0, 600]])]
derinlik = lambda t: ara(t, der)[0]
sig = min(q[1] for q in der) < 150
kar = D.Kar(n=4200)


class Glb:
    """Kullanıcının kendi modeli: boyu ölçeklenir, burnu 'on' ekseninden (+x, -x, +y, -y) yola döner."""

    def __init__(b, e):
        eski = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=e["ne"])
        Y = [o for o in bpy.data.objects if o not in eski]
        b.k, ic = bos("canli"), bos("ic")
        ic.parent = b.k
        for o in [o for o in Y if o.parent is None]:
            o.parent = ic
        bpy.context.view_layer.update()
        N = np.array([o.matrix_world @ Vector(c) for o in Y if o.type == "MESH" for c in o.bound_box])
        a, z = N.min(0), N.max(0)
        ol = e.get("boy", 5) / max(z - a)
        yon = {"+x": 90, "-x": -90, "+y": 180, "-y": 0}[e.get("on", "-y")]
        ic.scale, ic.rotation_euler.z = (ol,) * 3, math.radians(-yon)
        ic.location = -(Matrix.Rotation(math.radians(-yon), 3, "Z") @ Vector((a + z) / 2)) * ol

    def koy(b, yer, yon, yat=0.0):
        y = Vector(yon).normalized()
        b.k.rotation_mode = "QUATERNION"
        b.k.location, b.k.rotation_quaternion = yer, (-y).to_track_quat("Y", "Z") @ Quaternion((0, 1, 0), math.radians(yat))


C = []
for e in S["canlilar"]:
    if e["ne"] == "balina":
        b = D.Balina(e.get("boy", 16))
    elif e["ne"] == "kalamar":
        b = D.Kalamar()
        b.k.scale = (e.get("boy", 13) / 10.4,) * 3
    else:
        b = Glb(e)
    b.e = e
    b.K = [(k["t"], *k["yer"], *k.get("yon", e.get("yon", [0, -1, 0])), k.get("yat", 0)) for k in e.get("yol", [{"t": 0, "yer": e.get("yer", [0, 0, 0])}])]
    C.append(b)
yz = D.yuzey() if S.get("yuzey") else None
hz = D.Huzme(n=140, tohum=3) if sig else None
if yz:
    yz[0].data.materials[0]["susuz"] = 0
D.sisle()

GS = Vector((9, 20, 38))
gunes = isik("SUN", GS, (0, 0, 0), 4, (.5, .82, 1), .02)
LG = [isik("AREA", (0, 0, 0), (0, 0, 1), 0, r, b, shape="DISK") for r, b in (((.48, .80, 1), 3), ((.35, .65, 1), 6), ((.5, .8, 1), 5))]
kam = kamera(s, 30, S.get("diyafram", 4))
KM = [(k["t"], *k["yer"], *k["bak"], k.get("mm", 32), k.get("don", 0)) for k in S["kamera"]]
son = lambda a, b, u: tuple(x + (y - x) * u for x, y in zip(a, b))
OL = {f"o{i}{u}": o[u] for i, o in enumerate(S.get("olculer", [])) for u in "ab"}
fener = S.get("isik", 1.0)


def ayar(t):
    dr = max(0, derinlik(t))
    u = 1 - math.exp(-dr / 85)                                   # 0 yüzey mavisi, 1 tam karanlık
    D.su(son((.0015, .014, .042), (.0016, .0046, .0085), u), son((.016, .135, .300), (.0040, .0125, .0215), u), S.get("sis", .034 - .010 * u))
    gunes.data.energy = 4.4 * math.exp(-dr / 70)
    D.hale_koy(GS, .55 * math.exp(-dr / 60))
    f = (t * 24) % 160
    s.frame_set(int(f), subframe=f - int(f))
    for b in C:
        q = ara(t, b.K)
        if isinstance(b, D.Kalamar):
            b.k.location = Vector(q[:3]) + Vector((0, 0, .06 * math.sin(t * .9)))
            b.k.rotation_quaternion = Vector(q[3:6]).to_track_quat("-Y", "Z") @ Quaternion((0, 1, 0), math.radians(q[6]))
            b.poz(t + 3, b.e.get("acik", .30) + .06 * math.sin(t * .8))
        else:
            b.koy(q[:3], q[3:6], q[6] + 2.5 * math.sin(t * .45))
        if isinstance(b, D.Balina):
            b.mt.nodes["KG"].outputs[0].default_value = 5 * math.exp(-dr / 40)
            b.mt.nodes["KAUS"].inputs["Location"].default_value = (.35 * t, .22 * t, 0)
    q = ara(t, KM)
    y, h = Vector(q[:3]), Vector(q[3:6])
    y += Vector((math.sin(t * 1.1) + .4 * math.sin(t * 2.7 + 1), math.sin(t * .9 + 2), math.sin(t * 1.3 + 4))) * .012
    kam.location, kam.data.lens = y, q[6]
    kam.rotation_quaternion = (h - y).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), math.radians(q[7]))
    kam.data.dof.focus_distance = (h - y).length
    R, g = (h - y).length, 1 - math.exp(-dr / 120)               # derinde ışık kameradaki fenerden gelir
    sag = (h - y).cross(Vector((0, 0, 1))).normalized()
    for l, p, w in zip(LG, (y - sag * R * .55 + Vector((0, 0, R * .55)), h + sag * R * .6 - Vector((0, 0, R * .5)), h + (h - y) * .5 + Vector((0, 0, R * .6))), (44, 11, 40)):
        l.location = p
        l.rotation_euler = (h - p).to_track_quat("-Z", "Y").to_euler()
        l.data.energy = w * R * R * g * fener
    hiz = S.get("akinti", [.1, .1, -.05])
    kar.koy(y, tuple(v * t for v in hiz))
    kar.e.inputs[1].default_value = .10 * (1 - u) + .006
    if hz:
        hz.koy(t, y, GS, 1.15 * math.exp(-dr / 75), 0 if yz else y.z + 17, (y.x * .4, y.y * .4 + 3))
    if yz:
        D.dalga(yz[0], yz[1], t)
        yz[2].inputs["Location"].default_value = (.5 * t, .3 * t, .25 * t)
        yz[3].inputs[1].default_value = GS.normalized()


cizdir(s, IS["kareler"], ayar, IS["cikti"], (lambda t: OL) if OL else None)
