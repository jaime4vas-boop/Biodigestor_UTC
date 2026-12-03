"""
Maqueta seccionada del biodigestor BD-PTAR-UTC-600 v9, escala 1:10.

Genera los STL listos para laminar. La geometría es la CORREGIDA: cono de
descarga a 45° incluido en el cálculo de volumen, de modo que el volumen
interno da 600 L reales. Esa es la diferencia con el informe heredado, que
verificaba los 600 L tratando el tanque como cilindro recto.

    python3 generar.py
"""

import math, struct
from pathlib import Path

ESCALA = 10.0           # 1:10
PARED_MM = 2.0          # pared de la maqueta (exagerada: el real son 10 mm → 1 mm)
SEG = 96                # segmentos del revolucionado

# ---- cotas del reactor corregido, en mm de maqueta -------------------------
R_INT, R_EXT = 41.0, 43.0
Z_CONO = 35.0           # altura del cono de descarga (45°)
Z_TECHO_INT = 135.0     # cara interna del techo
Z_TECHO_EXT = 137.0
R_DRENAJE_INT, R_DRENAJE_EXT = 6.0, 8.0
R_PUERTO_GAS = 4.0      # boca de salida de biogás en el techo
Z_LIQUIDO = 116.0       # superficie del líquido (500 L útiles)
R_TUBO = 5.5            # tubería de 110 mm reales


# ============================ utilidades de malla ==========================

def area2(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def dentro(p, a, b, c):
    d1 = area2(p, a, b); d2 = area2(p, b, c); d3 = area2(p, c, a)
    neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (neg and pos)


def triangular(poly):
    """Ear clipping sobre un polígono simple en 2D. Devuelve índices."""
    n = len(poly)
    idx = list(range(n))
    if sum(area2((0, 0), poly[i], poly[(i + 1) % n]) for i in range(n)) < 0:
        idx.reverse()
    tris, guard = [], 0
    while len(idx) > 2 and guard < 10000:
        guard += 1
        corte = False
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if area2(a, b, c) <= 1e-9:
                continue
            if any(dentro(poly[j], a, b, c) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2)); idx.pop(k); corte = True; break
        if not corte:
            break
    return tris


def revolucion_media(perfil, seg=SEG):
    """Revoluciona un perfil cerrado (r, z) de 0 a 180°, con sus dos tapas planas."""
    tris = []
    ang = [math.pi * i / seg for i in range(seg + 1)]
    pts = [[(r * math.cos(t), r * math.sin(t), z) for (r, z) in perfil] for t in ang]
    n = len(perfil)
    for i in range(seg):
        A, B = pts[i], pts[i + 1]
        for j in range(n):
            k = (j + 1) % n
            for tri in ((A[j], B[j], B[k]), (A[j], B[k], A[k])):
                if not degenerado(tri):
                    tris.append(tri)
    for (capa, signo) in ((pts[0], -1), (pts[-1], 1)):
        for (i0, i1, i2) in triangular(perfil):
            t = (capa[i0], capa[i1], capa[i2])
            if degenerado(t):
                continue
            tris.append(t if signo > 0 else (t[0], t[2], t[1]))
    return tris


def degenerado(t, eps=1e-7):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = t
    ux, uy, uz = bx - ax, by - ay, bz - az
    vx, vy, vz = cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    return (nx * nx + ny * ny + nz * nz) < eps


def caja(x0, x1, y0, y1, z0, z1):
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    caras = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
             (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    return [(v[a], v[b], v[c]) for (a, b, c) in caras]


def medio_tubo_x(x0, x1, zc, r, seg=48):
    """Medio cilindro con eje en X, conservando y >= 0. Tubería de proceso."""
    tris = []
    ang = [math.pi * i / seg for i in range(seg + 1)]
    pa = [(math.cos(t) * r, math.sin(t) * r) for t in ang]   # (z,y) relativos
    for i in range(seg):
        (z1, y1), (z2, y2) = pa[i], pa[i + 1]
        A = (x0, y1, zc + z1); B = (x1, y1, zc + z1)
        C = (x1, y2, zc + z2); D = (x0, y2, zc + z2)
        tris += [(A, B, C), (A, C, D)]
    for (x, inv) in ((x0, True), (x1, False)):
        c = (x, 0.0, zc)
        for i in range(seg):
            (z1, y1), (z2, y2) = pa[i], pa[i + 1]
            t = (c, (x, y1, zc + z1), (x, y2, zc + z2))
            tris.append((t[0], t[2], t[1]) if inv else t)
    # cara plana en y=0: se apoya en los centros de las tapas para que las
    # aristas casen con el abanico de cada tapa y la malla quede cerrada
    a0, a1 = (x0, 0.0, zc - r), (x1, 0.0, zc - r)
    b0, b1 = (x0, 0.0, zc + r), (x1, 0.0, zc + r)
    c0, c1 = (x0, 0.0, zc), (x1, 0.0, zc)
    tris += [(a0, a1, c1), (a0, c1, c0), (c0, c1, b1), (c0, b1, b0)]
    return tris


def escribir_stl(ruta, tris, titulo=""):
    with open(ruta, "wb") as f:
        f.write(titulo.encode("ascii", "ignore").ljust(80, b" ")[:80])
        f.write(struct.pack("<I", len(tris)))
        for (a, b, c) in tris:
            ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
            m = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            f.write(struct.pack("<3f", nx / m, ny / m, nz / m))
            for p in (a, b, c):
                f.write(struct.pack("<3f", *p))
            f.write(struct.pack("<H", 0))
    return len(tris)


# ============================ piezas =======================================

def carcasa():
    perfil = [
        (R_DRENAJE_EXT, 0.0),
        (R_EXT, Z_CONO),
        (R_EXT, Z_TECHO_EXT),
        (R_PUERTO_GAS, Z_TECHO_EXT),
        (R_PUERTO_GAS, Z_TECHO_INT),
        (R_INT, Z_TECHO_INT),
        (R_INT, Z_CONO),
        (R_DRENAJE_INT, 0.0),
    ]
    t = revolucion_media(perfil)
    t += medio_tubo_x(34.0, 62.0, 124.0, R_TUBO)     # entrada de lodo
    t += medio_tubo_x(-62.0, -34.0, 112.0, R_TUBO)   # salida de digestato
    t += medio_tubo_x(-58.0, -34.0, 60.0, 4.0)       # toma de muestra / V-03
    t += caja(-36.0, -11.0, 0.0, 30.0, -7.0, 0.5)    # pie izquierdo
    t += caja(11.0, 36.0, 0.0, 30.0, -7.0, 0.5)      # pie derecho
    return t


def sedimento():
    return revolucion_media([(0.0, 0.0), (R_DRENAJE_INT - 0.4, 0.0),
                             (R_INT - 0.4, Z_CONO), (0.0, Z_CONO)])


def liquido():
    return revolucion_media([(0.0, Z_CONO), (R_INT - 0.4, Z_CONO),
                             (R_INT - 0.4, Z_LIQUIDO), (0.0, Z_LIQUIDO)])


def escalar(tris, f):
    return [tuple(tuple(c * f for c in p) for p in t) for t in tris]


if __name__ == "__main__":
    import sys
    f = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0   # 1.0 = escala 1:10
    salida = Path(__file__).parent
    piezas = [("01_carcasa.stl", escalar(carcasa(), f), "carcasa seccionada"),
              ("02_sedimento.stl", escalar(sedimento(), f), "lodo sedimentado"),
              ("03_liquido.stl", escalar(liquido(), f), "masa en digestion")]
    print("Maqueta BD-PTAR-UTC-600 v9 · escala 1:%.1f\n" % (ESCALA / f))
    for nombre, tris, tit in piezas:
        n = escribir_stl(salida / nombre, tris, tit)
        print("  %-18s %6d triángulos" % (nombre, n))

    v_cono = (math.pi * Z_CONO / 3) * (R_INT**2 + R_INT * R_DRENAJE_INT + R_DRENAJE_INT**2)
    v_cil = math.pi * R_INT**2 * (Z_TECHO_INT - Z_CONO)
    v_liq = v_cono + math.pi * R_INT**2 * (Z_LIQUIDO - Z_CONO)
    conv = ESCALA**3 / 1e6     # mm³ de maqueta → litros reales
    print("\nVerificación de volumen (geometría corregida):")
    print("  cono de descarga   %6.1f L" % (v_cono * conv))
    print("  cuerpo cilíndrico  %6.1f L" % (v_cil * conv))
    print("  TOTAL              %6.1f L   (objetivo 600)" % ((v_cono + v_cil) * conv))
    print("  volumen útil       %6.1f L   (objetivo 500)" % (v_liq * conv))
    print("  cámara de gas      %6.1f L   (objetivo 100)" % ((v_cono + v_cil - v_liq) * conv))
    print("\nTamaño impreso: %.0f × %.0f × %.0f mm   (factor %.2f)" %
          (2 * R_EXT * f, (R_EXT + 30) * f, (Z_TECHO_EXT + 7) * f, f))
    print("Para otra escala:  python3 generar.py 1.5   (1,5 veces más grande)")
