"""Kanıt panosu (Blender içinde): karanlık odada tek lamba, mantar pano, raptiyeli fotoğraf ve belgeler, aralarında ip.
blender -b -P pano.py -- is.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *

IS = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
S = IS["sahne"]
s = kur(IS["ornek"], IS["olcek"], IS["fps"], "AgX", "AgX - Medium High Contrast")
dunya(s, (.30, .42, .60), .035)

m = bpy.data.materials.new("mantar")
m.use_nodes = True
nt = m.node_tree
b, bag, yeni = nt.nodes["Principled BSDF"], nt.links.new, nt.nodes.new
g = yeni("ShaderNodeNewGeometry")


def gurultu(tur, ol, det=4):
    n = yeni(tur)
    n.inputs["Scale"].default_value = ol
    if "Detail" in n.inputs:
        n.inputs["Detail"].default_value = det
    bag(g.outputs["Position"], n.inputs["Vector"])
    return n


v, n1 = gurultu("ShaderNodeTexVoronoi", 13), gurultu("ShaderNodeTexNoise", 5, 8)
r = yeni("ShaderNodeValToRGB")
r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (.075, .036, .016, 1), (.26, .145, .068, 1)
r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .28, .74
mx = yeni("ShaderNodeMix")
mx.data_type, mx.inputs[0].default_value = "RGBA", .55
bag(v.outputs["Color"], mx.inputs[6])
bag(n1.outputs[0], mx.inputs[7])
bag(mx.outputs[2], r.inputs[0])
bag(r.outputs[0], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = .95
bp = yeni("ShaderNodeBump")
bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .5, .03
bag(mx.outputs[2], bp.inputs["Height"])
bag(bp.outputs[0], b.inputs["Normal"])

X = [k.get("yer", [0, 0]) for k in S["kartlar"]]
x0, x1 = min(p[0] for p in X) - 4.2, max(p[0] for p in X) + 4.2
y0, y1 = min(p[1] for p in X) - 3.4, max(p[1] for p in X) + 3.4
cx, cy, EN, BO = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
kutu(EN, BO, .2, m, (cx, cy, -.1))
cer = mat("cerceve", (.055, .028, .014), .45)
for x, y, w, h in ((cx, y0 - .15, EN + .6, .3), (cx, y1 + .15, EN + .6, .3), (x0 - .15, cy, .3, BO), (x1 + .15, cy, .3, BO)):
    kutu(w, h, .5, cer, (x, y, 0), yum=.04)
kutu(EN * 4, BO * 4, .1, mat("duvar", (.035, .042, .050), .9), (cx, cy, -.4))

murekkep = mat("murekkep", (.035, .032, .030), .9)
pim_r = renk(S.get("ip_rengi"), "#a3231c")
pim_m = mat("raptiye", pim_r, .35)
celik = mat("celik", (.6, .6, .6), .25, Metallic=1.0)
K = []
for i, k in enumerate(S["kartlar"]):
    x, y = X[i]
    kok = bos("kart")
    kok.location, kok.rotation_euler.z = (x, y, .02 + .006 * (i % 4)), math.radians(k.get("don", [-3, 2, -1.5, 3.5, 1][i % 5]))
    en = k.get("en", 2.6)
    if k.get("dosya"):
        foto = not k.get("belge")
        alt = .52 if k.get("yazi") and foto else 0
        o, H = kagit(k["dosya"], en, (0, 0, 0), 0, .07, .13 if foto else 0, (1, .985, .93), i + 3, k.get("oran"), alt)
        o.parent = kok
        if k.get("yazi") and foto:
            q = yazi(k["yazi"], min(.27, 1.7 * en / max(4, len(k["yazi"]))), murekkep, ana=kok, kal=.001)
            q.location = (0, -H / 2 - .33, .045)
        ust = H / 2 + (.02 if foto else -.12)
    else:                                                        # daktiloyla yazılmış fiş
        S_ = k["yazi"].split("\n")
        bo = k.get("boy", .27)
        en = k.get("en") or max(1.5, max(len(q) for q in S_) * bo * .56 + .5)
        H = len(S_) * bo * 1.45 + .62
        kutu(en, H, .016, mat("fis", renk(k.get("renk"), "#e9dfc2"), .85), (0, 0, .012), kok)
        for j, q in enumerate(S_):
            y_ = yazi(q, bo, murekkep, ana=kok, kal=.001)
            y_.location = (0, H / 2 - .47 - j * bo * 1.45, .024)
        ust = H / 2 - .13
    pim = bos("pim", kok)
    pim.location = (0, ust, .03)
    koni(.022, .022, .10, celik, (0, 0, 0), pim)
    koni(.085, .065, .10, pim_m, (0, 0, .09), pim)
    koni(.10, .10, .025, pim_m, (0, 0, .19), pim, 24)
    bpy.context.view_layer.update()
    K.append((kok, k.get("t0", -9), pim.matrix_world @ Vector((0, 0, .12)), kok.location.copy(), en, H))

ip_m = mat("ip", pim_r, .9)
IP = []
for q in S.get("ipler", []):
    a, z = K[q["a"]][2], K[q["b"]][2]
    P = []
    for i in range(41):
        u = i / 40
        p = a.lerp(z, u)
        p.y -= .035 * (z - a).length * 4 * u * (1 - u)           # hafif sarkma
        P.append(p)
    o = boru([tuple(p) for p in P], .021, ip_m)
    IP.append((o, q.get("t0", 0), q.get("t1", q.get("t0", 0) + .9)))
DA = []
for q in S.get("daireler", []):                                  # keçeli kalemle elle çizilmiş halka
    k = K[q["kart"]]
    u, v_ = q.get("nokta", [.5, .5])
    r0 = q.get("r", .5)
    P = [((u - .5) * k[4] + r0 * q.get("yatay", 1) * math.cos(a) * (1 + .05 * math.sin(3 * a + 1)), (.5 - v_) * k[5] + r0 * math.sin(a) * (1 + .04 * math.sin(2 * a)), .075) for a in [1.9 + 6.75 * i / 70 for i in range(71)]]
    o = boru(P, .020, mat("kalem", pim_r, .8), k[0])
    o.scale.z = .35
    o.location.z = .045
    DA.append((o, q["t"]))

lamba = isik("SPOT", (0, 0, 9), (0, 0, 0), 1, (1, .80, .56), .28, spot_size=math.radians(S.get("lamba_acisi", 72)), spot_blend=.75)
dolgu = isik("AREA", (cx - 9, cy + 7, 9), (cx, cy, 0), 95 * S.get("dolgu", 1), (.45, .62, 1), 7)
kam = kamera(s, 40, S.get("diyafram", 3.2))
KM = []
for k in S["kamera"]:
    if "kart" in k:
        c = K[k["kart"]]
        u, v_ = k.get("nokta", [.5, .5])
        x, y = c[3].x + (u - .5) * c[4], c[3].y + (.5 - v_) * c[5]
    else:
        x, y = k["yer"]
    KM.append((k["t"], x, y, math.log(k.get("en", 6) / .9), k.get("egim", 14), k.get("yon", 0)))


def ayar(t):
    x, y, l, e, w = ara(t, KM)
    D = math.exp(l)
    x += .02 * math.sin(t * .9) * D / 8
    y += .015 * math.sin(t * 1.3 + 1) * D / 8
    kamera_koy(kam, (x, y, .05), D, e, w)
    lx, ly, ll, _, _ = ara(t - .18, KM)                          # lamba kamerayı az gecikmeyle izler
    h = 5.2 + .32 * math.exp(ll)
    lamba.location = (lx - .28 * h, ly + .42 * h, h)
    lamba.rotation_euler = (Vector((lx, ly, 0)) - lamba.location).to_track_quat("-Z", "Y").to_euler()
    lamba.data.energy = 62 * h * h * S.get("isik", 1)
    for kok, t0, _, yer, _, _ in K:
        q = oran(t, t0, t0 + .38)
        goster(kok, q > 0)
        z = 1 - yumusak(q)
        kok.location = yer + Vector((0, -.5 * z, 1.9 * z))
        kok.rotation_euler.x = .5 * z
    for o, a, z in IP:
        q = oran(t, a, z)
        o.hide_render = q <= 0
        o.data.bevel_factor_end = max(.001, yumusak(q))
    for o, a in DA:
        q = oran(t, a, a + .7)
        o.hide_render = q <= 0
        o.data.bevel_factor_end = max(.001, yumusak(q))


cizdir(s, IS["kareler"], ayar, IS["cikti"])
