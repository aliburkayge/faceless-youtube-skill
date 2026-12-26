"""Sayıyı nesneye çeviren sahneler (Blender içinde). blender -b -P sayim.py -- is.json
miktar : binlerce küçük dükkân, ev ya da insan; sayı düştükçe ışıklar söner.
meclis : yarım daire meclis; koltuklar gruplara ve oylamaya göre renk değiştirir."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ortak import *

IS = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8"))
S = IS["sahne"]
s = kur(IS["ornek"], IS["olcek"], IS["fps"], "AgX", "AgX - Medium High Contrast")


def coklu(ad, V, F, M, yer, don, k, malzemeler):
    """Tek nesneyi N yere kopyalar; her kopyanın 'k' değeri malzemede okunur."""
    V, n = np.array(V, float), len(yer)
    c, q = np.cos(don)[:, None], np.sin(don)[:, None]
    P = np.stack([V[None, :, 0] * c - V[None, :, 1] * q, V[None, :, 0] * q + V[None, :, 1] * c, np.repeat(V[None, :, 2], n, 0)], -1) + yer[:, None]
    F = np.array(F)
    f = (F[None] + np.arange(n)[:, None, None] * len(V)).reshape(-1, F.shape[1])
    me = bpy.data.meshes.new(ad)
    me.vertices.add(P.shape[0] * P.shape[1])
    me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    me.loops.add(f.size)
    me.loops.foreach_set("vertex_index", f.astype(np.int32).ravel())
    me.polygons.add(len(f))
    me.polygons.foreach_set("loop_start", np.arange(0, f.size, F.shape[1], dtype=np.int32))
    me.polygons.foreach_set("material_index", np.tile(np.array(M, np.int32), n))
    me.update(calc_edges=True)
    a = me.attributes.new("k", "FLOAT", "POINT")
    a.data.foreach_set("value", np.repeat(np.asarray(k, np.float32), len(V)))
    for m in malzemeler:
        me.materials.append(m)
    return ekle(ad, me)


def kutular(L):
    """[(x0,y0,z0,x1,y1,z1,malzeme)] -> V, F, M"""
    V, F, M = [], [], []
    for x0, y0, z0, x1, y1, z1, m in L:
        b = len(V)
        V += [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        F += [[b + i for i in f] for f in ((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))]
        M += [m] * 6
    return V, F, M


class Oznitelik:
    """'k' özniteliğini okuyan malzeme kurucusu"""

    def __init__(o, ad, puruz=.6):
        o.m = bpy.data.materials.new(ad)
        o.m.use_nodes = True
        o.t = o.m.node_tree
        o.b = o.t.nodes["Principled BSDF"]
        o.b.inputs["Roughness"].default_value = puruz
        a = o.t.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "k"
        o.k = a.outputs["Fac"]

    def mat(o, op, a, b=0.0):
        n = o.t.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, bpy.types.NodeSocket):
                o.t.links.new(x, n.inputs[i])
            else:
                n.inputs[i].default_value = x
        return n.outputs[0]

    def deger(o, v=0.0):
        n = o.t.nodes.new("ShaderNodeValue")
        n.outputs[0].default_value = v
        return n.outputs[0]

    def karis(o, f, a, b):
        n = o.t.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for i, x in ((0, f), (6, a), (7, b)):
            if isinstance(x, bpy.types.NodeSocket):
                o.t.links.new(x, n.inputs[i])
            else:
                n.inputs[i].default_value = x if i == 0 else (*x, 1)
        return n.outputs[2]

    def bagla(o, x, giris):
        o.t.links.new(x, o.b.inputs[giris])


rg = np.random.default_rng(S.get("tohum", 4))
if S["tur"] == "miktar":
    VERI = [tuple(q[:2]) for q in S["veri"]]
    N = int(max(q[1] for q in VERI))
    nesne = S.get("nesne", "dukkan")
    ana, vurgu = renk(S.get("renk"), "#1f4f9e"), renk(S.get("vurgu"), "#f2c230")
    # sokaklı ızgara: 6x2'lik adalar, aralarında yol
    ax, ay = (1.0, 1.25) if nesne != "insan" else (.62, .62)
    sut = math.ceil(math.sqrt(N * 1.75 * ay / ax))
    sat = math.ceil(N / sut)
    I = np.arange(sut * sat)
    c, r = I % sut, I // sut
    yol = 0 if nesne == "insan" else 1
    X = np.stack([c * ax + (c // 6) * .9 * yol, r * ay + (r // 2) * 1.0 * yol, 0 * c], -1).astype(float)
    X -= X.mean(0)
    X = X[np.argsort(np.hypot(X[:, 0] / 1.75, X[:, 1]))[:N]]
    son = int(np.argmin(np.hypot(X[:, 0] - S.get("son_yer", [0, 0])[0], X[:, 1] - S.get("son_yer", [0, 0])[1])))
    sira = rg.permutation(N)
    # yarı rastgele yarı kenardan merkeze: önce uzak bölgeler boşalır
    puan = .55 * np.hypot(X[:, 0] / 1.75, X[:, 1]) / np.hypot(X[:, 0] / 1.75, X[:, 1]).max() + .45 * sira / N
    k = np.empty(N)
    k[np.argsort(puan)] = np.arange(N)
    k[k < k[son]] += 1
    k[son] = 0
    DEG = []

    def yanan(o):
        """1: açık, 0: sönmüş"""
        v = o.deger(N + 1)
        DEG.append(v)
        return o.mat("LESS_THAN", o.k, v)

    if nesne == "insan":
        n = 10
        V, F = [], []
        PR = [(.15, 0), (.17, .10), (.12, .42), (.10, .52), (.045, .56), (.095, .62), (.115, .70), (.085, .79), (.0, .83)]
        for q, z in PR:
            V += [(q * math.cos(2 * math.pi * i / n), q * math.sin(2 * math.pi * i / n), z) for i in range(n)]
        F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(PR) - 1) for i in range(n)]
        o = Oznitelik("insan", .55)
        f = yanan(o)
        o.bagla(o.karis(f, (.06, .065, .075), ana), "Base Color")
        g = coklu("insan", V, F, [0] * len(F), X, rg.uniform(0, 6.28, N), k, [o.m])
        g.data.polygons.foreach_set("use_smooth", [True] * len(g.data.polygons))
    else:
        g_ = Oznitelik("govde", .8)
        f = yanan(g_)
        w = g_.mat("FRACT", g_.mat("MULTIPLY", g_.k, .6180339))
        dv = g_.karis(w, (.30, .29, .28), (.44, .41, .37))
        g_.bagla(g_.karis(f, (.10, .105, .12), dv), "Base Color")
        c_ = Oznitelik("cam", .2)
        f = yanan(c_)
        w = c_.mat("ADD", .65, c_.mat("MULTIPLY", c_.mat("FRACT", c_.mat("MULTIPLY", c_.k, .7548)), .7))
        c_.b.inputs["Base Color"].default_value = (.02, .025, .03, 1)
        c_.b.inputs["Emission Color"].default_value = (1, .56, .20, 1)
        c_.bagla(c_.mat("MULTIPLY", c_.mat("MULTIPLY", f, w), S.get("isima", 3.0)), "Emission Strength")
        t_ = Oznitelik("tente", .7)
        f = yanan(t_)
        rk = t_.karis(f, tuple(v * .12 + .02 for v in ana), ana)
        t_.bagla(rk, "Base Color")
        t_.bagla(rk, "Emission Color")
        t_.bagla(t_.mat("MULTIPLY", f, .5), "Emission Strength")
        l_ = Oznitelik("tabela", .6)
        f = yanan(l_)
        rk = l_.karis(f, tuple(v * .10 + .02 for v in vurgu), vurgu)
        l_.bagla(rk, "Base Color")
        l_.bagla(rk, "Emission Color")
        l_.bagla(l_.mat("MULTIPLY", f, 1.8), "Emission Strength")
        for q in (g_, c_, t_, l_):                               # binlerce küçük lamba yerine yalnız görünür ışıma
            q.m.cycles.emission_sampling = "NONE"
        L = [(-.42, -.36, 0, .42, .40, .50, 0), (-.44, -.38, .50, .44, .42, .55, 0), (-.34, -.365, .06, -.08, -.355, .32, 1), (-.05, -.365, .02, .09, -.355, .32, 1),
             (.12, -.365, .06, .35, -.355, .32, 1), (-.42, -.50, .335, .42, -.36, .36, 2), (-.42, -.505, .30, .42, -.495, .36, 2), (-.30, -.385, .39, .30, -.36, .49, 3)]
        V, F, M = kutular(L)
        coklu("dukkan", V, F, M, X, np.zeros(N), k, [g_.m, c_.m, t_.m, l_.m])
        pl = isik("AREA", (X[son][0], X[son][1] - .52, .33), (X[son][0], X[son][1] - 1.0, 0), 0, (1, .70, .38), .7)
    z = bpy.data.materials.new("zemin")
    z.use_nodes = True
    b = z.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*renk(S.get("zemin"), "#3a4048" if nesne != "insan" else "#cfc9bd"), 1), .75
    ag("zemin", [(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)], z)
    gun = isik("SUN", (-6, -9, 7), (0, 0, 0), 1, (1, .72, .48), .03)
    kam = kamera(s, 38, S.get("diyafram", 5))
    G = np.abs(X).max(0)
    h = X[son]
    KM = [(k_["t"], *(k_.get("yer") or (h[:2] if k_.get("son") else (0, 0))), math.log(k_.get("en", G[0] * 1.5) / .947), k_.get("egim", 58), k_.get("yon", 0)) for k_ in S["kamera"]]

    def ayar(t):
        n = ara(t, VERI)[0]
        for v in DEG:
            v.default_value = max(.5, n - .5)              # tam sayıya yaslanan sınırda titreme olmasın
        u = (n / N) ** .6
        if nesne == "insan":
            dunya(s, (.80, .86, 1), .75)
            gun.data.energy = 2.6
        else:                                                    # ışıklar söndükçe akşam geceye döner
            dunya(s, tuple(a + (c - a) * u for a, c in zip((.06, .11, .25), (.22, .27, .44))), .50 + .29 * u)
            gun.data.energy = .05 + 1.5 * u
            pl.data.energy = 5 * oran(t, S["sure"] * .55, S["sure"] * .8)
        x, y, l, e, w = ara(t, KM)
        kamera_koy(kam, (x, y, .22), math.exp(l), e, w)

else:                                                            # meclis
    GR = S["gruplar"]
    N = sum(g["adet"] for g in GR)
    sira = S.get("sira") or max(3, round(math.sqrt(N / 4.2)))
    ric, adim, ark = 3.0 + .10 * sira, .92, .20
    R = [ric + i * adim for i in range(sira)]
    say = [N * r / sum(R) for r in R]
    ad = [int(v) for v in say]
    for i in sorted(range(sira), key=lambda i: ad[i] - say[i])[:N - sum(ad)]:
        ad[i] += 1
    Y, A = [], []
    for i, (r, n) in enumerate(zip(R, ad)):
        for j in range(n):
            a = math.radians(4) + (math.pi - math.radians(8)) * (j + .5) / n
            Y.append((r * math.cos(a), r * math.sin(a), .24 * i))
            A.append(a)
    Y, A = np.array(Y), np.array(A)
    duzen = np.argsort(-A + 1e-6 * np.hypot(Y[:, 0], Y[:, 1]))   # soldan sağa
    ilk = np.empty(N, int)
    b = 0
    for i, g in enumerate(GR):
        ilk[duzen[b:b + g["adet"]]] = i
        b += g["adet"]
    # her oylama koltuklara yeniden dağıtılır; dalga soldan sağa yayılır
    OY = []
    for o in S.get("oylar", []):
        d = np.empty(N, int)
        b = 0
        q = duzen if not o.get("dagit") else rg.permutation(N)
        for g in o["gruplar"]:
            d[q[b:b + g["adet"]]] = len(OY) * 100 + o["gruplar"].index(g)
            b += g["adet"]
        d[q[b:]] = -1
        OY.append((o["t"], o.get("sure", 1.6), d, [renk(g["renk"]) for g in o["gruplar"]]))
    me_r = np.array([renk(g["renk"]) for g in GR])
    m = bpy.data.materials.new("koltuk")
    m.use_nodes = True
    at = m.node_tree.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "renk"
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .85
    m.node_tree.links.new(at.outputs["Color"], b.inputs["Base Color"])
    olc = min(1.0, math.pi * R[0] / max(1, ad[0]) / .62)
    L = [(-.24, -.23, .13, .24, .20, .27, 0), (-.24, .15, .20, .24, .25, .72, 0), (-.30, -.20, .10, -.24, .22, .40, 0), (.24, -.20, .10, .30, .22, .40, 0), (-.05, -.05, 0, .05, .05, .14, 0)]
    V, F, M = kutular([tuple(v * olc for v in q[:6]) + (0,) for q in L])
    kol = coklu("koltuk", V, F, M, Y, A - math.pi / 2, np.arange(N), [m])
    ra = kol.data.attributes.new("renk", "FLOAT_COLOR", "POINT")
    q = kol.modifiers.new("b", "BEVEL")
    q.width, q.segments = .035 * olc, 2
    tas = mat("tas", renk(S.get("zemin"), "#d9d1c0"), .6)
    ahs = mat("ahsap", (.16, .075, .035), .42)
    for i, r in enumerate(R):                                    # basamaklar
        n, z1 = 96, .24 * i
        P = [(q * math.cos(math.pi * j / n), q * math.sin(math.pi * j / n), z) for q, z in ((r - .46, z1 - .24), (r - .46, z1), (r + .46, z1)) for j in range(n + 1)]
        ag("basamak", P, [(k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j) for k in range(2) for j in range(n)], tas)
    son_r = R[-1] + .46
    ag("arka", [(son_r * math.cos(math.pi * j / 96), son_r * math.sin(math.pi * j / 96), z) for z in (.24 * (sira - 1), .24 * (sira - 1) + 1.0) for j in range(97)], [(j, j + 1, 98 + j, 97 + j) for j in range(96)], ahs)
    ag("zemin", [(-90, -90, -.25), (90, -90, -.25), (90, 90, -.25), (-90, 90, -.25)], [(0, 1, 2, 3)], mat("yer", renk(S.get("salon"), "#8a6a4c"), .7))
    kutu(2.6, .8, 1.15, ahs, (0, .1, .32), yum=.05)
    kutu(2.9, 1.0, .10, mat("tabla", (.30, .16, .08), .35), (0, .1, .94), yum=.03)
    kutu(1.2, .6, .5, ahs, (0, .75, 0), yum=.04)
    dunya(s, (.90, .86, .80), .45)
    isik("AREA", (-9, -7, 13), (0, 4, 0), 2300, (1, .90, .76), 5)
    isik("AREA", (11, 9, 10), (0, 5, 0), 700, (.72, .84, 1), 8)
    kam = kamera(s, 36, S.get("diyafram", 6))
    KM = [(k_["t"], *k_.get("yer", (0, R[-1] * .42)), math.log(k_.get("en", R[-1] * 2.5)), k_.get("egim", 50), k_.get("yon", 0)) for k_ in S["kamera"]]
    ACI = (math.pi - A) / math.pi
    nv = len(V)

    def ayar(t):
        c = me_r[ilk].copy()
        for t0, sr, d, C in OY:
            hedef = np.array([C[v % 100] if v >= 0 else (.42, .41, .39) for v in d])
            q = np.clip((t - t0 - ACI * sr) / .28, 0, 1)[:, None]
            c = c * (1 - q) + hedef * q
        ra.data.foreach_set("color", np.repeat(np.concatenate([c, np.ones((N, 1))], 1), nv, 0).astype(np.float32).ravel())
        kol.data.update()
        x, y, l, e, w = ara(t, KM)
        kamera_koy(kam, (x, y, .24 * sira * .4), math.exp(l), e, w)

cizdir(s, IS["kareler"], ayar, IS["cikti"])
