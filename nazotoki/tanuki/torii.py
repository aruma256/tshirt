"""鳥居（明神鳥居）のシルエットをSVGで出力する。

使い方:
    python torii.py                 # torii.svg（黒）
    python torii.py --color white   # 白版
    python torii.py -o out.svg
"""
import argparse

# ============== パラメータ（viewBox 座標） ==============
W = 1000
H = 1000

CX = W / 2

# 笠木（かさぎ）: 最上部の横木。中央はほぼ平らで、両端だけ反り上がる。
KASAGI_HALF = 470        # 中心から端までの幅
KASAGI_TOP_MID = 120     # 中央の上辺 y
KASAGI_RISE = 55         # 端の反り上がり量
KASAGI_RISE_POW = 3.0    # 反りの立ち上がり方（大きいほど端だけ反る）
KASAGI_THICK = 46        # 中央での厚み
KASAGI_END_THICK = 32    # 端での厚み（端はやや細く）

# 島木（しまぎ）: 笠木の直下に密着する横木。笠木と同じ反りに沿う。
SHIMAGI_HALF = 410
SHIMAGI_THICK = 34
SHIMAGI_TOP = KASAGI_TOP_MID + KASAGI_THICK  # 中央での上辺 y

CURVE_SAMPLES = 60

# 柱: 上がやや内側に傾く（転び）。
PILLAR_TOP_X = 285       # 柱の中心線 x（上端, 中心からの距離）
PILLAR_BOTTOM_X = 315    # 柱の中心線 x（下端, 中心からの距離）
PILLAR_TOP_W = 56
PILLAR_BOTTOM_W = 66
PILLAR_TOP = SHIMAGI_TOP + SHIMAGI_THICK - 20  # 島木の下辺（反り分を見込んで少し上から）
PILLAR_BOTTOM = 930

# 貫（ぬき）: 柱を貫く下の横木。柱の外側に少し突き出る。
NUKI_HALF = 380
NUKI_TOP = 330
NUKI_THICK = 40

# 額束（がくづか）: 島木と貫の間の中央の束。
GAKUZUKA_W = 70

# 根巻（ねまき）: 柱の根元の黒い巻き。
NEMAKI_H = 60
NEMAKI_EXTRA = 12        # 柱より左右にはみ出す量

COLORS = {"black": "#000000", "white": "#ffffff"}


def _lift(x):
    """中心からの距離に応じた反り上がり量（中央0 → 端 KASAGI_RISE）。"""
    t = min(abs(x - CX) / KASAGI_HALF, 1.0)
    return KASAGI_RISE * t ** KASAGI_RISE_POW


def _curved_band(half, top_of, thick_of):
    """x ∈ [CX-half, CX+half] で上辺 top_of(x)・厚み thick_of(x) の帯をポリゴン化。"""
    xs = [CX - half + 2 * half * i / CURVE_SAMPLES for i in range(CURVE_SAMPLES + 1)]
    top = [(x, top_of(x)) for x in xs]
    bot = [(x, top_of(x) + thick_of(x)) for x in reversed(xs)]
    pts = top + bot
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def _kasagi_thick(x):
    t = min(abs(x - CX) / KASAGI_HALF, 1.0)
    return KASAGI_THICK + (KASAGI_END_THICK - KASAGI_THICK) * t ** KASAGI_RISE_POW


def kasagi_path():
    return _curved_band(KASAGI_HALF, lambda x: KASAGI_TOP_MID - _lift(x), _kasagi_thick)


def shimagi_path():
    # 笠木の下辺に 1px 食い込ませて隙間を防ぐ
    return _curved_band(
        SHIMAGI_HALF,
        lambda x: KASAGI_TOP_MID - _lift(x) + _kasagi_thick(x) - 1,
        lambda x: SHIMAGI_THICK + 1,
    )


def rect(x, y, w, h):
    return f"M{x},{y} h{w} v{h} h{-w} Z"


def pillar_path(sign):
    """sign=-1 で左柱, +1 で右柱。"""
    tx = CX + sign * PILLAR_TOP_X
    bx = CX + sign * PILLAR_BOTTOM_X
    tw, bw = PILLAR_TOP_W / 2, PILLAR_BOTTOM_W / 2
    return (
        f"M{tx - tw},{PILLAR_TOP - 1} L{tx + tw},{PILLAR_TOP - 1} "
        f"L{bx + bw},{PILLAR_BOTTOM} L{bx - bw},{PILLAR_BOTTOM} Z"
    )


def nemaki_path(sign):
    bx = CX + sign * PILLAR_BOTTOM_X
    w = PILLAR_BOTTOM_W + NEMAKI_EXTRA * 2
    return rect(bx - w / 2, PILLAR_BOTTOM - NEMAKI_H, w, NEMAKI_H)


def build_svg(color):
    parts = [
        kasagi_path(),
        shimagi_path(),
        rect(CX - GAKUZUKA_W / 2, PILLAR_TOP - 1, GAKUZUKA_W, NUKI_TOP - PILLAR_TOP + 2),
        rect(CX - NUKI_HALF, NUKI_TOP, NUKI_HALF * 2, NUKI_THICK),
        pillar_path(-1),
        pillar_path(+1),
        nemaki_path(-1),
        nemaki_path(+1),
    ]
    d = " ".join(parts)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}">\n'
        f'  <path fill="{color}" fill-rule="nonzero" d="{d}"/>\n'
        f"</svg>\n"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--color", choices=COLORS, default="black")
    ap.add_argument("-o", "--output", default="torii.svg")
    args = ap.parse_args()
    with open(args.output, "w") as f:
        f.write(build_svg(COLORS[args.color]))
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
