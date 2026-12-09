#!/usr/bin/env python3
"""生成首页主图：坐标系 {a} 沿一条螺旋运动（SE(3) 指数映射）到 {b}。
输出 src/assets/hero-frames-light.svg 与 -dark.svg。用法：python3 scripts/make_hero_svg.py
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "assets"

PALETTES = {
    "light": dict(ink="#1B2430", muted="#8A94A3", x="#C8453B", y="#3E8E5A", z="#2F5FAF"),
    "dark": dict(ink="#E3E7EE", muted="#6F7A8A", x="#E5786E", y="#6DBA87", z="#7FA6E8"),
}


def norm(v):
    n = math.sqrt(sum(c * c for c in v))
    return [c / n for c in v]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def rot(w, th):
    """绕单位轴 w 转 th 的旋转矩阵（罗德里格斯公式）。"""
    c, s = math.cos(th), math.sin(th)
    x, y, z = w
    C = 1 - c
    return [[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
            [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
            [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]


def mv(M, v):
    return [sum(M[i][j] * v[j] for j in range(3)) for i in range(3)]


# 螺旋运动：轴方向 w、过点 q、总转角 TH、每弧度上升 H
W = norm([0.15, -0.25, 1.0])
Q = [1.0, 0.55, 0.0]
TH = 2.0
H = 0.42
L = 0.55  # 坐标轴长度

# 正交投影的相机：方位角、仰角
AZ, EL = math.radians(38), math.radians(22)
RIGHT = [math.cos(AZ), -math.sin(AZ), 0.0]
FWD = [math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), -math.sin(EL)]
UP = cross(RIGHT, FWD)


def proj(p):
    return (sum(a * b for a, b in zip(RIGHT, p)), -sum(a * b for a, b in zip(UP, p)))


def pose(t):
    R = rot(W, t * TH)
    p0 = [0.0, 0.0, 0.0]
    d = [p0[i] - Q[i] for i in range(3)]
    Rd = mv(R, d)
    p = [Rd[i] + Q[i] + W[i] * H * t * TH for i in range(3)]
    return R, p


def build(pal):
    pts3 = []
    frames = []
    for t in (0.0, 1.0):
        R, p = pose(t)
        axes = [[p[i] + L * R[i][k] for i in range(3)] for k in range(3)]
        frames.append((p, axes))
    helix = [pose(i / 80)[1] for i in range(81)]
    axis_a = [Q[i] - W[i] * 0.35 for i in range(3)]
    axis_b = [Q[i] + W[i] * (H * TH + 0.45) for i in range(3)]
    for p, axes in frames:
        pts3 += [p] + axes
    pts3 += helix + [axis_a, axis_b]
    pts = [proj(p) for p in pts3]
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    W2, H2, M = 520, 400, 46
    s = min((W2 - 2 * M) / (max(xs) - min(xs)), (H2 - 2 * M) / (max(ys) - min(ys)))
    ox = (W2 - s * (max(xs) + min(xs))) / 2
    oy = (H2 - s * (max(ys) + min(ys))) / 2

    def P(p):
        x, y = proj(p)
        return ox + s * x, oy + s * y

    f = lambda v: f"{v:.1f}"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W2} {H2}" role="img" '
           f'aria-label="坐标系 a 沿螺旋运动到坐标系 b">',
           '<defs>']
    for name in ("x", "y", "z"):
        out.append(f'<marker id="h{name}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" '
                   f'orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="{pal[name]}"/></marker>')
    out.append(f'<marker id="hi" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" '
               f'orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9 z" fill="{pal["ink"]}"/></marker>')
    out.append('</defs>')
    # 螺旋轴（虚线）
    a1, a2 = P(axis_a), P(axis_b)
    out.append(f'<line x1="{f(a1[0])}" y1="{f(a1[1])}" x2="{f(a2[0])}" y2="{f(a2[1])}" '
               f'stroke="{pal["muted"]}" stroke-width="1.2" stroke-dasharray="5 6"/>')
    # 原点走过的螺旋线
    d = "M" + " L".join(f"{f(P(p)[0])},{f(P(p)[1])}" for p in helix[2:-3])
    out.append(f'<path d="{d}" fill="none" stroke="{pal["ink"]}" stroke-width="1.6" '
               f'stroke-linecap="round" marker-end="url(#hi)"/>')
    # 两个坐标系
    for (p, axes), lab in zip(frames, ("a", "b")):
        o = P(p)
        for k, name in enumerate(("x", "y", "z")):
            e = P(axes[k])
            out.append(f'<line x1="{f(o[0])}" y1="{f(o[1])}" x2="{f(e[0])}" y2="{f(e[1])}" '
                       f'stroke="{pal[name]}" stroke-width="2.4" stroke-linecap="round" marker-end="url(#h{name})"/>')
        out.append(f'<circle cx="{f(o[0])}" cy="{f(o[1])}" r="3.2" fill="{pal["ink"]}"/>')
        dx, dy = (-34, 26) if lab == "a" else (14, 30)
        out.append(f'<text x="{f(o[0] + dx)}" y="{f(o[1] + dy)}" font-family="\'Times New Roman\', serif" '
                   f'font-size="24" fill="{pal["ink"]}">{{<tspan font-style="italic">{lab}</tspan>}}</text>')
    # T_ab 标注放在螺旋线中段外侧
    m = P(helix[40])
    out.append(f'<text x="{f(m[0] + 18)}" y="{f(m[1] + 6)}" font-family="\'Times New Roman\', serif" '
               f'font-size="26" fill="{pal["ink"]}"><tspan font-weight="bold">T</tspan>'
               f'<tspan dy="7" font-size="17" font-style="italic">ab</tspan></text>')
    out.append('</svg>')
    return "\n".join(out)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, pal in PALETTES.items():
        (OUT / f"hero-frames-{name}.svg").write_text(build(pal), encoding="utf-8")
    print("已生成", [f"hero-frames-{n}.svg" for n in PALETTES])
