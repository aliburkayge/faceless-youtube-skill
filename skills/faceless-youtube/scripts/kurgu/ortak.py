"""Blender yardımcıları (bütün sahne dosyaları kullanır)."""
import json, math, os, random

import bpy
import numpy as np
from mathutils import Matrix, Vector

BURASI = os.path.dirname(os.path.abspath(__file__))
YT = os.path.join(BURASI, "yazitipi")
sinir = lambda x, a=0.0, b=1.0: max(a, min(b, x))
yumusak = lambda x: (lambda q: q * q * q * (q * (6 * q - 15) + 10))(sinir(x))
oran = lambda t, a, b: sinir((t - a) / max(1e-6, b - a))


def zipla(x, k=1.5):
    """Hafif geri yaylanan giriş, 0..1"""
    y = sinir(x) - 1
    return 1 + (k + 1) * y ** 3 + k * y ** 2


def renk(h, varsayilan="#888888"):
    """#rrggbb -> doğrusal RGB"""
    h = (h or varsayilan).lstrip("#")
    if len(h) != 6:
        raise SystemExit(f"renk #rrggbb biçiminde olmalı: {h}")
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))


def kur(ornek, olcek, fps, gorunum="Standard", bak=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences
    aygit = "CPU"
    for tur in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            p.compute_device_type = tur
        except TypeError:
            continue
        p.get_devices()
        if any(d.type == tur for d in p.devices):
            for d in p.devices:
                d.use = d.type == tur
            aygit = tur
            break
    c = s.cycles
    c.device = "CPU" if aygit == "CPU" else "GPU"
    c.samples = ornek
    c.use_adaptive_sampling, c.adaptive_threshold = True, .03
    c.use_denoising, c.denoiser = True, "OPTIX" if aygit == "OPTIX" else "OPENIMAGEDENOISE"
    c.max_bounces, c.transparent_max_bounces, c.sample_clamp_indirect = 4, 24, 4
    r = s.render
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1920, 1080, int(olcek * 100), fps
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 95
    s.view_settings.view_transform = gorunum
    s.view_settings.look = bak or "None"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    print("aygıt:", aygit, flush=True)
    return s


def dunya(s, r, guc):
    b = s.world.node_tree.nodes["Background"]
    b.inputs[0].default_value, b.inputs[1].default_value = (*r, 1), guc


def ekle(ad, veri, m=None, ana=None):
    o = bpy.data.objects.new(ad, veri)
    bpy.context.scene.collection.objects.link(o)
    if m:
        veri.materials.append(m)
    if ana:
        o.parent = ana
    return o


def resim(nt, yol, renkli=True):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(yol, check_existing=True)
    n.image.colorspace_settings.name = "sRGB" if renkli else "Non-Color"
    return n


_mal = {}


def mat(ad, r=(.5, .5, .5), puruz=.6, isima=0.0, **k):
    """Aynı özellikte malzeme bir kez kurulur."""
    im = (ad, r, puruz, isima, tuple(sorted(k.items())))
    if im in _mal:
        return _mal[im]
    m = bpy.data.materials.new(ad)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*r, 1)
    b.inputs["Roughness"].default_value = puruz
    if isima:
        b.inputs["Emission Color"].default_value = (*r, 1)
        b.inputs["Emission Strength"].default_value = isima
    for a, v in k.items():
        b.inputs[a.replace("_", " ")].default_value = v
    _mal[im] = m
    return m


def ag(ad, V, F, m=None, ana=None, puruzsuz=False, uv=None):
    me = bpy.data.meshes.new(ad)
    me.from_pydata([tuple(v) for v in V], [], F)
    if uv:
        l = me.uv_layers.new()
        for i, lp in enumerate(me.loops):
            l.data[i].uv = uv[lp.vertex_index]
    if puruzsuz:
        me.polygons.foreach_set("use_smooth", [True] * len(F))
    return ekle(ad, me, m, ana)


def kagit(dosya, en, yer, don=0, kivrim=.05, kenar=0.0, ton=(1, 1, 1), tohum=1, oranli=None, alt=0.0):
    """Hafif kıvrılmış kâğıt; kenar: beyaz çerçeve payı, alt: fotoğrafın altındaki yazı payı, oranli: kırpılacak en/boy"""
    im = bpy.data.images.load(dosya, check_existing=True)
    w, h_ = im.size
    H = en * h_ / w if not oranli else en / oranli
    N, R = 32, random.Random(tohum)
    a, c = R.uniform(0, 6), R.uniform(0, 6)
    V, F = [], []
    GE, GB = en + 2 * kenar, H + 2 * kenar + alt
    for j in range(N + 1):
        for i in range(N + 1):
            u, v = i / N, j / N
            ko = (max(0, abs(u - .5) * 2 - .62) / .38) ** 2 * (max(0, abs(v - .5) * 2 - .55) / .45) ** 2
            V.append(((u - .5) * GE, (v - .5) * GB - alt / 2, .006 + kivrim * (ko * 1.4 * (1 if (u - .5) * (v - .5) > 0 else .35) + .10 * (math.sin(u * 5 + a) * math.sin(v * 4 + c) + 1))))
    F = [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(N) for i in range(N)]
    kx, ky = 1, 1                                                # kırpma: görüntü bozulmadan doldurur
    if oranli:
        kx, ky = min(1, oranli / (w / h_)), min(1, (w / h_) / oranli)
    uv = [(x / en, y / H) for x, y, _ in V]
    m = bpy.data.materials.new("kagit")
    m.use_nodes = True
    nt = m.node_tree
    b, bag = nt.nodes["Principled BSDF"], nt.links.new
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = .65, .25
    tc, mp = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (kx, ky, 1), (.5, .5, 0)
    bag(tc.outputs["UV"], mp.inputs[0])
    t = resim(nt, dosya)
    bag(mp.outputs[0], t.inputs[0])
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")                   # resmin dışı: beyaz kâğıt
    bag(tc.outputs["UV"], sx.inputs[0])
    son = None
    for e in (0, 1):
        ab, kc = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
        ab.operation, kc.operation = "ABSOLUTE", "LESS_THAN"
        kc.inputs[1].default_value = .5
        bag(sx.outputs[e], ab.inputs[0])
        bag(ab.outputs[0], kc.inputs[0])
        if son is None:
            son = kc.outputs[0]
        else:
            ca = nt.nodes.new("ShaderNodeMath")
            ca.operation = "MULTIPLY"
            bag(son, ca.inputs[0])
            bag(kc.outputs[0], ca.inputs[1])
            son = ca.outputs[0]
    mu, mx = nt.nodes.new("ShaderNodeMix"), nt.nodes.new("ShaderNodeMix")
    mu.data_type = mx.data_type = "RGBA"
    mu.blend_type = "MULTIPLY"
    mu.inputs[0].default_value, mu.inputs[7].default_value = 1, (*ton, 1)
    mx.inputs[6].default_value = (.84, .83, .77, 1)
    bag(t.outputs[0], mu.inputs[6])
    bag(son, mx.inputs[0])
    bag(mu.outputs[2], mx.inputs[7])
    bag(mx.outputs[2], b.inputs["Base Color"])
    o = ag("kagit", V, F, m, puruzsuz=True, uv=uv)
    q = o.modifiers.new("k", "SOLIDIFY")
    q.thickness, q.offset = .01, -1
    o.location, o.rotation_euler.z = yer, math.radians(don)
    return o, H


def bos(ad, ana=None):
    return ekle(ad, None, None, ana)


def kutu(x, y, z, m, yer=(0, 0, 0), ana=None, yum=0.0):
    V = [(a * x / 2, b * y / 2, c * z / 2) for c in (-1, 1) for b in (-1, 1) for a in (-1, 1)]
    o = ag("kutu", V, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], m, ana)
    o.location = yer
    if yum:
        q = o.modifiers.new("b", "BEVEL")
        q.width, q.segments = yum, 2
    return o


def koni(r1, r2, h, m, yer=(0, 0, 0), ana=None, n=16):
    """Taban z=0'da silindir ya da koni."""
    V = [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for q, z in ((r1, 0), (r2, h)) for i in range(n)]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    o = ag("koni", V, F, m, ana)
    o.location = yer
    for p in o.data.polygons:
        p.use_smooth = len(p.vertices) == 4
    return o


def kure(r, m, yer=(0, 0, 0), ana=None, n=20):
    V = [(math.sin(a) * math.cos(b) * r, math.sin(a) * math.sin(b) * r, math.cos(a) * r)
         for a in [math.pi * i / (n // 2) for i in range(n // 2 + 1)] for b in [2 * math.pi * j / n for j in range(n)]]
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(n // 2) for j in range(n)]
    o = ag("kure", V, F, m, ana, True)
    o.location = yer
    return o


def boru(P, r, m, ana=None, kapali=False, coz=3):
    c = bpy.data.curves.new("boru", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = "3D", r, coz, True
    c.bevel_factor_mapping_start = c.bevel_factor_mapping_end = "SPLINE"
    sp = c.splines.new("POLY")
    sp.points.add(len(P) - 1)
    sp.points.foreach_set("co", [x for p in P for x in (*p, 1)])
    sp.use_cyclic_u = kapali
    return ekle("boru", c, m, ana)


def yazi(t, boy, m, tip="SpecialElite-Regular.ttf", ana=None, kal=0.004, aralik=1.0):
    c = bpy.data.curves.new("yazi", "FONT")
    c.body, c.size, c.extrude, c.space_character = t, boy, kal, aralik
    c.font = bpy.data.fonts.load(tip if os.path.isabs(tip) else os.path.join(YT, tip), check_existing=True)
    c.align_x = c.align_y = "CENTER"
    return ekle("yazi", c, m, ana)


def isik(tip, yer, hedef, guc, r=(1, 1, 1), boy=1.0, **k):
    l = bpy.data.lights.new("isik", tip)
    l.energy, l.color = guc, r
    if tip == "AREA":
        l.size = boy
    elif tip == "SUN":
        l.angle = boy
    else:
        l.shadow_soft_size = boy
    for a, v in k.items():
        setattr(l, a, v)
    o = ekle("isik", l)
    o.location = yer
    o.rotation_euler = (Vector(hedef) - Vector(yer)).to_track_quat("-Z", "Y").to_euler()
    return o


def goster(o, v):
    if o.hide_render == (not v):
        return
    o.hide_render = not v
    for c in o.children:
        goster(c, v)


def ara(t, K):
    """K = [(t, a, b, ...)]: ara karelerde aşmayan kübik geçiş."""
    T = [k[0] for k in K]
    if t <= T[0]:
        return list(K[0][1:])
    if t >= T[-1]:
        return list(K[-1][1:])
    i = max(j for j in range(len(T)) if T[j] <= t)
    h = T[i + 1] - T[i]
    x = (t - T[i]) / h
    o = []
    for c in range(1, len(K[0])):
        D = [(K[j + 1][c] - K[j][c]) / (T[j + 1] - T[j]) for j in range(len(T) - 1)]
        e = lambda j: 0.0 if j in (0, len(T) - 1) or D[j - 1] * D[j] <= 0 else 2 * D[j - 1] * D[j] / (D[j - 1] + D[j])
        o.append((2 * x ** 3 - 3 * x * x + 1) * K[i][c] + (x ** 3 - 2 * x * x + x) * h * e(i)
                 + (-2 * x ** 3 + 3 * x * x) * K[i + 1][c] + (x ** 3 - x * x) * h * e(i + 1))
    return o


def kamera(s, mm=40, acik=None):
    c = bpy.data.cameras.new("kamera")
    o = ekle("kamera", c)
    c.lens, c.sensor_width, c.clip_start, c.clip_end = mm, 36, .01, 500
    if acik:
        c.dof.use_dof, c.dof.aperture_fstop = True, acik
    s.camera = o
    o.rotation_mode = "QUATERNION"
    return o


def kamera_koy(o, hedef, D, egim, yon):
    """egim: 0 tam tepeden, 60 yatık. yon: derece."""
    e, w = math.radians(egim), math.radians(yon)
    d = Vector((math.sin(w) * math.sin(e), -math.cos(w) * math.sin(e), math.cos(e)))
    o.location = Vector(hedef) + d * D
    x = Vector((math.cos(w), math.sin(w), 0))
    o.rotation_quaternion = Matrix((x, d.cross(x), d)).transposed().to_quaternion()
    o.data.dof.focus_distance = D


def cizdir(s, kareler, ayar, klasor, noktalar=None):
    """Kareleri çizer; var olan kareyi atlar (yarım kalan iş sürdürülebilir)."""
    from bpy_extras.object_utils import world_to_camera_view as wc
    os.makedirs(klasor, exist_ok=True)
    fps = s.render.fps
    for f in kareler:
        yol = os.path.join(klasor, f"{f:05d}.jpg")
        if os.path.exists(yol):
            continue
        ayar(f / fps)
        bpy.context.view_layer.update()
        if noktalar:
            N = {k: [round(v, 5) for v in wc(s, s.camera, Vector(p))] for k, p in noktalar(f / fps).items()}
            json.dump(N, open(os.path.join(klasor, f"{f:05d}.json"), "w"))
        s.render.filepath = os.path.join(klasor, f"_{os.getpid()}.jpg")
        bpy.ops.render.render(write_still=True)
        os.replace(s.render.filepath, yol)
        print("kare", f, flush=True)
