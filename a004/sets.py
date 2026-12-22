"""a004 sets: the abyss of screens, the lights, the little platform, the mug"""
import random
from world import *


def abyss(k=1.0, W=22.0, cx=-7.0):
    """an endless lift shaft whose walls are phone screens"""
    void_world((0.0, 0.02, 0.07), (0.003, 0.003, 0.01), k)
    C = [((0.03, 0.22, 1), 0.42), ((1, 0.05, 0.25), 0.34), ((0.3, 0.08, 1), 0.36), ((0.02, 0.5, 0.6), 0.2)] + [((0.02, 0.06, 0.2), 0.3)] * 7
    r, V = random.Random(4), [([], []) for _ in C]
    for wall in range(4):
        for i in range(15):
            for j in range(70):
                u, z = (i - 7) * W / 15, -5 - j * 2.9
                v, f = V[r.randrange(len(C))]
                n = len(v)
                for du, dz in ((-0.55, -1.0), (0.55, -1.0), (0.55, 1.0), (-0.55, 1.0)):
                    v.append({0: (cx - W / 2, u + du, z + dz), 1: (cx + W / 2, u + du, z + dz), 2: (cx + u + du, W / 2, z + dz), 3: (cx + u + du, -W / 2, z + dz)}[wall])
                f.append((n, n + 1, n + 2, n + 3))
    for i, ((v, f), (c, e)) in enumerate(zip(V, C)):
        obj("scr", v, f, mat("scr%d" % i, c, 0.5, emit=e), None, False)
    lamp((cx, 0, -60), (cx, 0, 0), 16000, 12, (0.1, 0.35, 1), False)


def hero_light(k=1.0):
    lamp((4.2, -2.6, 2.6), (0, 0, -0.8), 520 * k, 1.5, (1, 0.88, 0.76), False)
    lamp((-2.6, 2.6, 0.6), (0, 0, -0.9), 520 * k, 1.4, (0.25, 0.5, 1))
    lamp((-2.4, -2.8, -0.6), (0, 0, -1.2), 420 * k, 1.4, (1, 0.16, 0.45))
    lamp((1.6, 1.2, -6.5), (0, 0, -1), 150 * k, 2.5, (0.2, 0.35, 1), False)


FLOOR = -0.4 - 0.8 - (UP + LO) * ARM * 0.985 - 1.2 - 0.32   # 10 cm under his shoes


def platform(parent=None, PW=PW):
    """the secret: a little studio floor right under his feet"""
    g = empty("plat", (0, 0, FLOOR), parent)
    box("deck", (-0.2, 0, -0.12), (2.4, PW + 0.5, 0.24), mat("deck", (0.03, 0.033, 0.045), 0.5), g, 0.03)
    A, B = mat("hzy", (1.0, 0.62, 0.0), 0.5), mat("hzk", (0.015, 0.015, 0.015), 0.5)
    for i in range(round((PW + 0.5) / 0.3)):
        box("hz", (1.005, -PW / 2 - 0.1 + i * 0.3, -0.12), (0.02, 0.3, 0.2), (A, B)[i % 2], g, 0.003)
    return g


def mug(parent, loc):
    g = empty("mug", loc, parent)
    lathe("cup", [(0, 0), (0.12, 0), (0.13, 0.02), (0.13, 0.3), (0.112, 0.3), (0.108, 0.24), (0, 0.24)], S.WHITE, g, 40)
    lathe("cof", [(0, 0.262), (0.11, 0.262)], mat("coffee", (0.08, 0.025, 0.008), 0.15, coat=1), g, 40)
    tube("hd", [(0, 0.12, 0.24), (0, 0.22, 0.2), (0, 0.21, 0.1), (0, 0.12, 0.07)], 0.022, S.WHITE, g)
    return g
