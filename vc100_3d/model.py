"""VC-100 Rev B 3D 모델 (CadQuery). 치수는 도면 VC-100 Rev A 세트 + vc100_drawings.design_b.

좌표: 바닥면 중심이 원점, z 위쪽(다이 → 핀), 핀은 y 방향으로 뻗고 x 방향으로 늘어선다.
"""

from __future__ import annotations

from dataclasses import dataclass

import cadquery as cq

from vc100_drawings import design_b as DB

W = 68.0                    # 외형 68 × 68
POCKET, POCKET_R = 60.0, 3.0
FLOOR = 1.0                 # 바닥 두께
POCKET_D = 3.0              # 포켓 깊이 (= 기둥 높이)
BASE_H = FLOOR + POCKET_D   # 4.0
LID_T = 1.0
POST_D, POST_PITCH, POST_N = 2.0, 6.0, 10
GROOVE_W, GROOVE_D, GROOVE_PITCH, GROOVE_N = 0.20, 0.20, 0.70, 85
WICK_A = DB.WICK_A_THK      # 0.30 (Rev B)
WICK_B = 0.30
WICK_C = 0.20
WICK_C_HOLE = 2.6           # 기둥 접합 랜드 노출
PORT_XY = (0.0, 27.0)       # 주입구 (VC-102 상세 F: 왼쪽 34, 위 7)
PORT_BORE, PORT_CB_D, PORT_CB_H = 1.20, 3.20, 0.30
TUBE_OD, TUBE_ID = 3.0, 2.0
SOLDER_T = 0.10
SOLDER_HOLE = 9.0
FIN_BASE = DB.FIN_BASE_T * 1e3        # 2.0
FIN_H = DB.B.h_fin * 1e3              # 20
FIN_T = DB.B.t_fin * 1e3              # 0.30
FIN_PITCH = DB.B.pitch * 1e3          # 2.0
FIN_N = DB.B.n_fins                   # 32
RELIEF_D = 7.0
# 접힌 핀치오프 탭 높이 1.0 (Ø3×0.5 관을 납작하게) + 여유 0.5 + 스텁 0.1 → 1.6
RELIEF_H = 1.6

Z_LID = BASE_H
Z_SOLDER = Z_LID + LID_T
Z_FIN_BASE = Z_SOLDER + SOLDER_T
Z_FINS = Z_FIN_BASE + FIN_BASE
Z_TOP = Z_FINS + FIN_H                # 27.1


def post_points():
    c = (POST_N - 1) * POST_PITCH / 2
    return [(-c + i * POST_PITCH, -c + j * POST_PITCH) for i in range(POST_N) for j in range(POST_N)]


def pocket_sketch(size: float, r: float, z0: float, h: float) -> cq.Workplane:
    return cq.Workplane("XY").workplane(offset=z0).rect(size, size).extrude(h).edges("|Z").fillet(r)


def base() -> cq.Workplane:
    """VC-101 챔버 바닥: 포켓 + 일체형 기둥 100개 + 바닥 홈 85개 (기둥에서 끊김)."""
    body = cq.Workplane("XY").rect(W, W).extrude(BASE_H)
    body = body.cut(pocket_sketch(POCKET, POCKET_R, FLOOR, POCKET_D + 1))
    y0 = -(GROOVE_N - 1) * GROOVE_PITCH / 2
    grooves = cq.Workplane("XY").workplane(offset=FLOOR - GROOVE_D)
    grooves = grooves.pushPoints([(0, y0 + k * GROOVE_PITCH) for k in range(GROOVE_N)]) \
        .rect(POCKET - 2 * POCKET_R, GROOVE_W).extrude(GROOVE_D)
    body = body.cut(grooves)
    posts = cq.Workplane("XY").workplane(offset=FLOOR - GROOVE_D).pushPoints(post_points()) \
        .circle(POST_D / 2).extrude(POCKET_D + GROOVE_D)
    return body.union(posts)


def wick_a() -> cq.Workplane:
    """VC-103 존 A: 포켓 바닥 윅 (Rev B 0.30), 기둥 둘레."""
    w = pocket_sketch(POCKET, POCKET_R, FLOOR, WICK_A)
    holes = cq.Workplane("XY").workplane(offset=FLOOR - 0.01).pushPoints(post_points()) \
        .circle(POST_D / 2).extrude(WICK_A + 0.02)
    return w.cut(holes)


def wick_b() -> cq.Workplane:
    """VC-103 존 B: 포켓 옆벽 귀환 경로 0.30."""
    z0, h = FLOOR + WICK_A, POCKET_D - WICK_A - WICK_C
    outer = pocket_sketch(POCKET, POCKET_R, z0, h)
    inner = pocket_sketch(POCKET - 2 * WICK_B, POCKET_R - WICK_B, z0 - 0.01, h + 0.02)
    return outer.cut(inner)


def wick_c() -> cq.Workplane:
    """VC-103 존 C: 뚜껑 아래 응축 윅 0.20, 기둥 랜드 Ø2.6 과 주입구 노출."""
    z0 = Z_LID - WICK_C
    w = pocket_sketch(POCKET, POCKET_R, z0, WICK_C)
    holes = cq.Workplane("XY").workplane(offset=z0 - 0.01).pushPoints(post_points()) \
        .circle(WICK_C_HOLE / 2).extrude(WICK_C + 0.02)
    port = cq.Workplane("XY").workplane(offset=z0 - 0.01).center(*PORT_XY).circle(1.0).extrude(WICK_C + 0.02)
    return w.cut(holes).cut(port)


def lid() -> cq.Workplane:
    """VC-102 뚜껑: 1.0 판, 주입구 Ø1.2 + 카운터보어 Ø3.2 × 0.30."""
    body = cq.Workplane("XY").workplane(offset=Z_LID).rect(W, W).extrude(LID_T)
    bore = cq.Workplane("XY").workplane(offset=Z_LID - 0.01).center(*PORT_XY).circle(PORT_BORE / 2).extrude(LID_T + 0.02)
    cb = cq.Workplane("XY").workplane(offset=Z_SOLDER - PORT_CB_H).center(*PORT_XY).circle(PORT_CB_D / 2) \
        .extrude(PORT_CB_H + 0.01)
    return body.cut(bore).cut(cb)


def pinch_off() -> cq.Workplane:
    """VC-205 핀치오프 관 — 압착·절단·접은 뒤 상태 (스텁 + 납작한 탭)."""
    stub = cq.Workplane("XY").workplane(offset=Z_SOLDER - PORT_CB_H).center(*PORT_XY) \
        .circle(TUBE_OD / 2).circle(TUBE_ID / 2).extrude(PORT_CB_H + 0.1)
    tab = cq.Workplane("XY").workplane(offset=Z_SOLDER + 0.1).center(PORT_XY[0] + 0.7, PORT_XY[1]) \
        .rect(4.2, 3.4).extrude(1.0).edges("|Z").fillet(0.8)
    return stub.union(tab)


def solder() -> cq.Workplane:
    """VC-207 Sn-5Sb 프리폼 0.1, 핀치오프 자리 Ø9."""
    p = cq.Workplane("XY").workplane(offset=Z_SOLDER).rect(W, W).extrude(SOLDER_T)
    return p.cut(cq.Workplane("XY").workplane(offset=Z_SOLDER - 0.01).center(*PORT_XY).circle(SOLDER_HOLE / 2)
                 .extrude(SOLDER_T + 0.02))


def fin_stack() -> cq.Workplane:
    """VC-201 Rev B: 바닥 2.0 + 핀 32 × t0.30 @2.0 × 높이 20, 릴리프 Ø7 × 1.6."""
    body = cq.Workplane("XY").workplane(offset=Z_FIN_BASE).rect(W, W).extrude(FIN_BASE)
    x0 = -(FIN_N - 1) * FIN_PITCH / 2
    fins = cq.Workplane("XY").workplane(offset=Z_FINS - 0.01) \
        .pushPoints([(x0 + k * FIN_PITCH, 0) for k in range(FIN_N)]).rect(FIN_T, W).extrude(FIN_H + 0.01)
    body = body.union(fins)
    relief = cq.Workplane("XY").workplane(offset=Z_FIN_BASE - 0.01).center(*PORT_XY) \
        .circle(RELIEF_D / 2).extrude(RELIEF_H + 0.01)
    return body.cut(relief)


@dataclass(frozen=True)
class Part:
    key: str
    dwg: str
    name: str
    material: str
    color: tuple          # RGB 0–1
    build: object


PARTS = [
    Part("base", "VC-101", "챔버 바닥", "Cu C1100 OFHC", (0.80, 0.50, 0.30), base),
    Part("wick_a", "VC-103 A", "소결 윅 존 A (바닥 0.30)", "Cu 분말 45–75 µm", (0.93, 0.66, 0.38), wick_a),
    Part("wick_b", "VC-103 B", "소결 윅 존 B (옆벽 0.30)", "Cu 분말 45–75 µm", (0.93, 0.66, 0.38), wick_b),
    Part("wick_c", "VC-103 C", "소결 윅 존 C (뚜껑 0.20)", "Cu 분말 45–75 µm", (0.93, 0.66, 0.38), wick_c),
    Part("lid", "VC-102", "챔버 뚜껑", "Cu C1100 OFHC", (0.84, 0.55, 0.34), lid),
    Part("pinch_off", "VC-205", "핀치오프 관 (접은 상태)", "Cu C1100", (0.72, 0.45, 0.28), pinch_off),
    Part("solder", "VC-207", "땜납 프리폼", "Sn-5Sb", (0.62, 0.64, 0.66), solder),
    Part("fin_stack", "VC-201 B", "핀 스택 (Ni 도금 바닥)", "Al 1100-H14", (0.78, 0.80, 0.83), fin_stack),
]


def build_all() -> dict[str, cq.Workplane]:
    return {p.key: p.build() for p in PARTS}
