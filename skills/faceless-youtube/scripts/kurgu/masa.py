"""Masa sahnesi (Blender içinde): gerçek belge + vurgulanan satır ("masa") ya da işaretlenen kart tablosu ("tablo").
blender -b -P masa.py -- is.json"""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *

IS = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
S, SURE, KOYU = IS["sahne"], IS["sahne"]["sure"], IS["stil"] == "dosya"
UYARI = []
s = kur(IS["ornek"], IS["olcek"], IS["fps"], *(("AgX", "AgX - Medium High Contrast") if KOYU else ("Standard",)))
dunya(s, (.6, .75, .85), .06 if KOYU else .28)

m = bpy.data.materials.new("ahsap")
m.use_nodes = True
nt = m.node_tree
b, bag = nt.nodes["Principled BSDF"], nt.links.new
g, mp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMapping")
mp.inputs["Scale"].default_value = (.13,) * 3
bag(g.outputs["Position"], mp.inputs[0])
d, r, n = [resim(nt, IS["ahsap"][k], k == "diff") for k in ("diff", "rough", "nor_gl")]
for q in (d, r, n):
    bag(mp.outputs[0], q.inputs[0])
h = nt.nodes.new("ShaderNodeHueSaturation")
h.inputs["Value"].default_value = .32 if KOYU else .92
h.inputs["Saturation"].default_value = 1 if KOYU else .9
bag(d.outputs[0], h.inputs["Color"])
bag(h.outputs[0], b.inputs["Base Color"])
bag(r.outputs[0], b.inputs["Roughness"])
nm = nt.nodes.new("ShaderNodeNormalMap")
bag(n.outputs[0], nm.inputs[1])
bag(nm.outputs[0], b.inputs["Normal"])
ag("masa", [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], m)


VURGU, TIK, ODAK = [], [], {}
if S["tur"] == "masa":
    B = []
    for i, e in enumerate(S["belgeler"]):
        x, y = e.get("yer", [0, 0])
        o, H = kagit(e["dosya"], e.get("en", 6), (x, y, .012 * i), e.get("don", 0), .045, .14 if e.get("foto") else 0, (1, .985, .90) if not e.get("foto") else (1, .98, .92), i + 2)
        B.append((o, e.get("en", 6), H))

    def nokta(i, u, v, z=0.0):
        o, w, H = B[i]
        c, k = math.cos(o.rotation_euler.z), math.sin(o.rotation_euler.z)
        x, y = (u - .5) * w, (.5 - v) * H
        return o.location.x + x * c - y * k, o.location.y + x * k + y * c, o.location.z + z

    fos = bpy.data.materials.new("fosfor")
    fos.use_nodes = True
    tr = fos.node_tree.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value = (*[max(.24, v) for v in renk(S.get("vurgu_rengi"), "#ff6a48")], 1)
    fos.node_tree.links.new(tr.outputs[0], fos.node_tree.nodes["Material Output"].inputs[0])
    for v in S.get("vurgular", []):
        i, (x0, y0, x1, y1) = v.get("belge", 0), v["kutu"]
        o, w, H = B[i]
        W_, H_ = (x1 - x0) * w, (y1 - y0) * H
        q = ag("vurgu", [(0, -H_ / 2, 0), (W_, -H_ / 2, 0), (W_, H_ / 2, 0), (0, H_ / 2, 0)], [(0, 1, 2, 3)], fos)
        q.location, q.rotation_euler.z, q.visible_shadow = nokta(i, x0, (y0 + y1) / 2, .036), o.rotation_euler.z, False
        f = None
        if v.get("fis"):                                         # vurgunun altına düşen kâğıt fiş
            f = bos("fis")
            y = yazi(v["fis"], max(.16, H_ * 1.05), mat("daktilo", (.045, .04, .035), .9), ana=f, kal=.001)
            bpy.context.view_layer.update()
            bo = max(.16, H_ * 1.05)
            kutu(y.dimensions.x + bo * .7, bo * 1.35, .012, mat("fis", (.86, .80, .62), .85), (0, .01, 0), f)
            y.location.z = .008
            f["yer"] = nokta(i, (x0 + x1) / 2, y1 + bo * .85 / H, .06)
            f["don"] = o.rotation_euler.z + math.radians([-2, 1.5, -1, 2][len(VURGU) % 4])
        VURGU.append((v["t"], q, f))
    KAM = [(k["t"], *nokta(k.get("belge", 0), *k.get("nokta", [.5, .5]))[:2], math.log(k.get("en", 8) / .72), k.get("egim", 22), k.get("yon", 0)) for k in S["kamera"]]
else:                                                            # tablo
    K = S["kartlar"]
    gr = list(dict.fromkeys(k.get("grup", "") for k in K))
    sut = S.get("sutun") or max(2, round(math.sqrt(len(K) * 1.5) / len(gr)))
    say = {}
    en, bo = 2.3, 2.35
    for i, k in enumerate(K):
        gi = gr.index(k.get("grup", ""))
        n = say.get(gi, 0)
        say[gi] = n + 1
        x, y = gi * (sut * (en + .28) + 1.0) + (n % sut) * (en + .28), -(n // sut) * bo
        R = random.Random(i)
        kagit(k["foto"], en - .16, (x, y, .01), R.uniform(-1.4, 1.4), .02, .08, tohum=i + 3, oranli=1.6, alt=.46)
        c = renk(k.get("renk"), "#22406b")
        t = yazi(k["ad"], .27, mat("ad", c, .8), "Geist-SemiBold.ttf", kal=.001)
        bpy.context.view_layer.update()
        if t.dimensions.x > en - .3:
            t.scale = ((en - .3) / t.dimensions.x,) * 3
        t.location, t.visible_shadow = (x, y - .91, .045), False
        ODAK[i] = (x, y - .15)
    X = [v[0] for v in ODAK.values()]
    Yy = [v[1] for v in ODAK.values()]
    for gi, a in enumerate(gr):
        if a:
            x = gi * (sut * (en + .28) + 1.0) + (min(sut, say[gi]) - 1) * (en + .28) / 2
            t = yazi(a, .55, mat("grup", (.05, .06, .08), .8), "InstrumentSerif-Regular.ttf", kal=.001)
            bpy.context.view_layer.update()
            kutu(t.dimensions.x + .5, .8, .03, mat("serit", (.84, .83, .77), .8), (x, 1.55, .02))
            t.location = (x, 1.56, .04)
    genel = ((min(X) + max(X)) / 2, (min(Yy) + max(Yy)) / 2 + (.35 if gr != [""] else 0), max(max(X) - min(X) + en * 1.5, (max(Yy) - min(Yy) + bo * 1.6) * 16 / 9))
    yes = mat("tik", renk(S.get("tik_rengi"), "#1f8f3a"), .45)
    for t in S.get("tikler", []):
        x, y = ODAK[t["kart"]]
        P = [(x + .42, y + .30, .10), (x + .62, y + .06, .10), (x + 1.05, y + .66, .10)]
        o = boru(P, .062, yes)
        TIK.append((t["t"], o))
    KAM = []
    for k in S["kamera"]:
        x, y, w = genel if k.get("genis") else (*ODAK[k["kart"]], 4.4)
        KAM.append((k["t"], x, y, math.log(k.get("en", w) / .72), k.get("egim", 24), k.get("yon", 0)))

KAM.sort()
cam = kamera(s, 50, .8 if S["tur"] == "masa" else 2.0)
lam = isik("SPOT", (-4, 4, 7), (0, 0, 0), 1500, (1, .84, .62), .55, spot_size=math.radians(70), spot_blend=.95) if KOYU else isik("SUN", (-5, 5, 7), (0, 0, 0), 2.3, (1, .95, .86), .06)
dol = isik("AREA", (5, -4, 7), (0, 0, 0), 75 if KOYU else 120, (.6, .78, 1) if KOYU else (1, .98, .95), 6)


def ayar(t):
    x, y, d, e, w = ara(t, KAM)
    D = math.exp(d)
    kamera_koy(cam, (x, y, .02), D, e, w)
    if KOYU:                                                     # lamba kamerayla gezer, ışık hafif titrer
        k = max(.8, D / 9)
        lam.location = (x - 4 * k, y + 4 * k, 7 * k)
        lam.rotation_euler = (Vector((x, y, 0)) - lam.location).to_track_quat("-Z", "Y").to_euler()
        lam.data.energy = 1500 * k * k * (1 + .012 * math.sin(t * 9) + .008 * math.sin(t * 23))
    for a, q, f in VURGU:
        k = yumusak((t - a) / .4)
        goster(q, k > 0)
        q.scale.x = max(.001, k)
        if f:
            v = sinir((t - a - .15) / .3)
            goster(f, v > 0)
            z = (1 - v) ** 3
            x_, y_, z_ = f["yer"]
            f.location, f.rotation_euler = (x_, y_, z_ + .8 * z), (.5 * z, -.3 * z, f["don"] + .35 * z)
    for a, o in TIK:
        k = yumusak((t - a) / .35)
        goster(o, k > 0)
        o.data.bevel_factor_end = max(.001, k)


if IS.get("denetle"):
    json.dump(UYARI, open(IS["denetle"], "w", encoding="utf-8"))
if IS["kareler"]:
    cizdir(s, IS["kareler"], ayar, IS["cikti"])
