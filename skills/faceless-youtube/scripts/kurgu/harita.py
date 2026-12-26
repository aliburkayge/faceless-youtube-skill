"""Harita sahnesi (Blender içinde çalışır; stil.py çağırır).
blender -b -P harita.py -- is.json      is.json: {sahne, stil, veri, cikti, kareler, fps, olcek, ornek, denetle}"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *
from mathutils import Quaternion

IS = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
S, STIL, VERI = IS["sahne"], IS["stil"], IS["veri"]
M = json.load(open(os.path.join(VERI, f"meta_{STIL}.json"), encoding="utf-8"))
EN, BOYU, CEVRE, GW, GH = M["en"], M["en"] * 9 / 16, M["cevre"], M["gw"], M["gh"]
KM = M["km"] / EN                                                # 1 birim kaç km
SURE = S["sure"]

AYAR = {  # abartma, gökyüzü rengi, gökyüzü gücü, güneş gücü, güneş rengi, güneş yönü, yazı tipi, görünüm
    "kabartma": dict(ab=1.25, gok=(.62, .74, .9), gg=.55, gun=3.1, gr=(1, .93, .80), gy=(-6, 5, 4.6)),
    "sefer": dict(ab=1.0, gok=(.66, .78, .92), gg=.60, gun=3.0, gr=(1, .95, .84), gy=(-6, 5, 5.0)),
    "cephe": dict(ab=.8, gok=(.62, .74, .9), gg=.55, gun=2.9, gr=(1, .93, .82), gy=(-6, 4, 4.6)),
    "kurmay": dict(ab=.35, gok=(.10, .16, .26), gg=.6, gun=.5, gr=(.6, .75, 1), gy=(-6, 5, 5)),
    "roman": dict(ab=.9, gok=(1, .95, .82), gg=.75, gun=1.6, gr=(1, .97, .88), gy=(-6, 5, 5)),
    "dosya": dict(ab=0, gok=(.75, .82, .8), gg=.20, gun=2.5, gr=(1, .965, .88), gy=(-6, 7, 5.2)),
    "arsiv": dict(ab=.75, gok=(.75, .83, .9), gg=.38, gun=3.2, gr=(1, .95, .86), gy=(-6, 5, 6)),
}[STIL]
OZEL = IS.get("ozel", {})
TARAF = OZEL.get("renkler", {})
DUZ = STIL in ("kurmay",)
YAZI = OZEL.get("yazitipi") or {"kurmay": "Geist-SemiBold.ttf", "arsiv": "Geist-SemiBold.ttf", "dosya": "Geist-SemiBold.ttf"}.get(STIL, "SpecialElite-Regular.ttf")
UYARI = []


def uyar(m):
    if m not in UYARI:
        UYARI.append(m)


def merk(enlem, boylam):
    e = math.radians(max(-84, min(84, enlem)))
    return (boylam + 180) / 360, (1 - math.asinh(math.tan(e)) / math.pi) / 2


def xy(p):
    x, y = merk(*p)
    return (x - M["cx"]) / M["w"] * EN, (M["cy"] - y) / M["w"] * EN


HAM = np.fromfile(os.path.join(VERI, "yukseklik.f32"), np.float32).reshape(GH, GW)
KARA = np.fromfile(os.path.join(VERI, "kara.f32"), np.float32).reshape(GH, GW)
TABAN = 0.0 if DUZ else .05
AYAR["ab"] *= sinir((450 / M["km"]) ** .6, .22, 1)                 # kıta ölçeğinde dağlar diken gibi durmasın
for _ in range(round(sinir((M["km"] - 350) / 450, 0, 3))):         # geniş haritada iğne gibi tepeler sıradağa dönüşür
    for e in (0, 1):
        HAM = (np.roll(HAM, 2, e) + 2 * np.roll(HAM, 1, e) + 3 * HAM + 2 * np.roll(HAM, -1, e) + np.roll(HAM, -2, e)) / 9
Y = HAM * .62 * AYAR["ab"] + TABAN * np.clip((KARA - .15) / .6, 0, 1)


def ornekle(A, x, y):
    u = np.clip((np.asarray(x, float) / (EN * CEVRE) + .5) * GW - .5, 0, GW - 1.01)
    v = np.clip((.5 - np.asarray(y, float) / (BOYU * CEVRE)) * GH - .5, 0, GH - 1.01)
    i, j = u.astype(int), v.astype(int)
    a, b = u - i, v - j
    return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b


def yuk(x, y):
    if STIL == "dosya":
        return np.where(ornekle(KARA, x, y) > .5, .046, .004)
    return ornekle(Y, x, y)


s = kur(IS["ornek"], IS["olcek"], IS["fps"], *(("AgX", "AgX - Medium High Contrast") if STIL == "dosya" else ("Standard",)))
dunya(s, AYAR["gok"], AYAR["gg"])

# ---------------------------------------------------------------- zemin
KANAL = {}                                                       # bölge adı -> renk karışım girişi


def zemin_malzemesi(dosya, deniz=False):
    m = bpy.data.materials.new("zemin_" + dosya)
    m.use_nodes = True
    nt = m.node_tree
    n, b = nt.nodes, nt.nodes["Principled BSDF"]
    bag = nt.links.new
    b.inputs["Roughness"].default_value = .86
    b.inputs["Specular IOR Level"].default_value = .15
    g = n.new("ShaderNodeNewGeometry")
    mp = n.new("ShaderNodeMapping")
    mp.vector_type = "TEXTURE"
    mp.inputs["Location"].default_value = (-EN * CEVRE / 2, -BOYU * CEVRE / 2, 0)
    mp.inputs["Scale"].default_value = (EN * CEVRE, BOYU * CEVRE, 1)
    bag(g.outputs["Position"], mp.inputs[0])
    t = resim(nt, os.path.join(VERI, dosya))
    t.interpolation = "Cubic"
    bag(mp.outputs[0], t.inputs[0])
    son = t.outputs[0]
    if S.get("bolgeler") and STIL != "dosya":
        k = resim(nt, os.path.join(VERI, "bolge.png"), False)
        bag(mp.outputs[0], k.inputs[0])
        sp = n.new("ShaderNodeSeparateColor")
        bag(k.outputs[0], sp.inputs[0])
        for i, bo in enumerate(S["bolgeler"][:3]):
            c = n.new("ShaderNodeMath")
            c.operation = "MULTIPLY"
            c.inputs[1].default_value = 0
            bag(sp.outputs[i], c.inputs[0])
            x = n.new("ShaderNodeMix")
            x.data_type, x.blend_type = "RGBA", "MULTIPLY" if STIL != "kurmay" else "ADD"
            bag(c.outputs[0], x.inputs[0])
            bag(son, x.inputs[6])
            r = renk(bo.get("renk"), "#c8553d")
            x.inputs[7].default_value = (*[v * (1.25 if STIL != "kurmay" else .12) for v in r], 1)
            son = x.outputs[2]
            KANAL[i] = c.inputs[1]
    bag(son, b.inputs["Base Color"])
    if STIL in ("kurmay", "roman"):                              # düz stil: ışıktan az etkilenir
        bag(son, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = .85 if STIL == "kurmay" else .42
        m.cycles.emission_sampling = "NONE"                      # arazi lamba sayılırsa ışık ağacı her karede baştan kurulur (30 kat yavaş)
    if STIL in ("kabartma", "sefer", "cephe"):                   # su: hafif parlak ve dalgalı, kara: ince pürüz
        o = n.new("ShaderNodeSeparateXYZ")
        bag(g.outputs["Position"], o.inputs[0])
        k = n.new("ShaderNodeMapRange")
        k.inputs[2].default_value = .03
        bag(o.outputs[2], k.inputs[0])
        p = n.new("ShaderNodeMapRange")
        p.inputs[3].default_value, p.inputs[4].default_value = .30, .88
        bag(k.outputs[0], p.inputs[0])
        bag(p.outputs[0], b.inputs["Roughness"])
        dalga, kum = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeTexNoise")
        dalga.noise_dimensions = "4D"
        dalga.inputs["Scale"].default_value, dalga.inputs["Detail"].default_value = 9, 4
        kum.inputs["Scale"].default_value, kum.inputs["Detail"].default_value = 26, 6
        for q in (dalga, kum):
            bag(g.outputs["Position"], q.inputs["Vector"])
        x = n.new("ShaderNodeMix")
        bag(k.outputs[0], x.inputs[0])
        bag(dalga.outputs[0], x.inputs[2])
        bag(kum.outputs[0], x.inputs[3])
        bp = n.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .4, .03
        bag(x.outputs[0], bp.inputs["Height"])
        bag(bp.outputs[0], b.inputs["Normal"])
        KANAL["dalga"] = dalga.inputs["W"]
    return m


if STIL != "dosya":
    ny, nx = Y.shape
    gx, gy = np.meshgrid((np.arange(nx) + .5) / nx - .5, .5 - (np.arange(ny) + .5) / ny)
    V = np.stack([gx * EN * CEVRE, gy * BOYU * CEVRE, Y], -1).reshape(-1, 3).astype(np.float32)
    i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
    q = (j * nx + i).ravel()
    F = np.stack([q, q + nx, q + nx + 1, q + 1], -1).astype(np.int32)
    me = bpy.data.meshes.new("zemin")
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 4)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    me.update(calc_edges=True)
    ekle("zemin", me, zemin_malzemesi(f"doku_{STIL}.png"))
    if STIL == "arsiv":                                          # bölge kenarına açık renk kabartma şerit
        U = json.load(open(os.path.join(VERI, "kenar.json"), encoding="utf-8")) if S.get("bolgeler") else []
        KENAR = {}
        for i, bo in enumerate(S.get("bolgeler", [])[:3]):
            KENAR[i] = []
            for r in U[i]:
                r = np.array(r)
                KENAR[i].append(boru([(x, y, z + .008) for (x, y), z in zip(r, yuk(r[:, 0], r[:, 1]))], .012, mat("kenar", (.93, .90, .82), .7), kapali=True, coz=2))

# ---------------------------------------------------------------- dosya stili: kâğıt kesiği ülkeler
KAT = {}
if STIL == "dosya":
    X = EN * CEVRE
    ag("deniz", [(-X, -X, 0), (X, -X, 0), (X, X, 0), (-X, X, 0)], [(0, 1, 2, 3)], zemin_malzemesi("deniz_dosya.png"))
    KREM = (.72, .72, .62)

    def kagit():
        m = zemin_malzemesi("doku_dosya.png")
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        x = nt.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs[0].default_value, x.inputs[7].default_value = 1, (*KREM, 1)
        nt.links.new(b.inputs["Base Color"].links[0].from_socket, x.inputs[6])
        nt.links.new(x.outputs[2], b.inputs["Base Color"])
        return m, x.inputs[7]

    def levha(u, z, kal, m):
        c = bpy.data.curves.new(u["ad"], "CURVE")
        c.dimensions, c.fill_mode, c.extrude, c.bevel_depth, c.bevel_resolution = "2D", "BOTH", kal, .006, 1
        n = 0
        for p in u["alan"]:
            for h in p:
                r = [h[0]]
                for v in h[1:-1]:
                    if math.dist(v, r[-1]) > .008:
                        r.append(v)
                if len(r) > 3:
                    sp = c.splines.new("POLY")
                    sp.points.add(len(r) - 1)
                    sp.use_cyclic_u = True
                    sp.points.foreach_set("co", [x for v in r for x in (*v, 0, 1)])
                    n += 1
        if not n:
            return None
        o = ekle(u["ad"], c, m)
        o.location.z = z
        l = c.copy()
        l.materials.clear()
        l.dimensions, l.extrude, l.fill_mode, l.bevel_depth = "3D", 0, "FULL", .0042
        k = ekle("cizgi", l, mat("sinir", (.03, .03, .03), .9), o)
        k.location.z = kal + .004
        return o

    U = json.load(open(os.path.join(VERI, "ulkeler.json"), encoding="utf-8"))
    ORTAK = kagit()[0]
    ozel = {b["ad"]: i for i, b in enumerate(S.get("bolgeler", []))}
    for u in U:
        if u["duzey"] == 0 and u["ad"] not in ozel:
            levha(u, .017, .017, ORTAK)
    for i, b in enumerate(S.get("bolgeler", [])):
        for u in [u for u in U if u["ad"] in [b["ad"], *b.get("ekle", [])] and u["duzey"] == b.get("duzey", 0)]:
            m, g = kagit()
            KAT.setdefault(i, []).append((levha(u, .017 if u["duzey"] == 0 else -.2, .017 if u["duzey"] == 0 else .035, m), g, u["duzey"]))

# ---------------------------------------------------------------- kamera
KAM = []
for k in S["kamera"]:
    x, y = xy(k["yer"]) if k.get("yer") else (0, 0)
    D = (k["km"] if k.get("km") else M["km"]) / KM / .9          # km = hedefte ekranın gösterdiği genişlik
    KAM.append((k["t"], x, y, math.log(D), k.get("egim", 30), k.get("yon", 0)))
KAM.sort()
cam = kamera(s, 40, .5 if STIL in ("dosya", "arsiv") else None)


def bakis(t):
    x, y, d, e, w = ara(t, KAM)
    return x, y, math.exp(d), e, w


def orta(a, b):
    """Bir aralıktaki ortalama kamera uzaklığı: nesne boyu buna göre seçilir."""
    b = min(b, SURE)
    return math.exp(np.mean([ara(a + (b - a) * q / 6, KAM)[2] for q in range(7)]))


# ---------------------------------------------------------------- yol ve nesneler
def rota(P, deniz, adim=3):
    """Noktalar arasını yalnız denizden (ya da yalnız karadan) bağlar, kıyıdan uzak durur."""
    import heapq
    A = KARA[::adim, ::adim]
    A = 1 - A if deniz else A
    h, w = A.shape
    uy = np.zeros((h, w), np.float32)                            # kıyıya uzaklık (hücre, en çok 8)
    q = A > .55
    for _ in range(8):
        uy += q
        q = q & np.roll(q, 1, 0) & np.roll(q, -1, 0) & np.roll(q, 1, 1) & np.roll(q, -1, 1)
    hc = lambda p: (int(sinir((.5 - p[1] / (BOYU * CEVRE)) * h, 0, h - 1)), int(sinir((p[0] / (EN * CEVRE) + .5) * w, 0, w - 1)))

    def oturt(c):                                                # uygun olmayan nokta en yakın uygun yere
        if uy[c] >= 1:
            return c
        J, I = np.nonzero(uy >= 2)
        if not len(J):
            return c
        k = int(np.argmin((J - c[0]) ** 2 + (I - c[1]) ** 2))
        return int(J[k]), int(I[k])

    Q = [oturt(hc(p)) for p in P]
    H = [Q[0]]
    for a, b in zip(Q, Q[1:]):
        U, G, K, son = {a: 0.0}, {}, [(0.0, a)], False
        while K:
            c0, c = heapq.heappop(K)
            if c == b:
                son = True
                break
            if c0 > U[c] + 1e-9:
                continue
            for dj, di, m in ((0, 1, 1), (1, 0, 1), (0, -1, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
                j, i = c[0] + dj, c[1] + di
                if 0 <= j < h and 0 <= i < w and uy[j, i] >= 1:
                    y = c0 + m * (1 + 6 / uy[j, i] ** 1.5)
                    if y < U.get((j, i), 1e18):
                        U[j, i], G[j, i] = y, c
                        heapq.heappush(K, (y, (j, i)))
        if not son:
            return None
        R = [b]
        while R[-1] != a:
            R.append(G[R[-1]])
        H += R[::-1][1:]
    H = np.array([((i + .5) / w * EN * CEVRE - EN * CEVRE / 2, BOYU * CEVRE / 2 - (j + .5) / h * BOYU * CEVRE) for j, i in H])
    k = min(9, len(H) // 2 * 2 - 1)
    if k > 2:
        H = np.stack([np.convolve(np.pad(H[:, e], k // 2, "edge"), np.ones(k) / k, "valid") for e in (0, 1)], 1)
    return H


class Yol:
    def __init__(z, noktalar, dz=.0, n=500, yay=0.0, ortam=None):
        P = np.array([xy(p) for p in noktalar], float)
        if ortam and np.hypot(*(P[-1] - P[0])) > 1e-6 or ortam and len(P) > 2:
            R = rota(P, ortam == "deniz")
            if R is not None and len(R) > 1:
                P = R
        if len(P) > 2:
            for _ in range(3):                                   # köşe yumuşatma, uçlar sabit
                Q = np.empty((2 * len(P), 2))
                Q[0], Q[-1] = P[0], P[-1]
                Q[1:-1:2], Q[2:-1:2] = P[:-1] * .75 + P[1:] * .25, P[:-1] * .25 + P[1:] * .75
                P = Q
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        t = np.linspace(0, d[-1], n)
        z.xy = np.stack([np.interp(t, d, P[:, k]) for k in (0, 1)], 1)
        h = yuk(z.xy[:, 0], z.xy[:, 1])
        h = np.convolve(np.pad(h, 8, "edge"), np.ones(17) / 17, "valid")
        z.P = np.column_stack([z.xy, h + dz + yay * np.sin(np.linspace(0, math.pi, n))])
        z.boy, z.n = max(d[-1], 1e-6), n

    def __call__(z, q):
        x = sinir(q) * (z.n - 1)
        i = min(int(x), z.n - 2)
        return Vector(z.P[i] * (1 - x + i) + z.P[i + 1] * (x - i))

    def aci(z, q):
        d = z(q + .01) - z(q - .01)
        return math.atan2(d.y, d.x)


def konturla(o, kal):
    """Çizgi roman: nesnenin çevresine siyah mürekkep."""
    if STIL != "roman":
        return
    m = bpy.data.materials.get("murekkep")
    if not m:
        m = bpy.data.materials.new("murekkep")
        m.use_nodes = True
        nt = m.node_tree
        e, t, x, g = [nt.nodes.new(q) for q in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeNewGeometry")]
        e.inputs[0].default_value = (.012, .010, .010, 1)
        nt.links.new(g.outputs["Backfacing"], x.inputs[0])
        nt.links.new(e.outputs[0], x.inputs[1])
        nt.links.new(t.outputs[0], x.inputs[2])
        nt.links.new(x.outputs[0], nt.nodes["Material Output"].inputs[0])
    for q in [o, *o.children_recursive]:
        if q.type == "MESH" and q.data.materials:
            q.data.materials.append(m)
            f = q.modifiers.new("kontur", "SOLIDIFY")
            f.thickness, f.offset, f.use_flip_normals, f.material_offset, f.use_rim = kal, 1, True, len(q.data.materials) - 1, False


def boya(ad, r, puruz=.6):
    return mat(ad, r, puruz, .35 if STIL == "roman" else 0)


def bayrak(ana, b, x=0, y=0, h=.62):
    """Direkte dalgalı kumaş. b: '#renk' ya da resim yolu"""
    boru([(x, y, 0), (x, y, h)], .012, boya("direk", (.45, .30, .10), .5), ana)
    n, w, k = 14, .40, .25
    V = [(x + w * i / n, y + .030 * math.sin(i / n * 7) * (i / n) ** .6, h - k * (1 - j)) for j in (0, 1) for i in range(n + 1)]
    F = [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)]
    uv = [(i / n, j) for j in (0, 1) for i in range(n + 1)]
    if b and not b.startswith("#"):
        m = bpy.data.materials.new("bayrak")
        m.use_nodes = True
        q = m.node_tree.nodes["Principled BSDF"]
        m.node_tree.links.new(resim(m.node_tree, b).outputs[0], q.inputs["Base Color"])
        q.inputs["Roughness"].default_value = .8
    else:
        m = boya("bayrak", renk(b, "#b3261e"), .8)
    o = ag("bayrak", V, F, m, ana, True, uv)
    o.modifiers.new("kal", "SOLIDIFY").thickness = .008


def sembol(tip, r, ana):
    """Kurmay haritası: düz, ışıyan birlik işareti."""
    m = mat("isaret", r, .8, 1.6)
    c = lambda P, k=False: boru([(x, y, .16) for x, y in P], .016, m, ana, k, 2)
    if tip in ("gemi", "yelkenli"):
        ag("altigen", [(.17 * math.cos(math.pi * i / 3), .17 * math.sin(math.pi * i / 3), .16) for i in range(6)], [tuple(range(6))], m, ana)
        return
    if tip == "ucak":
        c([(-.18, -.15), (.22, 0), (-.18, .15)], True)
        return
    c([(-.24, -.16), (.24, -.16), (.24, .16), (-.24, .16)], True)
    if tip == "tank":
        c([(.15 * math.cos(a), .085 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], True)
    else:
        c([(-.24, -.16), (.24, .16)])
        c([(-.24, .16), (.24, -.16)])


def govde(L, B, D, m, ana, n=16):
    """Gemi gövdesi: L boy, B en, D derinlik; burun +x"""
    V, F = [], []
    for i in range(n + 1):
        u = i / n
        w = B / 2 * (1 - max(0, u - .55) ** 2 / .2025) ** .75 * (1 if u > .12 else .78 + .22 * u / .12)
        zu = D * (1 + .35 * max(0, u - .6) / .4)
        V += [(L * (u - .5), -w, zu), (L * (u - .5), -w * .72, 0), (L * (u - .5), w * .72, 0), (L * (u - .5), w, zu), (L * (u - .5), 0, zu * .86)]
    for i in range(n):
        a, b = i * 5, i * 5 + 5
        F += [(a + k, a + k + 1, b + k + 1, b + k) for k in range(3)] + [(a, b, b + 4, a + 4), (a + 4, b + 4, b + 3, a + 3)]
    F.append((0, 4, 3, 2, 1))
    o = ag("govde", V, F, m, ana)
    return o


def model(tip, r, by, dosya, ana):
    """Bir birim: yaklaşık 1 x .6 taban, yüzü +x yönünde."""
    if STIL == "kurmay":
        return sembol(tip, r, ana)
    if tip == "model":                                           # kullanıcının .glb modeli
        once = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=dosya)
        yeni = [o for o in bpy.data.objects if o not in once]
        g = bos("glb", ana)
        for o in yeni:
            if o.parent is None:
                o.parent = g
        bpy.context.view_layer.update()
        K = np.array([o.matrix_world @ Vector(c) for o in yeni if o.type == "MESH" for c in o.bound_box])
        a, b = K.min(0), K.max(0)
        k = 1.15 / max(b[0] - a[0], b[1] - a[1])
        g.scale = (k,) * 3
        d = 0 if b[0] - a[0] >= b[1] - a[1] else -math.pi / 2
        g.rotation_euler.z = d
        c_ = Matrix.Rotation(d, 3, "Z") @ Vector((-(a[0] + b[0]) / 2 * k, -(a[1] + b[1]) / 2 * k, 0))
        g.location = (c_.x, c_.y, -a[2] * k)
        return
    if tip == "kesik":                                           # saydam PNG çizim, kâğıt kesik gibi ayakta
        im = bpy.data.images.load(dosya, check_existing=True)
        h = 1.25
        w = h * im.size[0] / im.size[1]
        for i in range(5):
            m = bpy.data.materials.new("kesik")
            m.use_nodes = True
            nt = m.node_tree
            q = nt.nodes["Principled BSDF"]
            t = resim(nt, dosya)
            nt.links.new(t.outputs[1], q.inputs["Alpha"])
            if i == 0:
                nt.links.new(t.outputs[0], q.inputs["Base Color"])
                nt.links.new(t.outputs[0], q.inputs["Emission Color"])
                q.inputs["Emission Strength"].default_value = .2
            else:
                q.inputs["Base Color"].default_value = (.02, .02, .03, 1)
            ag("kesik", [(-w / 2, i * .012, 0), (w / 2, i * .012, 0), (w / 2, i * .012, h), (-w / 2, i * .012, h)], [(0, 1, 2, 3)], m, ana, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        ana["dik"] = 1
        return
    koyu = tuple(v * .45 for v in r)
    if tip == "ordu":
        kutu(.74, .46, .10, boya("taban", r, .5), (0, 0, .05), ana, .025)
        for i in range(6):
            x, y = -.24 + .24 * (i % 3), -.11 + .22 * (i // 3)
            koni(.062, .040, .17, boya("asker", koyu, .7), (x, y, .10), ana)
            kure(.050, boya("bas", (.80, .72, .58), .7), (x, y, .305), ana, 14)
        if by is not False:
            bayrak(ana, by or "#%02x%02x%02x" % tuple(int(255 * v ** .4545) for v in r), -.36, 0, .98)
    elif tip == "tank":
        g = boya("zirh", tuple(.55 * v + .45 * w for v, w in zip(r, (.12, .13, .08))), .55)
        for y in (-.19, .19):
            kutu(.74, .13, .15, boya("palet", (.03, .03, .03), .8), (0, y, .085), ana, .06)
        kutu(.70, .30, .14, g, (0, 0, .19), ana, .03)
        kutu(.32, .27, .12, g, (-.04, 0, .31), ana, .04)
        boru([(.10, 0, .32), (.52, 0, .35)], .022, g, ana)
        if by:
            bayrak(ana, by, -.30, 0, .85)
    elif tip == "ucak":
        g = boya("ucak", tuple(.4 * v + .6 * w for v, w in zip(r, (.45, .47, .48))), .35)
        o = kure(.5, g, (0, 0, 0), ana)
        o.scale = (1.0, .14, .15)
        ag("kanat", [(.12, 0, 0), (-.06, .62, .03), (-.20, .62, .03), (-.16, 0, 0), (-.20, -.62, .03), (-.06, -.62, .03)], [(0, 1, 2, 3), (0, 3, 4, 5)], g, ana).modifiers.new("k", "SOLIDIFY").thickness = .03
        ag("kuyruk", [(-.36, 0, 0), (-.46, .22, 0), (-.54, .22, 0), (-.50, 0, 0), (-.54, -.22, 0), (-.46, -.22, 0), (-.36, 0, .02), (-.52, 0, .22), (-.56, 0, .22), (-.50, 0, 0)], [(0, 1, 2, 3), (0, 3, 4, 5), (6, 7, 8, 9)], g, ana).modifiers.new("k", "SOLIDIFY").thickness = .025
    elif tip == "yelkenli":
        ah = boya("ahsap", (.23, .11, .045), .6)
        govde(1.0, .27, .17, ah, ana)
        kutu(.20, .20, .12, ah, (-.38, 0, .19), ana, .01)
        for x, h in ((.16, .78), (-.12, .88), (-.36, .60)):
            boru([(x, 0, .1), (x, 0, h)], .012, ah, ana)
            for k in (.42, .74):
                w, b = .24 * (1.15 - k * .5) * h, h * .26
                V = [(x + .02 + .075 * math.sin(math.pi * (j + .5) / 7) * 1, w * (i / 6 - .5) * 2, h * k + b * (j / 6 - .5)) for j in range(7) for i in range(7)]
                ag("yelken", V, [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(6) for i in range(6)], mat("yelken", (.90, .85, .72), .9, .30), ana, True).modifiers.new("k", "SOLIDIFY").thickness = .008
        f = bos("f", ana)
        f.location, f.scale = (-.12, 0, .84), (.45,) * 3
        bayrak(f, by or "#%02x%02x%02x" % tuple(int(255 * v ** .4545) for v in r), 0, 0, .30)
    elif tip == "gemi":
        g = boya("celik", tuple(.25 * v + .75 * w for v, w in zip(r, (.30, .33, .36))), .45)
        govde(1.1, .20, .12, g, ana)
        kutu(.34, .13, .10, g, (-.04, 0, .16), ana, .01)
        kutu(.16, .10, .10, g, (.03, 0, .25), ana, .01)
        for x in (-.05, -.16):
            koni(.035, .030, .14, boya("baca", koyu, .6), (x, 0, .20), ana)
        for x in (.28, -.33):
            koni(.055, .05, .05, g, (x, 0, .11), ana)
            for y in (-.018, .018):
                boru([(x, y, .145), (x + (.16 if x > 0 else -.16), y, .16)], .009, g, ana)
        if by:
            f = bos("f", ana)
            f.location, f.scale = (-.50, 0, .1), (.5,) * 3
            bayrak(f, by, 0, 0, .5)
    else:
        raise SystemExit(f"bilinmeyen birlik tipi: {tip} (ordu, tank, gemi, yelkenli, ucak, model, kesik)")


ROTA = {}
BIRLIK = []
for b in S.get("birlikler", []):
    tip = b.get("tip", "ordu")
    t0, t1 = b.get("t0", 0), b.get("t1", SURE)
    son = b.get("bitis", SURE + 9)
    yol = b["yol"] if "yol" in b else [b["yer"], b["yer"]]
    D = orta(t0, son)
    k = .062 * D * b.get("boy", 1)
    ortam = None if b.get("duz") or b.get("denizde") or b.get("karada") else {"gemi": "deniz", "yelkenli": "deniz", "ordu": "kara", "tank": "kara"}.get(tip)
    if tip in ("gemi", "yelkenli"):
        k *= 1.3
    y = Yol(yol)
    if ortam and np.mean(ornekle(KARA, y.xy[:, 0], y.xy[:, 1]) > .5) != (ortam == "kara"):
        ROTA[str(b.get("yol"))] = ortam
        y = Yol(yol, ortam=ortam)                                # düz çizgi yanlış yüzeye giriyor: yol kendisi bulunur
    suda = float(np.mean(ornekle(KARA, y.xy[:, 0], y.xy[:, 1]) < .5))
    ad = b.get("ad") or tip
    if tip in ("gemi", "yelkenli") and suda < .97 and not b.get("karada"):
        i = int(np.argmax(ornekle(KARA, y.xy[:, 0], y.xy[:, 1]) >= .5))
        uyar(f"{ad}: gemi yolunun %{100 * (1 - suda):.0f}'i karada (yolun %{100 * i / y.n:.0f}. noktasında başlıyor); noktaları denize taşı")
    if tip in ("ordu", "tank") and suda > .03 and not b.get("denizde"):
        i = int(np.argmax(ornekle(KARA, y.xy[:, 0], y.xy[:, 1]) < .5))
        uyar(f"{ad}: kara birliğinin yolunun %{100 * suda:.0f}'i denizde (yolun %{100 * i / y.n:.0f}. noktasında başlıyor); noktaları karaya taşı ya da \"denizde\": true yaz")
    n = b.get("sayi", 1)
    sut = 2 if n > 3 and y.boy > .05 else 1
    aralik = (.95 if tip == "ordu" else 1.15) * k
    for i in range(n):
        g = bos("birlik")
        model(tip, renk(b.get("renk"), TARAF.get("taraf1", "#a3281e")), b.get("bayrak"), b.get("dosya"), g)
        konturla(g, .013 if tip == "yelkenli" else .022)
        BIRLIK.append((g, y, k, t0, t1, son, (i // sut) * aralik, (i % sut - (sut - 1) / 2) * .72 * k, tip, i))

OK = []
for r in S.get("yollar", []):
    t0, t1 = r.get("t0", 0), r.get("t1", min(SURE, r.get("t0", 0) + 2))
    D = orta(t0, r.get("bitis", SURE))
    kal = (.0026 if STIL != "kurmay" else .0021) * D * r.get("kalinlik", 1)
    yay = .06 * D if r.get("havada", STIL == "dosya" and len(r["noktalar"]) == 2 and not r.get("ortam")) else 0
    y = Yol(r["noktalar"], kal * 1.2, yay=yay, ortam=r.get("ortam") or ROTA.get(str(r["noktalar"])))   # birlikle aynı noktalar: çizgi birliğin gerçek yolunu izler
    m = mat("yol", renk(r.get("renk"), TARAF.get("vurgu", "#d8341f")), .92, {"kurmay": 1.5, "dosya": .35, "roman": .5}.get(STIL, .12), Specular_IOR_Level=.1)
    P = []
    if r.get("kesik"):
        a = 5.5 * kal
        nn = max(2, int(y.boy / (2 * a)))
        for i in range(nn):
            u, v = (i + .0) / nn, (i + .55) / nn
            P.append((boru([tuple(y(u + (v - u) * j / 5)) for j in range(6)], kal, m), v))
    else:
        P.append((boru([tuple(p) for p in y.P[::3]] + [tuple(y.P[-1])], kal, m), None))
    uc = None
    if r.get("ok"):
        uc = koni(kal * 4.2, 0.0001, kal * 9, m, n=3 if STIL == "kurmay" else 20)
        uc.rotation_mode = "QUATERNION"
    for o, _ in P:
        konturla(o, kal * .5)
    OK.append((P, uc, y, t0, t1, r.get("bitis", SURE + 9), kal))

HAT = []
for h in S.get("hatlar", []):
    D = orta(h["durum"][0]["t"], SURE)
    m = mat("cephe", renk(h.get("renk"), "#fff0cf" if STIL in ("arsiv", "dosya") else "#c8281c"), .92, 1.6 if STIL == "kurmay" else .15, Specular_IOR_Level=.1)
    ds = []
    for d in sorted(h["durum"], key=lambda q: q["t"]):
        ds.append((d["t"], Yol(d["noktalar"], n=160).xy))
    o = boru([(0, 0, 0)] * 160, .0027 * D * h.get("kalinlik", 1), m, coz=3)
    HAT.append((o, ds))

for su in S.get("surlar", []):
    y = Yol(su, n=400)
    D = orta(0, SURE)
    m = boya("tas", (.74, .70, .60), .85) if STIL != "kurmay" else mat("sur", (.45, .85, 1.0), .6, 1.6)
    if STIL == "kurmay":
        boru([tuple(p + np.array([0, 0, .01])) for p in y.P[::4]], .005 * D, m)
        continue
    nk = max(4, int(y.boy / (.035 * D)))
    for i in range(nk + 1):
        p = y(i / nk)
        o = koni(.0065 * D, .0065 * D, .030 * D, m, p - Vector((0, 0, .02)), n=12)
        konturla(o, .0012 * D)
        if i < nk:
            q = y((i + 1) / nk)
            w = kutu((q - p).length, .006 * D, .020 * D, m, (p + q) / 2 + Vector((0, 0, .008 * D)))
            w.rotation_euler.z = math.atan2(q.y - p.y, q.x - p.x)
            konturla(w, .0012 * D)

# ---------------------------------------------------------------- etiketler
ETIKET, UCNOKTA = [], []
KART = STIL in ("kabartma", "sefer", "cephe", "roman")
for e in S.get("etiketler", []):
    x, y = xy(e["yer"])
    z = float(yuk(x, y))
    tur = e.get("tur", "sehir")
    t0, t1 = e.get("t0", 0), e.get("t1", SURE + 9)
    if tur in ("deniz", "ulke"):                                 # zemine yatık yazı
        D = orta(t0, t1)
        acik = STIL in ("kurmay", "arsiv") or (tur == "deniz" and STIL != "roman")
        c = (.80, .90, .96) if acik else (.05, .05, .045)
        if tur == "deniz" and STIL in ("dosya",):
            c = (.17, .18, .175)
        boy = .040 * D * e.get("boy", 1)
        g = bos("yatik")
        o = yazi(e["yazi"], boy, mat("yatik", c, .9, .3 if acik and STIL != "dosya" else 0), YAZI, g, .001, 1.35)
        o.visible_shadow = False
        bpy.context.view_layer.update()
        w = o.dimensions.x / 2
        q = np.linspace(-w, w, 15)
        w_ = ara((t0 + min(t1, SURE)) / 2, KAM)[4]
        a = math.radians(w_ + e.get("don", 0))
        zz = float(np.max(yuk(x + q * math.cos(a), y + q * math.sin(a)))) + .012
        g.location, g.rotation_euler.z = (x, y, zz), a
        if tur == "deniz":
            on = ornekle(KARA, x + q * math.cos(a), y + q * math.sin(a)) > .5
            if on.mean() > .08:
                uyar(f"deniz adı '{e['yazi']}' %{100 * on.mean():.0f} oranında karanın üstünde; yerini açığa al ya da \"boy\" küçült")
        ETIKET.append((g, None, t0, t1, "yatik", Vector((x, y, zz)), e["yazi"], w * 2, boy))
        continue
    if KART:
        g = bos("etiket")
        taraf = tur == "taraf"
        zem = renk(e.get("renk"), "#a3281e") if taraf else ((1, .78, .16) if STIL == "roman" else (.86, .80, .66))
        yz = (.95, .92, .84) if taraf else (.02, .018, .015)
        g2 = bos("yuz", g)
        o = yazi(e["yazi"], .26, mat("kartyazi", yz, .8, .25 if taraf else 0), YAZI, g2, .002)
        bpy.context.view_layer.update()
        w = o.dimensions.x + .24
        o.location.z = .022
        o.location.y = -.012
        kutu(w, .40, .03, mat("kart", zem, .8, .22), (0, 0, 0), g2, .008)
        if STIL == "roman":
            kutu(w + .05, .45, .025, mat("kartkenar", (.012, .010, .010), .9), (0, 0, -.008), g2)
        di = koni(.018, .018, .62, boya("cubuk", (.35, .22, .10), .7), (0, 0, -.03), g, 10)
        g["cubuk"] = di.name
        for q in g2.children:
            q.visible_shadow = False
        ETIKET.append((g, g2, t0, t1, "kart", Vector((x, y, z)), e["yazi"], w, .40))
    else:                                                        # yazıyı stil.py basar, burada yalnız iğne/nokta
        g = bos("nokta")
        if STIL == "dosya":
            kure(.105, mat("igne", (.55, .03, .015), .18, Coat_Weight=.6), (0, 0, .50), g)
            koni(.014, .014, .46, mat("metal", (.7, .7, .7), .25, Metallic=1.0), (0, 0, -.02), g, 10)
        elif STIL == "arsiv":
            kure(.062, mat("pim", (1, .72, .42), .4, .8), (0, 0, .05), g)
            boru([(.13 * math.cos(a), .13 * math.sin(a), .02) for a in np.linspace(0, 2 * math.pi, 33)[:-1]], .013, mat("halka", (.97, .95, .9), .5, .9), g, True)
        else:
            kure(.045, mat("nokta", (.65, .9, 1), .5, 2.0), (0, 0, .02), g)
        ETIKET.append((g, None, t0, t1, "igne", Vector((x, y, z)), e["yazi"], 0, 0))

OLAY = []
for i, o in enumerate(S.get("olaylar", [])):
    x, y = xy(o["yer"])
    z = float(yuk(x, y))
    t = o["t"]
    D = orta(t, t + 2)
    if o["tip"] == "halka":
        R = (o["km"] / KM / 2) if o.get("km") else .06 * D
        th = np.linspace(0, 2 * math.pi, 65)[:-1]
        P = [(x + R * math.cos(a), y + R * math.sin(a), float(yuk(x + R * math.cos(a), y + R * math.sin(a))) + .02) for a in th]
        if ornekle(KARA, x, y) < .5 and ornekle(KARA, np.array([q[0] for q in P]), np.array([q[1] for q in P])).mean() > .12:
            uyar(f"denizdeki halka karaya taşıyor ({o['t']}. sn); \"km\" küçült ya da yerini açığa al")
        OLAY.append(("halka", boru(P, .0022 * D, mat("halka2", renk(o.get("renk"), "#e0301e"), .92, 1.5 if STIL == "kurmay" else .3, Specular_IOR_Level=.1), None, True), t, o.get("bitis", SURE + 9)))
    elif o["tip"] == "duman" and STIL != "kurmay":
        # kameraya bakan yumuşak duman lekeleri; leke resmi gürültüden bir kez üretilir
        if "duman0" not in bpy.data.materials:
            for v in range(3):
                n = 128
                R = np.random.default_rng(40 + v)
                f = np.zeros((n, n))
                for o_, g_ in ((4, 1.0), (8, .6), (16, .35), (32, .2)):
                    q = R.random((o_ + 1, o_ + 1))
                    u = np.linspace(0, o_, n, endpoint=False)
                    i_, a_ = u.astype(int), u % 1
                    a_ = a_ * a_ * (3 - 2 * a_)
                    X_ = q[:, i_] * (1 - a_) + q[:, i_ + 1] * a_
                    f += g_ * (X_[i_] * (1 - a_[:, None]) + X_[i_ + 1] * a_[:, None])
                f = (f - f.min()) / (f.max() - f.min())
                yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
                al = np.clip((1 - np.hypot(xx, yy)) * 1.5 + (f - .55) * 1.1, 0, 1) * np.clip((1 - np.hypot(xx, yy)) * 5, 0, 1)
                to = np.clip(.62 + .30 * f + .16 * yy, 0, 1)
                im = bpy.data.images.new(f"duman{v}", n, n, alpha=True)
                im.pixels.foreach_set(np.stack([to, to * .985, to * .95, al ** 1.2], -1).astype(np.float32).ravel())
                im.pack()
                m = bpy.data.materials.new(f"duman{v}")
                m.use_nodes = True
                nt = m.node_tree
                t_, e_, x_, c_, inf = [nt.nodes.new(q) for q in ("ShaderNodeTexImage", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeMath", "ShaderNodeObjectInfo")]
                t_.image, c_.operation = im, "MULTIPLY"
                sy = nt.nodes.new("ShaderNodeBsdfTransparent")
                for p_, q_ in ((t_.outputs[0], e_.inputs[0]), (t_.outputs[1], c_.inputs[0]), (inf.outputs["Alpha"], c_.inputs[1]), (c_.outputs[0], x_.inputs[0]), (sy.outputs[0], x_.inputs[1]), (e_.outputs[0], x_.inputs[2]), (x_.outputs[0], nt.nodes["Material Output"].inputs[0])):
                    nt.links.new(p_, q_)
        r = np.random.default_rng(i)
        K = []
        for j in range(22):
            q = ag("duman", [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], bpy.data.materials[f"duman{j % 3}"], uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
            q.visible_shadow = q.visible_diffuse = False
            q.rotation_mode = "QUATERNION"
            K.append((q, r.normal(0, .55), r.normal(0, .55), abs(r.normal(0, .7)), r.uniform(.7, 1.6), r.uniform(0, 6.28)))
        OLAY.append(("duman", K, t, Vector((x, y, z)), .013 * D * o.get("boy", 1)))

# ---------------------------------------------------------------- ışık
gun = isik("SUN", AYAR["gy"], (0, 0, 0), AYAR["gun"], AYAR["gr"], .03)
dol = isik("AREA", (0, 0, 9), (0, 0, 0), 170 if STIL in ("dosya", "arsiv") else 60, (.82, .90, 1), 8)
ISIK = {"gunes": (AYAR["gun"], *AYAR["gr"], AYAR["gg"], *AYAR["gok"]),
        "gece": (AYAR["gun"] * .22, .55, .70, 1.0, AYAR["gg"] * .45, .22, .34, .70),
        "safak": (AYAR["gun"] * .85, 1, .66, .38, AYAR["gg"] * .8, .72, .66, .80)}
IK = [(q["t"], *ISIK[q["tip"]]) for q in S.get("isik", [])] or [(0, *ISIK["gunes"])]


def giris(t, a, b):
    """Görünürlük: a'da yaylanarak gelir, b'den önce söner."""
    return max(0.0001, zipla((t - a) / .45) * (1 - yumusak((t - b + .3) / .3))) if a <= t < b else 0.0001


def ayar(t):
    x, y, D, e, w = bakis(t)
    z = float(yuk(x, y)) if STIL != "dosya" else .05
    kamera_koy(cam, (x, y, z * .6), D, e, w)
    dol.location = (x + 1.5, y + 2, 8)
    g = ara(t, IK)
    gun.data.energy, gun.data.color = g[0], g[1:4]
    dunya(s, g[5:8], g[4])
    if "dalga" in KANAL:
        KANAL["dalga"].default_value = t * .35
    for i, b in enumerate(S.get("bolgeler", [])):
        q = yumusak((t - b.get("t0", 0)) / .8) if b.get("t0", 0) > 0 else 1
        if STIL == "dosya":
            for o, c, duz in KAT.get(i, []):
                if o:
                    c.default_value = (*[a + (h - a) * q for a, h in zip(KREM, renk(b.get("renk"), "#a3281e"))], 1)
                    if duz or b.get("yuksel"):
                        o.location.z = .02 + .24 * q if q > 0 else (-.2 if duz else .017)
        elif i in KANAL:
            KANAL[i].default_value = q * {"kabartma": .42, "sefer": .42, "cephe": .42, "roman": .5, "kurmay": .8}.get(STIL, .92)
            if STIL == "arsiv":
                for o in KENAR[i]:
                    goster(o, q > .02)
                    o.data.bevel_factor_end = max(.001, q)
    for g_, yl, k, t0, t1, son, geri, yan, tip, i in BIRLIK:
        v = t0 <= t < son
        goster(g_, v)
        if not v:
            continue
        u = oran(t, t0, t1)
        u = u * .35 + yumusak(u) * .65
        tam = yl.boy + 0.0
        sira = max(0, tam * u - geri) if tam > .05 else 0
        q = sira / tam
        gir = zipla((t - t0 - .06 * i) / .4) if tam <= .05 or geri == 0 else sinir((tam * u - geri) / (.6 * k) + (1 if t0 <= 0 and tam <= .05 else 0))
        p, a = yl(q), yl.aci(q) if tam > .05 else math.radians(w)
        if tam <= .05:                                           # duran birlik: ızgara düzeni
            p = p + Vector(((i % 3 - 1) * k * 1.0, -(i // 3) * k * .8, 0)) if i or len([1 for h in BIRLIK if h[1] is yl]) > 1 else p
            p.z = float(yuk(p.x, p.y))
        else:
            p = p + Vector((-math.sin(a) * yan, math.cos(a) * yan, 0))
        oyn = .0
        if tip in ("gemi", "yelkenli") and STIL != "kurmay":
            oyn = .03 * math.sin(t * 1.7 + i)
            p.z = max(0.0, p.z - .01)
        if tip == "ucak" and STIL != "kurmay":
            p.z += .9 * k
        g_.location = p
        if g_.get("dik") or STIL == "kurmay":                    # kesik ve işaretler kameraya döner
            g_.rotation_euler = (0, 0, math.radians(w))
        else:
            g_.rotation_euler = (oyn, 0, a)
        g_.scale = (max(.0001, k * gir),) * 3
    for P, uc, yl, t0, t1, son, kal in OK:
        q = yumusak(oran(t, t0, t1)) if t >= t0 else 0
        v = 0 < q and t < son
        for o, u in P:
            goster(o, v and (u is None or q >= u))
            if u is None:
                o.data.bevel_factor_end = max(.001, q)
        if uc:
            goster(uc, v)
            if v:
                d = (yl(q + .004) - yl(q - .012)).normalized()
                uc.location, uc.rotation_quaternion = yl(q) - d * kal * 1, d.to_track_quat("Z", "Y")
    for o, ds in HAT:
        i = max([j for j, d in enumerate(ds) if d[0] <= t] or [0])
        goster(o, t >= ds[0][0])
        P = ds[i][1]
        if i + 1 < len(ds):                                      # yeni duruma son 1,2 saniyede geçer
            q = yumusak(1 - (ds[i + 1][0] - t) / 1.2)
            P = P * (1 - q) + ds[i + 1][1] * q
        h = yuk(P[:, 0], P[:, 1]) + .02
        o.data.splines[0].points.foreach_set("co", np.column_stack([P, h, np.ones(len(P))]).ravel())
        o.data.update_tag()
    for no, (g_, yz, t0, t1, tur, p, m, wi, he) in enumerate(ETIKET):
        q = giris(t, t0, t1)
        goster(g_, q > .001)
        if tur == "yatik":
            g_.scale = (1, 1, 1)
            continue
        u = (cam.location - p).length
        if tur == "kart":
            k = .105 * u * q
            cb, kld = bpy.data.objects[g_["cubuk"]], S["etiketler"][no].get("kaldir", 1)
            g_.location, g_.scale = p, (k,) * 3
            yz.location = (0, 0, .70 * kld)
            cb.scale.z = kld
            yz.rotation_mode = "QUATERNION"
            yz.rotation_quaternion = cam.rotation_quaternion
        else:
            g_.location, g_.scale = p, (.085 * u * q,) * 3
    for o in OLAY:
        if o[0] == "halka":
            q = yumusak((t - o[2]) / .6)
            goster(o[1], q > 0 and t < o[3])
            o[1].data.bevel_factor_end = max(.001, q)
        else:
            d = t - o[2]
            for q, a, b, c, r, don in o[1]:
                v = 0 < d < 2.4
                goster(q, v)
                if v:
                    y_ = 1 - (1 - sinir(d / 1.1)) ** 3
                    q.location = o[3] + Vector((a, b, c + d * .7)) * o[4] * (1.2 + 2.2 * y_)
                    q.scale = (o[4] * r * (.6 + 1.6 * y_),) * 3
                    q.rotation_quaternion = cam.rotation_quaternion @ Quaternion((0, 0, 1), don + d * .12 * (1 if don > 3 else -1))
                    q.color = (1, 1, 1, .8 * (1 - sinir((d - .3) / 2.1)) ** 1.3)


def noktalar(t):
    N = {}
    for i, e in enumerate(ETIKET):
        if e[4] == "igne" and e[2] <= t < e[3]:
            N[str(i)] = e[5] + Vector((0, 0, (cam.location - e[5]).length * (.046 if STIL == "dosya" else .012)))
    return N


# ---------------------------------------------------------------- denetim: çizmeden önce hataları bulur
def denetle():
    from bpy_extras.object_utils import world_to_camera_view as wc
    gorundu = {i: [0, 0, []] for i in range(len(ETIKET))}
    cak, ortu = {}, {}
    for t in np.arange(0, SURE, .5):
        ayar(t)
        bpy.context.view_layer.update()
        K = []
        for i, e in enumerate(ETIKET):
            u = (cam.location - e[5]).length
            kld = S["etiketler"][i].get("kaldir", 1)
            ust = Vector((0, 0, .70 * kld * .105 * u)) if e[4] == "kart" else Vector((0, 0, 0))
            p = wc(s, cam, e[5] + ust)
            g_ = (e[7] * .105 if e[4] == "kart" else e[7] / u if e[4] == "yatik" else .019 * len(e[6])) / .9
            h_ = (e[8] * .105 if e[4] == "kart" else e[8] / u if e[4] == "yatik" else .045) / .9 * 16 / 9
            y_ = p.y + (.05 * kld if e[4] == "igne" else 0)
            tam = p.x - g_ / 2 > .01 and p.x + g_ / 2 < .99 and .02 < y_ < .97
            if tam:
                gorundu[i][2].append(float(t))
            if e[2] + .5 <= t < e[3] - .3:
                gorundu[i][0] += 1
                gorundu[i][1] += tam
            if 0 < p.x < 1 and 0 < y_ < 1 and e[2] + .5 <= t < e[3] - .3:
                K.append((i, p.x, y_, g_, h_))
                if any(y["t0"] <= t <= y["t1"] for y in S.get("yazilar", [])) and p.x - g_ / 2 < .36 and y_ < .24:
                    ortu.setdefault(i, []).append(t)
        for a in range(len(K)):
            for b in range(a):
                if abs(K[a][1] - K[b][1]) < (K[a][3] + K[b][3]) / 2 and abs(K[a][2] - K[b][2]) < (K[a][4] + K[b][4]) / 2:
                    cak.setdefault((K[b][0], K[a][0]), []).append(t)
        f = cam.data.view_frame(scene=s)
        for c in f:                                              # ekran köşeleri harita dışına taşıyor mu
            d = (cam.matrix_world @ c) - cam.matrix_world.translation
            if d.z >= -1e-4:
                uyar(f"{t:.1f}. sn: ufuk görünüyor, eğimi azalt (egim şu an {bakis(t)[3]:.0f})")
                continue
            q = cam.matrix_world.translation - d * (cam.matrix_world.translation.z / d.z)
            if abs(q.x) > EN * CEVRE / 2 or abs(q.y) > BOYU * CEVRE / 2:
                uyar(f"{t:.1f}. sn: haritanın kenarı görünüyor; km'yi ya da eğimi azalt, hedefi ortaya al veya kutuyu büyüt")
    for i, (n, k, T) in gorundu.items():
        if n and k / n < .7:
            uyar(f"etiket '{ETIKET[i][6]}': süresinin %{100 * k / n:.0f}'inde tam görünüyor; " + (f"kadraja tam girdiği aralık {T[0]:.1f}–{T[-1]:.1f}. sn, t0/t1'i buna göre ver" if T else "hiç tam girmiyor, kamerayı ya da yeri düzelt"))
    for i, T in ortu.items():
        uyar(f"etiket '{ETIKET[i][6]}' sol alttaki yazının altında kalıyor ({T[0]:.1f}–{T[-1]:.1f}. sn); kamerayı kaydır ya da süreleri ayır")
    for (a, b), T in cak.items():
        if len(T) >= 2:
            uyar(f"etiketler üst üste: '{ETIKET[a][6]}' ile '{ETIKET[b][6]}' ({T[0]:.1f}–{T[-1]:.1f}. sn); birine \"kaldir\": 2 ver ya da birini kaldır")


if IS.get("denetle"):
    denetle()
    json.dump(UYARI, open(IS["denetle"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
if IS["kareler"]:
    json.dump([e[6] for e in ETIKET], open(os.path.join(IS["cikti"], "etiketler.json"), "w", encoding="utf-8"), ensure_ascii=False)
    cizdir(s, IS["kareler"], ayar, IS["cikti"], noktalar)
