"""SI-100 부품 상세도 (A3, 7장): 치수·공차·용접 기호·절단 목록.

실행: python -m si100_drawings.parts  →  output/si100/SI-100_parts_RevA1.pdf
치수는 design.py 에서 가져오며, 본 도면 세트(SI-100-000~400) Rev A1 과 짝을 이룬다.
"""

from __future__ import annotations

import math
from pathlib import Path

from matplotlib.backends.backend_pdf import PdfPages

from . import design as D
from .drawlib import BOLD, FILL, INK, MED, THIN, Sheet
from .make import tube_x

OUT = Path("output/si100")
TOTAL = 7
PROJECT = "SI-100 태양열 흡착식 제빙기 · 부품 상세도"
STEEL = "#cfd5dc"
COPPER = "#e8c9a8"
ALU = "#dfe4ea"


def sheet(n, title, subtitle, dwg, scale):
    return Sheet(n, TOTAL, title, subtitle, dwg, scale, project=PROJECT)


# ── 절단 목록 (마스터) ──────────────────────────────────────
# (부품번호, 품명, 재질, 소재 규격, 절단·가공 치수, 수량/대, 비고)
CUT_LIST = [
    ("111", "흡착관 몸통", "SUS304", "용접관 Ø50.8×0.8 (ASTM A269)", f"L {D.TUBE_LEN:.0f} ±0.5", 18, "끝단 직각 0.2"),
    ("112", "끝판 (하단, 막힘)", "SUS304", "판 t1.5", "Ø49.0 −0.1/0", 18, "레이저 컷"),
    ("113", "끝판 (상단, 스텁 구멍)", "SUS304", "판 t1.5", "Ø49.0, 구멍 Ø12.8, 홈 Ø16.2×0.5", 18, "선반 홈 가공"),
    ("114", "증기 스텁", "SUS304", "관 Ø12.7×0.9", f"L {D.STUB_LEN} ±0.2", 18, "양끝 버 제거"),
    ("116", "증기 통로 금속망 관", "SUS316L", "10 µm 소결망 관 Ø16", "L 1 037 ±0.5", 18, "하단 압착 봉합"),
    ("117", "스페이서 슬리브", "SUS304", "다공판 t0.5 (Ø3 @5)", "Ø48.6 × L18.5", 36, "말아서 점용접"),
    ("118", "필터 디스크", "SUS316L", "10 µm 소결판 t0.5", "Ø16.0 −0.05", 18, "구매품"),
    ("115", "헤더", "SUS304", "관 Ø42.4×1.5", f"L {D.HEADER_LEN:.0f} ±0.5, 구멍 Ø12.8 × 18", 1, "SI-100-115"),
    ("115A", "헤더 끝판", "SUS304", "판 t2.0", "Ø39.3 −0.1/0, 구멍 Ø25.5 / Ø19.2", 2, "좌/우 1개씩"),
    ("115B", "헤더 포트관 1\"", "SUS304", "관 Ø25.4×1.2", f"L {D.PORT_LEN:.0f}", 1, "밤 증기 (V1 쪽)"),
    ("115C", "헤더 포트관 3/4\"", "SUS304", "관 Ø19.05×1.0", f"L {D.PORT_LEN:.0f}", 1, "낮 증기 (응축기 쪽)"),
    ("121", "프레임 측판 (긴 쪽)", "Al 5052-H32", "판 t2.0 절곡 ㄷ채널", "170 × 30 × 30, L1 150", 2, "포트 구멍 Ø45 1개씩"),
    ("122", "프레임 측판 (짧은 쪽)", "Al 5052-H32", "판 t2.0 절곡 ㄷ채널", "170 × 30 × 30, L1 096", 2, ""),
    ("123", "뒷판", "Al 1050-H14", "판 t1.0", "1 096 × 1 146", 1, "댐퍼 개구 900×80 × 2"),
    ("124", "유리 누름대", "Al 6063-T5", "평철 30×3", "L1 150 × 2, L1 096 × 2", 4, ""),
    ("125", "흡착관 받침대", "Al 6063-T5", "평철 40×5", "L1 096, R25.6 홈 × 18", 2, "세라믹 섬유 테이프"),
    ("126", "모서리 브래킷", "Al 6063-T5", "앵글 40×40×3", "L150", 4, ""),
    ("127", "댐퍼 플랩", "Al 1050-H14", "판 t1.5", "920 × 100", 2, "힌지 + 왁스 액추에이터"),
    ("128", "복층 유리", "저철분 강화유리", "4 + 공기 12 + 4", "1 090 × 1 140 −2/0", 1, "구매품, 모서리 연마"),
    ("129", "단열재", "미네랄울 128 kg/m³", "보드 50t", "1 092 × 1 142", 1, "흡착관 받침 위치 따냄"),
    ("201", "응축기 직관", "Cu C1220-O", "관 Ø15.88×0.8", "L 945 ±1, 양끝 확관 12", 10, ""),
    ("202", "리턴 벤드 5/8\"", "Cu C1220", "180° CLR 20", "표준품", 9, "구매품"),
    ("203", "판핀", "Al 1050-O", "판 t0.3", "80 × 420, 칼라 구멍 × 10", 150, "프레스"),
    ("204", "관판", "Al 5052-H32", "판 t1.5", "100 × 440, 구멍 Ø16.2 × 10", 2, ""),
    ("205", "레듀서", "Cu C1220", "5/8\"→3/4\", 5/8\"→3/8\"", "표준품", 2, "구매품"),
    ("211", "수액기 동체", "SUS304", "관 Ø219.1×2.0", "L 300 ±0.5", 1, "끝단 직각 0.3"),
    ("212", "수액기 끝판", "SUS304", "판 t6", "Ø215.0 −0.1/−0.2", 2, "3 mm 안으로 삽입"),
    ("213", "수액기 포트관", "SUS304", "Ø9.53×0.9 / Ø6.35×0.9", "L40", 4, "3/8\" 1, 1/4\" 3"),
    ("214", "관형 액면계", "붕규산 유리", "Ø16 × L250", "진공용 압축 피팅 2개", 1, "구매품"),
    ("301", "증발기 면판", "SUS304", "판 t2.0", "600 × 400, 구멍 Ø8.2 × 54", 2, "레이저 컷"),
    ("302", "증발기 띠판 (긴)", "SUS304", "판 t2.0", "600 × 46", 2, ""),
    ("303", "증발기 띠판 (짧은)", "SUS304", "판 t2.0", "396 × 46", 2, ""),
    ("304", "지지봉", "SUS304", "환봉 Ø8", "L 50.0 ±0.1", 54, "양끝 면취 C0.5"),
    ("305", "비말 방지판", "SUS304", "판 t1.5", "120 × 35, 90° 절곡", 1, ""),
    ("306", "증발기 포트관", "SUS304", "Ø25.4×1.2 / Ø6.35×0.9", "L60", 2, "1\" 1, 1/4\" 1"),
    ("307", "얼음 몰드 U판", "SUS304 (식품용)", "판 t0.8", "560 × 785 전개", 2, "2회 절곡"),
    ("308", "얼음 몰드 측판", "SUS304 (식품용)", "판 t0.8", "26.6 × 380", 4, ""),
    ("501", "가대 앞다리", "Al 6063-T5", "각관 □40×40×3", "L1 300", 2, ""),
    ("502", "가대 뒷다리 상부", "Al 6063-T5", "각관 □40×40×3", "L1 250, 핀 구멍 Ø10 @50 × 8", 2, "경사 조정"),
    ("503", "가대 뒷다리 슬리브", "Al 6063-T5", "각관 □46×46×3", "L700, 핀 구멍 Ø10", 2, ""),
    ("504", "가로대", "Al 6063-T5", "각관 □40×40×3", "L1 100", 4, ""),
    ("505", "대각 보강", "Al 6063-T5", "앵글 40×40×3", "L1 170 (현장 맞춤)", 2, ""),
    ("506", "응축기·수액기 선반", "Al 6063-T5", "앵글 40×40×3", "L1 100", 3, ""),
    ("507", "발판", "Al 6061-T6", "판 t8", "150 × 150, 앵커 구멍 Ø12 × 4", 4, ""),
    ("601", "밤 증기관 1\"", "SUS304", "관 Ø25.4×1.2", "L2 550 (현장 맞춤 +100)", 1, "PU 단열 19t"),
    ("602", "낮 증기관 3/4\"", "SUS304", "관 Ø19.05×1.0", "L1 600 (현장 맞춤 +100)", 1, ""),
    ("603", "응축액관 3/8\"", "SUS304", "관 Ø9.53×0.9", "L400", 1, ""),
    ("604", "액 배출관 1/4\"", "SUS304", "관 Ø6.35×0.9", "L1 050", 1, "V2 포함"),
    ("605", "맞대기 용접 엘보 90°", "SUS304", "1\" × 4, 3/4\" × 4, 3/8\" × 2, 1/4\" × 2", "표준품", 12, "구매품"),
]


# ════════════════════════════════════════════════════════════
# P1. 흡착관 부품 111~118
# ════════════════════════════════════════════════════════════
def sheet_tube_parts(pdf):
    s = sheet(1, "흡착관 부품", "111 몸통 · 112/113 끝판 · 114 스텁 · 116 금속망 관 · 117 스페이서 · 118 필터",
              "SI-100-111~118", "1:2, 1:1, 2:1, 4:1")
    # 111 몸통 1:2, 양끝만
    S, yc = 0.5, 250.0
    s.heading(70, 282, "111 흡착관 몸통", "1:2 · 가운데 생략")
    r = D.TUBE_OD / 2 * S
    for x0 in (20.0, 82.0):
        s.rect(x0, yc - r, 40, 2 * r, lw=MED, fill=STEEL)
        s.rect(x0, yc - r + D.TUBE_T * S * 2, 40, 2 * r - 4 * D.TUBE_T * S, lw=THIN, fill="white")
    for xb in (63.0, 79.0):
        s.line(xb, yc - 16, xb, yc + 16, lw=THIN, ls=(0, (3, 1.5)))
    s.centerline(16, yc, 126, yc)
    s.dim_h(20, 122, yc + r + 8, yc + r, f"{D.TUBE_LEN:.0f} ±0.5")
    s.dim_v(yc - r, yc + r, 16, 20, f"Ø{D.TUBE_OD}")
    s.text(70, yc - r - 6, f"두께 {D.TUBE_T} · 진직도 1.0 / 1 000 · 끝단 직각 0.2 · 안쪽 버 제거", size=4.8, ha="center")

    # 112 끝판 1:1
    s.heading(165, 282, "112 / 113 끝판", "1:1 정면")
    cx, cy = 155.0, 240.0
    s.circle(cx, cy, 49.0 / 2, lw=MED, fill=STEEL)
    s.centerline(cx - 30, cy, cx + 30, cy)
    s.centerline(cx, cy - 30, cx, cy + 30)
    s.dim_h(cx - 24.5, cx + 24.5, cy - 32, cy - 24.5, "Ø49.0 −0.1/0", above=False)
    s.text(cx, cy + 28, "112 (막힘)", size=5, ha="center", weight="bold")
    cx2 = 205.0
    s.circle(cx2, cy, 49.0 / 2, lw=MED, fill=STEEL)
    s.circle(cx2, cy, 16.2 / 2, lw=THIN, ls=(0, (2, 1)))
    s.circle(cx2, cy, 12.8 / 2, lw=MED, fill="white")
    s.centerline(cx2 - 30, cy, cx2 + 30, cy)
    s.centerline(cx2, cy - 30, cx2, cy + 30)
    s.text(cx2, cy + 28, "113 (스텁 구멍)", size=5, ha="center", weight="bold")
    s.leader(cx2 + 6.4, cy - 2, cx2 + 30, cy - 18, "Ø12.8 +0.1/0 관통", size=4.6)
    s.leader(cx2 - 8.1 * 0.7, cy + 8.1 * 0.7, cx2 + 30, cy + 18, "Ø16.2 +0.1/0 × 0.5 깊이 (안쪽 면)", size=4.6)
    s.text(180, cy - 38, "판 두께 1.5 · 평탄도 0.1 · 중심 동심도 Ø0.1", size=4.8, ha="center")

    # 용접 상세 4:1 (상단 끝)
    S4, ox, oy = 4.0, 300.0, 178.0
    s.heading(352, 282, "상세 W1 — 상단 끝 용접", "4:1 · 관 벽 쪽 절반")
    # 관 벽 (오른쪽이 관 바깥 끝)
    s.rect(ox, oy + 17 * S4 - D.TUBE_T * S4, 14 * S4, D.TUBE_T * S4, lw=MED, fill=STEEL, hatch="////")
    # 끝판: 관 끝에서 1.0 안쪽
    capx = ox + (14 - 1.0 - D.CAP_T) * S4
    s.rect(capx, oy, D.CAP_T * S4, (17 - D.TUBE_T) * S4, lw=MED, fill=STEEL, hatch="\\\\\\\\")
    # 스텁
    s.rect(capx, oy + 5.45 * S4, (D.CAP_T + 8) * S4, 0.9 * S4, lw=MED, fill=STEEL)
    s.rect(capx, oy - 0.1 * S4, (D.CAP_T + 8) * S4, 0.9 * S4, lw=MED, fill=STEEL)
    # 필터 디스크 (홈 안) + 금속망 관
    s.rect(capx - 0.5 * S4, oy - 0.0, 0.5 * S4, 8.1 * S4, lw=THIN, fill="#9aa4b1")
    s.rect(ox, oy + 7.6 * S4, (14 - 1.0 - D.CAP_T - 0.5) * S4, 0.4 * S4, lw=THIN, fill="#9aa4b1")
    s.centerline(ox - 4, oy, ox + 24 * S4 * 0.5 + 40, oy)
    s.text(ox + 2, oy - 3, "관 중심선", size=4.4, color="#6b7686")
    s.weld(capx + D.CAP_T * S4 + 0.2, oy + (17 - D.TUBE_T) * S4 - 0.5, ox + 66, oy + 80, "fillet", "a0.8",
           "141 ER308L", all_round=True)
    s.weld(capx + D.CAP_T * S4 + 0.3, oy + 6.6 * S4, ox + 72, oy + 46, "fillet", "a1.0", "141 ER308L", all_round=True)
    s.dim_h(capx + D.CAP_T * S4, ox + 14 * S4, oy + 17 * S4 + 4, oy + 17 * S4, "1.0")
    s.text(ox + 2, oy + 30, "필터 118", size=4.6)
    s.text(ox + 2, oy + 23, "금속망 관 116", size=4.6)

    # 114, 116, 117, 118
    s.heading(70, 205, "114 증기 스텁", "2:1")
    sx, sy = 30.0, 182.0
    s.rect(sx, sy - 6.35 * 2, D.STUB_LEN * 2, 12.7 * 2, lw=MED, fill=STEEL)
    s.rect(sx, sy - 5.45 * 2, D.STUB_LEN * 2, 10.9 * 2, lw=THIN, fill="white")
    s.dim_h(sx, sx + D.STUB_LEN * 2, sy + 16, sy + 12.7, f"{D.STUB_LEN} ±0.2")
    s.dim_v(sy - 12.7, sy + 12.7, sx - 3, sx, "Ø12.7")
    s.text(sx + D.STUB_LEN, sy - 17, "두께 0.9 · 양끝 직각 0.1", size=4.6, ha="center")

    s.heading(190, 192, "116 금속망 관 · 117 스페이서 · 118 필터", "1:4 / 1:1")
    gx, gy = 135.0, 170.0
    s.rect(gx, gy - 2, 1037 / 4 * 0.42, 4, lw=MED, fill="#eef1f5", hatch="....")
    s.text(gx + 55, gy + 6, "116: Ø16 × 1 037 ±0.5 (도시 축소), 하단 납작 압착 후 저항 봉합", size=4.6, ha="center")
    s.rect(gx + 125, gy - 12, 9.25, 24.3, lw=MED, fill=STEEL, hatch="oo")
    s.text(gx + 138, gy + 8, "117: Ø48.6 × 18.5, t0.5 다공판", size=4.6)
    s.text(gx + 138, gy + 2, "구멍 Ø3 @5 (개공률 ≥ 30 %)", size=4.6)
    s.circle(gx + 129.6, gy - 22, 8, lw=MED, fill="#9aa4b1")
    s.text(gx + 140, gy - 22, "118: Ø16.0 −0.05, t0.5, 10 µm", size=4.6)

    y = s.table(14, 150, [14, 52, 34, 26, 104], [
        ["No", "품명", "재질", "수량/대", "관리 치수"],
        ["111", "흡착관 몸통", "SUS304", "18", f"L{D.TUBE_LEN:.0f} ±0.5, 진직도 1.0/1 000"],
        ["112", "끝판 (하단)", "SUS304 t1.5", "18", "Ø49.0 −0.1/0 — 관 안에 1.0 들여 삽입"],
        ["113", "끝판 (상단)", "SUS304 t1.5", "18", "구멍 Ø12.8 +0.1/0, 홈 Ø16.2×0.5"],
        ["114", "증기 스텁", "SUS304", "18", f"L{D.STUB_LEN} ±0.2 — 끝판 관통 1.5 + 노출 25 + 헤더 2.0"],
        ["116", "금속망 관", "SUS316L 10 µm", "18", "L1 037 ±0.5 — 끝판 사이 전체 길이"],
        ["117", "스페이서 슬리브", "SUS304 t0.5", "36", "L18.5 — 링 10개를 1 000 구간에 고정"],
        ["118", "필터 디스크", "SUS316L 10 µm", "18", "113 홈에 끼움, 용접 금지"],
    ], title="부품표 — 흡착관 1개당 ×18", aligns=["center", "left", "left", "center", "left"], size=4.8)
    s.table(14, y - 5, [40, 190], [
        ["용접", "사양"],
        ["공정", "ISO 4063-141 (TIG), 용가재 ER308L Ø0.8, 백실드 Ar 99.99 %"],
        ["W1-a 몸통–끝판", "필렛 a0.8 전둘레, 끝판은 관 끝에서 1.0 안쪽 — 링 온도 < 150 °C (구리 냉각 지그)"],
        ["W1-b 끝판–스텁", "필렛 a1.0 전둘레 (바깥 면). 스텁은 끝판 안쪽 면과 같은 높이"],
        ["검사", "전수 He 누설 < 1×10⁻⁹ Pa·m³/s (SI-100-400 공정 7)"],
    ], aligns=["left", "left"], size=4.8)
    s.notes(250, 136, "노트", [
        "일반 공차 ISO 2768-mK. 단위 mm.",
        ["조립 순서: 116 + 118 → 113 / 117 → 링 10개 → 117 → 112,", "건조 N₂ 글러브 박스 안에서."],
        "탄화수소(절삭유) 잔류 금지 — 가공 후 탈지 (SI-100-400 공정 2).",
        "용접 비드 안쪽 돌출 ≤ 0.5 — 링 삽입 간섭 방지.",
    ], width=160, size=4.8, gap=4.0)
    s.save(pdf)


# ════════════════════════════════════════════════════════════
# P2. 헤더 115 + 흡착관 조립 용접
# ════════════════════════════════════════════════════════════
def sheet_header(pdf):
    s = sheet(2, "헤더 · 흡착관 조립", "115 헤더 · 115A 끝판 · 115B/C 포트관 · 스텁 용접 / 흡착관 18개 조립 공차",
              "SI-100-115", "1:5, 1:1, 1:10")
    S, x0, yc = 0.2, 40.0, 245.0
    s.heading(150, 282, "115 헤더 — 정면", "1:5 · 아래쪽에 스텁 구멍 18개")
    L = D.HEADER_LEN * S
    r = D.HEADER_OD / 2 * S
    s.rect(x0, yc - r, L, 2 * r, lw=MED, fill=STEEL)
    s.rect(x0 - D.PORT_LEN * S, yc - 25.4 / 2 * S, D.PORT_LEN * S, 25.4 * S, lw=MED, fill=STEEL)
    s.rect(x0 + L, yc - 19.05 / 2 * S, D.PORT_LEN * S, 19.05 * S, lw=MED, fill=STEEL)
    holes = [52.5 + 55 * i for i in range(D.N_TUBES)]
    for hx in holes:
        s.line(x0 + hx * S, yc - r, x0 + hx * S, yc - r - 2, lw=MED)
    s.centerline(x0 - 20, yc, x0 + L + 20, yc)
    s.dim_h(x0, x0 + L, yc + r + 8, yc + r, f"{D.HEADER_LEN:.0f} ±0.5")
    s.dim_h(x0, x0 + holes[0] * S, yc - r - 8, yc - r, "52.5", above=False)
    s.dim_h(x0 + holes[0] * S, x0 + holes[-1] * S, yc - r - 16, yc - r, "17 × 55 = 935 (누적 ±0.2)", above=False)
    s.dim_h(x0 - D.PORT_LEN * S, x0, yc + r + 8, yc + 2.5, f"{D.PORT_LEN:.0f}")
    s.text(x0 - D.PORT_LEN * S, yc - 9, "115B 1\" (밤 증기)", size=4.6)
    s.text(x0 + L + D.PORT_LEN * S, yc - 9, "115C 3/4\" (낮 증기)", size=4.6, ha="right")
    s.text(x0 + L / 2, yc - r - 24, "구멍 Ø12.8 +0.1/0 × 18, 위치 X = 52.5 + 55 (i − 1), 개별 ±0.1", size=4.8, ha="center")

    # 단면 B-B 1.5:1 (스텁은 아래로)
    S2, cx, cy = 1.0, 340.0, 245.0
    s.heading(cx + 10, 282, "단면 B–B (스텁 구멍)", "1:1 · 스텁은 헤더 아래")
    R = D.HEADER_OD / 2 * S2
    s.circle(cx, cy, R, lw=MED, fill=STEEL)
    s.circle(cx, cy, (D.HEADER_OD / 2 - D.HEADER_T) * S2, lw=THIN, fill="white")
    sw = 12.7 / 2 * S2
    s.rect(cx - sw, cy - R - 25 * S2, 2 * sw, 25 * S2 + 2.0 * S2, lw=MED, fill=STEEL)
    s.rect(cx - sw + 0.9 * S2, cy - R - 25 * S2, 2 * sw - 1.8 * S2, 25 * S2 + 2.0 * S2, lw=THIN, fill="white")
    s.centerline(cx - 42, cy, cx + 42, cy)
    s.centerline(cx, cy - R - 42, cx, cy + 40)
    s.dim_h(cx - R, cx + R, cy + R + 6, cy + R, f"Ø{D.HEADER_OD} × {D.HEADER_T}")
    s.dim_v(cy - R - 25 * S2, cy - R, cx - sw - 6, cx - sw, "25 노출")
    s.weld(cx + sw, cy - R - 0.5, cx + 18, cy - R - 12, "fillet", "a1.0", "141 ER308L", all_round=True)
    s.text(cx + 10, cy - R - 22, "스텁 114 아래쪽에서 2.0 삽입", size=4.6)
    s.text(cx + 10, cy - R - 27, "(벽 1.5 + 0.5)", size=4.6)

    # 끝판 1:1
    ex, ey = 290.0, 160.0
    s.heading(ex + 30, 196, "115A 헤더 끝판 × 2", "1:1")
    for k, (hole, lab) in enumerate(((25.5, "좌: 구멍 Ø25.5 (1\")"), (19.2, "우: 구멍 Ø19.2 (3/4\")"))):
        x = ex + k * 60
        s.circle(x, ey, 39.3 / 2, lw=MED, fill=STEEL)
        s.circle(x, ey, hole / 2, lw=MED, fill="white")
        s.text(x, ey - 25, lab, size=4.6, ha="center")
    s.text(ex + 30, ey + 23, "Ø39.3 −0.1/0, t2.0 — 헤더 끝에서 1.5 안쪽, 필렛 a1.5", size=4.6, ha="center")

    # 흡착관 조립 1:10
    S3, ax, ay = 0.1, 30.0, 120.0
    s.heading(95, 205, "흡착관 18개 + 헤더 조립", "1:10 · 용접 지그 기준면 A")
    for i in range(D.N_TUBES):
        x = tube_x(i) - D.HEADER_X0 + 0
        s.rect(ax + (x - D.TUBE_OD / 2) * S3, ay, D.TUBE_OD * S3, 49, lw=THIN, fill=FILL)
        s.line(ax + x * S3, ay + 49, ax + x * S3, ay + 51.5, lw=0.6)
    s.rect(ax, ay + 51.5, D.HEADER_LEN * S3, D.HEADER_OD * S3, lw=MED, fill="white")
    s.text(ax + 106, ay + 25, "관 길이 축약 도시", size=4.4, color="#6b7686")
    s.line(ax - 5, ay, ax + D.HEADER_LEN * S3 + 5, ay, lw=MED)
    s.text(ax - 6, ay, "A", size=7, ha="right", weight="bold")
    s.text(ax + 52, ay - 6, "흡착관 하단 끝 정렬 ±1.0 (기준면 A) · 관 평행도 1.0 · 관 간격 55 ±0.3", size=4.6, ha="center")

    s.table(14, 100, [44, 70, 50, 66], [
        ["항목", "기준", "공차", "검사"],
        ["헤더 길이", f"{D.HEADER_LEN:.0f}", "±0.5", "줄자"],
        ["스텁 구멍 위치", "52.5 + 55 (i − 1)", "개별 ±0.1, 누적 ±0.2", "지그 핀 게이지"],
        ["헤더 진직도", "—", "1.0 / 전장", "정반"],
        ["끝판–헤더 용접", "필렛 a1.5 전둘레", "—", "PT (침투 탐상)"],
        ["포트관–끝판 용접", "필렛 a1.2 전둘레", "—", "PT"],
        ["조립 후 누설", "He < 1×10⁻⁹ Pa·m³/s", "접합부별", "질량분석"],
    ], title="관리 특성", aligns=["left", "left", "left", "left"], size=4.8)
    s.notes(250, 128, "노트", [
        "용접 순서: 끝판·포트관 → 스텁 18개 (중앙에서 바깥 방향, 열변형 분산).",
        "스텁 구멍은 헤더 바닥 정중앙선 위. 구멍 가공 후 안쪽 버 제거.",
        ["헤더는 수평 설치 (Rev A1). 낮에는 가장 뜨거운 곳이라", "응축액이 고이지 않는다."],
        "흡착관 끝판(113) 용접 후 스텁을 헤더에 삽입 → 지그 고정 → 용접.",
    ], width=160, size=4.8, gap=4.0)
    s.save(pdf)


# ════════════════════════════════════════════════════════════
# P3. 프레임 부품 121~129
# ════════════════════════════════════════════════════════════
def sheet_frame(pdf):
    s = sheet(3, "집열기 프레임 부품", "121/122 측판 채널 · 123 뒷판 · 124 누름대 · 125 받침대 · 127 댐퍼 · 128 유리",
              "SI-100-121~129", "1:2, 1:10")
    # 채널 단면 1:2
    S, ox, oy = 0.5, 26.0, 170.0
    s.heading(45, 282, "121/122 채널 단면", "1:2")
    t = D.FRAME_T * S
    s.rect(ox, oy, t, D.FRAME_D * S, lw=MED, fill=ALU)
    s.rect(ox, oy, 30 * S, t, lw=MED, fill=ALU)
    s.rect(ox, oy + D.FRAME_D * S - t, 30 * S, t, lw=MED, fill=ALU)
    s.dim_v(oy, oy + D.FRAME_D * S, ox - 4, ox, f"{D.FRAME_D:.0f}")
    s.dim_h(ox, ox + 30 * S, oy + D.FRAME_D * S + 5, oy + D.FRAME_D * S, "30")
    s.text(ox + 18, oy + 6, "t2.0, 안쪽 R2", size=4.6)
    s.text(ox + 18, oy + D.FRAME_D * S - 6, "유리 쪽", size=4.6)
    s.text(ox + 18, oy + 2, "뒷면", size=4.6)

    # 121 정면 1:10
    S2, x0, y0 = 0.1, 80.0, 245.0
    s.heading(140, 282, "121 측판 (긴 쪽) × 2", "1:10 · 웨브 면")
    s.rect(x0, y0, D.FRAME_H * S2, D.FRAME_D * S2, lw=MED, fill=ALU)
    hx, hy = x0 + D.HEADER_Y * S2, y0 + D.TUBE_DEPTH * S2
    s.circle(hx, hy, 45 / 2 * S2, lw=MED, fill="white")
    s.dim_h(x0, x0 + D.FRAME_H * S2, y0 + D.FRAME_D * S2 + 6, y0 + D.FRAME_D * S2, f"{D.FRAME_H:.0f}")
    s.dim_h(x0, hx, y0 - 6, y0, f"{D.HEADER_Y:.1f}", above=False)
    s.leader(hx, hy, hx + 10, y0 + 30, f"Ø45 (포트 + 단열 그로밋), 뒷면에서 {D.TUBE_DEPTH:.1f}", size=4.6)
    s.text(x0, y0 - 14, "좌측판: 115B 1\" 통과 · 우측판: 115C 3/4\" 통과 · 리벳 구멍 Ø4.9 @100", size=4.6)
    s.rect(x0, y0 - 38, 1096 * S2, D.FRAME_D * S2, lw=MED, fill=ALU)
    s.text(x0 + 55, y0 - 43, "122 측판 (짧은 쪽) × 2 — L1 096, 구멍 없음", size=4.6, ha="center")

    # 123 뒷판 1:10
    bx, by = 270.0, 160.0
    s.heading(bx + 55, 282, "123 뒷판", "1:10 · 댐퍼 개구 2곳")
    s.rect(bx, by, 109.6, 114.6, lw=MED, fill=ALU)
    for yb in (60.0, 1006.0):
        s.rect(bx + 98 * S2, by + yb * S2, 90.0, 8.0, lw=MED, fill="white")
    s.dim_h(bx, bx + 109.6, by - 6, by, "1 096", above=False)
    s.dim_v(by, by + 114.6, bx - 4, bx, "1 146")
    s.dim_h(bx + 9.8, bx + 99.8, by + 6 + 8, by + 14, "900")
    s.text(bx + 55, by + 100.6 + 9, "상부 배기 900×80 (y 1 006)", size=4.4, ha="center")
    s.text(bx + 55, by + 2.2, "하부 흡기 900×80 (y 60)", size=4.4, ha="center")

    # 125 받침대 1:10 일부
    rx, ry = 80.0, 166.0
    s.heading(140, 190, "125 흡착관 받침대 × 2", "1:10 · y 300, 800 위치")
    s.rect(rx, ry, 109.6, 4.0, lw=MED, fill=ALU)
    for i in range(D.N_TUBES):
        cx = rx + (tube_x(i) - D.FRAME_T) * S2
        s.rect(cx - 2.2, ry + 3.0, 4.4, 1.0, lw=0, fill="white")
        s.line(cx - 2.2, ry + 4.0, cx - 2.2, ry + 3.0, lw=THIN)
        s.line(cx + 2.2, ry + 4.0, cx + 2.2, ry + 3.0, lw=THIN)
        s.line(cx - 2.2, ry + 3.0, cx + 2.2, ry + 3.0, lw=THIN)
    s.text(rx + 55, ry - 5, "평철 40×5, R25.6 반원 홈 × 18 (깊이 10), 첫 홈 중심 80.5, 피치 55 ±0.3", size=4.6, ha="center")

    s.table(14, 150, [16, 44, 50, 120], [
        ["No", "품명", "소재", "가공·조립"],
        ["121", "측판 (긴 쪽)", "Al 5052 t2.0 채널", f"L1 150, 포트 구멍 Ø45 @ {D.HEADER_Y:.1f}"],
        ["122", "측판 (짧은 쪽)", "Al 5052 t2.0 채널", "L1 096, 121 안쪽에 맞춤, 126 브래킷 리벳"],
        ["123", "뒷판", "Al 1050 t1.0", "1 096 × 1 146, 개구 900×80 × 2, 채널 아래 플랜지에 리벳"],
        ["124", "유리 누름대", "Al 6063 평철 30×3", "EPDM 개스킷 위 나사 M4 @150"],
        ["125", "흡착관 받침대", "Al 6063 평철 40×5", "세라믹 섬유 테이프 3t 감고 흡착관 지지"],
        ["126", "모서리 브래킷", "Al 앵글 40×40×3", "L150, 리벳 Ø4.8 × 6"],
        ["127", "댐퍼 플랩", "Al 1050 t1.5", "920 × 100, 피아노 힌지, 왁스 액추에이터 105 °C"],
        ["128", "복층 유리", "저철분 강화 4+12+4", "1 090 × 1 140 −2/0, 실리콘 2차 실링"],
        ["129", "단열재", "미네랄울 50t", "1 092 × 1 142, 받침대 자리 따냄"],
    ], title="프레임 부품표", aligns=["center", "left", "left", "left"], size=4.8)
    s.notes(250, 140, "노트", [
        "리벳: Al 블라인드 Ø4.8, 피치 100. 모서리는 실리콘 실링(빗물).",
        "유리 받침면(채널 위 플랜지) 평탄도 2.0 / 전장.",
        ["포트 구멍 Ø45 에는 EPDM 그로밋 + 단열 슬리브.", "증기관이 프레임에 닿지 않게 (열교)."],
        "배수 구멍 Ø6 × 2 (아래쪽 122 채널 바닥).",
    ], width=160, size=4.8, gap=4.0)
    s.save(pdf)


# ════════════════════════════════════════════════════════════
# P4. 응축기 부품 201~205
# ════════════════════════════════════════════════════════════
def sheet_condenser_parts(pdf):
    s = sheet(4, "응축기 부품", "201 직관 · 202 리턴 벤드 · 203 판핀 · 204 관판 · 205 레듀서 / 경납 지도",
              "SI-100-201~205", "1:3, 1:5, 2:1")
    S, fx, fy = 1 / 3, 30.0, 120.0
    s.heading(60, 282, "203 판핀 × 150", "1:3")
    s.rect(fx, fy, D.FIN_DEPTH * S, D.FIN_HEIGHT * S, lw=MED, fill=ALU)
    for i in range(D.COND_PASSES):
        s.circle(fx + 40 * S, fy + (30 + 40 * i) * S, 15.6 / 2 * S, lw=THIN, fill="white")
    s.dim_h(fx, fx + D.FIN_DEPTH * S, fy - 5, fy, "80", above=False)
    s.dim_v(fy, fy + D.FIN_HEIGHT * S, fx - 4, fx, "420")
    s.dim_v(fy + 30 * S, fy + 70 * S, fx + D.FIN_DEPTH * S + 4, fx + D.FIN_DEPTH * S, "40", left=False)
    s.dim_v(fy, fy + 30 * S, fx + D.FIN_DEPTH * S + 4, fx + D.FIN_DEPTH * S, "30", left=False)
    s.text(fx + 13, fy - 12, "칼라 구멍 Ø15.6, 칼라 높이 5.7", size=4.4, ha="center")

    tx = 95.0
    s.heading(tx + 17, 282, "204 관판 × 2", "1:3")
    s.rect(tx, fy - 10 * S, 100 * S, 440 * S, lw=MED, fill=ALU)
    for i in range(D.COND_PASSES):
        s.circle(tx + 50 * S, fy + (30 + 40 * i) * S, 16.2 / 2 * S, lw=THIN, fill="white")
    for (a, b) in ((10, 0), (90, 0), (10, 420), (90, 420)):
        s.circle(tx + a * S, fy + (b) * S, 6.5 / 2 * S, lw=THIN, fill="white")
    s.dim_h(tx, tx + 100 * S, fy - 15, fy - 10 * S, "100", above=False)
    s.text(tx + 17, fy + 150, "구멍 Ø16.2 × 10\n고정 Ø6.5 × 4", size=4.4, ha="center")

    # 201 직관 1:5
    px, py = 150.0, 255.0
    s.heading(250, 282, "201 직관 × 10", "1:5")
    L = 945 / 5
    s.rect(px, py - 1.6, L, 3.2, lw=MED, fill=COPPER)
    s.dim_h(px, px + L, py + 7, py + 1.6, "945 ±1")
    s.text(px + L / 2, py - 7, "Cu C1220-O Ø15.88×0.8 · 양끝 소켓 확관 ID 15.95 × 깊이 12", size=4.6, ha="center")
    # 202 리턴 벤드 1:1
    bx, by = 160.0, 210.0
    s.heading(185, 240, "202 리턴 벤드 × 9", "1:1 · 표준품")
    s.ax.add_patch(__import__("matplotlib").patches.Arc((bx + 20, by), 40, 40, theta1=270, theta2=90,
                                                       lw=4.5, color="#c99a6a"))
    s.line(bx, by + 20, bx + 20, by + 20, lw=4.5, color="#c99a6a")
    s.line(bx, by - 20, bx + 20, by - 20, lw=4.5, color="#c99a6a")
    s.dim_v(by - 20, by + 20, bx - 4, bx, "CLR 20 → 피치 40")
    # 경납 지도 1:10
    mx, my = 250.0, 150.0
    s.heading(320, 240, "경납 지도", "1:10 · 정면 · ● = 경납 이음")
    s.rect(mx, my, 90, 42, lw=THIN, fill="#f4f6f9")
    ys = [my + 3 + 4 * i for i in range(D.COND_PASSES)]
    for i, y in enumerate(ys):
        s.line(mx - 3, y, mx + 93, y, lw=0.8, color="#b0602a")
        for x in (mx - 3, mx + 93):
            s.circle(x, y, 0.6, lw=THIN, fill=INK)
    for i in range(D.COND_PASSES - 1):
        x = mx + 93 + 2 if i % 2 == 0 else mx - 3 - 2
        s.line(x, ys[D.COND_PASSES - 1 - i], x, ys[D.COND_PASSES - 2 - i], lw=0.8, color="#b0602a")
    s.text(mx + 45, my - 6, "이음 20곳 (벤드 9 × 2 + 입·출구 2)", size=4.6, ha="center")
    s.weld(mx + 93, ys[5], mx + 100, my + 60, "braze", "", "912 BCuP-5", all_round=True)

    s.table(14, 100, [16, 40, 58, 30, 86], [
        ["No", "품명", "소재", "수량", "가공"],
        ["201", "직관", "Cu C1220-O Ø15.88×0.8", "10", "L945 ±1, 확관 후 판핀에 기계 확관 (+0.3)"],
        ["202", "리턴 벤드", "5/8\" 180° CLR 20", "9", "표준품, 소켓에 12 삽입"],
        ["203", "판핀", "Al 1050-O t0.3", "150", "80×420, 칼라 높이 5.7 → 피치 6.0 자동"],
        ["204", "관판", "Al 5052-H32 t1.5", "2", "100×440, 핀 팩 양끝"],
        ["205", "레듀서", "5/8→3/4\", 5/8→3/8\"", "2", "입구(위)·출구(아래)"],
    ], title="응축기 부품표", aligns=["center", "left", "left", "center", "left"], size=4.8)
    s.notes(250, 100, "노트", [
        "판핀 150장 적층 → 직관 삽입 → 총알식 기계 확관 (핀–관 밀착).",
        "경납 912 (가스 토치), BCuP-5, N₂ 내부 퍼지 — 산화 스케일 금지.",
        "통로마다 1:100 내리막 (관판 구멍 위치로 확보). 냉매 쪽 시험 He.",
    ], width=160, size=4.8, gap=4.0)
    s.save(pdf)


# ════════════════════════════════════════════════════════════
# P5. 수액기 부품 211~214
# ════════════════════════════════════════════════════════════
def sheet_receiver(pdf):
    s = sheet(5, "수액기 부품 · 용접", "211 동체 · 212 끝판 · 213 포트관 · 214 액면계",
              "SI-100-211~214", "1:2, 4:1")
    S, x0, y0 = 0.4, 70.0, 128.0
    s.heading(115, 282, "단면 — 조립", "1:2.5")
    w, h = D.REC_OD * S, D.REC_H * S
    t = D.REC_T * S
    s.rect(x0, y0, t, h, lw=MED, fill=STEEL, hatch="////")
    s.rect(x0 + w - t, y0, t, h, lw=MED, fill=STEEL, hatch="////")
    for yy in (y0 + 3 * S, y0 + h - 3 * S - 6 * S):
        s.rect(x0 + t, yy, w - 2 * t, 6 * S, lw=MED, fill=STEEL, hatch="\\\\\\\\")
    # 포트
    s.rect(x0 + w * 0.3 - 2.4, y0 + h - 3 * S, 4.8, 22, lw=MED, fill=STEEL)
    s.rect(x0 + w * 0.5 - 1.6, y0 + 3 * S - 20, 3.2, 20, lw=MED, fill=STEEL)
    for yy in (15, 285):
        s.rect(x0 + w, y0 + yy * S - 1.6, 20, 3.2, lw=MED, fill=STEEL)
    s.rect(x0 + w + 20, y0 + 15 * S - 1.6, 8, 270 * S + 3.2, lw=MED, fill="#eaf6ff")
    s.dim_v(y0, y0 + h, x0 - 6, x0, f"{D.REC_H:.0f} ±0.5")
    s.dim_h(x0, x0 + w, y0 - 24, y0, f"Ø{D.REC_OD} × {D.REC_T}", above=False)
    s.dim_v(y0, y0 + 15 * S, x0 + w + 40, x0 + w + 20, "15", left=False)
    s.weld(x0 + t, y0 + 3 * S + 3, x0 - 40, y0 + 40, "fillet", "a3", "141 ER308L", all_round=True)
    s.weld(x0 + w * 0.3 + 2.4, y0 + h - 1.5 * S, x0 + w * 0.3 + 18, y0 + h + 14, "fillet", "a1.2", "141", all_round=True)
    s.weld(x0 + w, y0 + 285 * S + 1.6, x0 + w + 36, y0 + h - 10, "fillet", "a1.2", "141", all_round=True)
    s.text(x0 + w * 0.3 - 4, y0 + h + 20, "213 3/8\" 입구", size=4.6, ha="right")
    s.text(x0 + w * 0.5 + 3, y0 - 14, "213 1/4\" 배출 (중심)", size=4.6)
    s.text(x0 + w + 32, y0 + 70, "214 액면계", size=4.6)

    # 끝판 상세 4:1
    S4, dx, dy = 4.0, 270.0, 190.0
    s.heading(dx + 40, 282, "상세 — 끝판 삽입", "4:1")
    s.rect(dx, dy, D.REC_T * S4, 20 * S4 * 0.5, lw=MED, fill=STEEL, hatch="////")
    s.rect(dx + D.REC_T * S4, dy + 3 * S4, 18 * S4, 6 * S4, lw=MED, fill=STEEL, hatch="\\\\\\\\")
    s.dim_v(dy, dy + 3 * S4, dx - 5, dx, "3.0")
    s.dim_v(dy + 3 * S4, dy + 9 * S4, dx + 22 * S4 * 0.95, dx + 18 * S4, "t6", left=False)
    s.weld(dx + D.REC_T * S4, dy + 3 * S4, dx + 30, dy - 18, "fillet", "a3", "141 ER308L", all_round=True)
    s.text(dx + 10, dy + 50, "끝판 212 Ø215.0 −0.1/−0.2 를 동체 끝에서 3 안쪽으로 삽입,\n안쪽 모서리 필렛 a3 전둘레 (편면, 바깥에서)",
           size=4.6)

    s.table(14, 86, [16, 46, 54, 20, 94], [
        ["No", "품명", "소재", "수량", "치수"],
        ["211", "동체", "SUS304 Ø219.1×2.0", "1", "L300 ±0.5, 끝단 직각 0.3"],
        ["212", "끝판", "SUS304 t6", "2", "Ø215.0 −0.1/−0.2, 위 끝판에 Ø9.6 구멍, 아래 Ø6.5"],
        ["213", "포트관", "SUS304", "4", "3/8\" L40 × 1, 1/4\" L40 × 3 (배출 1, 액면계 2)"],
        ["214", "액면계", "붕규산 Ø16", "1", "L250, 진공용 메탈 페룰 압축 피팅"],
    ], title="수액기 부품표", aligns=["center", "left", "left", "center", "left"], size=4.8)
    s.notes(250, 140, "노트", [
        "용접 ISO 4063-141, ER308L, 백실드 Ar.",
        ["진공 용기: 외압 0.1 MPa / 내압 200 kPa(abs).", "끝판 t6 평판 — 처짐 확인 (≤ 0.3 at 진공)."],
        "액면계 포트 중심 높이 15 / 285 (동체 아래 끝 기준).",
        "용접 후 PT 전수 + He 누설 (SI-100-400 공정 7).",
    ], width=160, size=4.8, gap=4.0)
    s.save(pdf)


# ════════════════════════════════════════════════════════════
# P6. 증발기·몰드 부품 301~308
# ════════════════════════════════════════════════════════════
def sheet_evaporator(pdf):
    s = sheet(6, "증발기 · 얼음 몰드 부품", "301 면판 · 302/303 띠판 · 304 지지봉 · 305 비말판 · 306 포트 · 307/308 몰드",
              "SI-100-301~308", "1:5, 4:1, 1:8")
    S, x0, y0 = 0.2, 26.0, 172.0
    s.heading(85, 282, "301 면판 × 2", "1:5 · 구멍 54개")
    s.rect(x0, y0, D.EVAP_W * S, D.EVAP_H * S, lw=MED, fill=STEEL)
    xs = [60 + 60 * i for i in range(D.STAYS_X)]
    ys = [50 + 60 * j for j in range(D.STAYS_Y)]
    for x in xs:
        for y in ys:
            s.circle(x0 + x * S, y0 + y * S, 0.82, lw=THIN, fill="white")
    s.dim_h(x0, x0 + D.EVAP_W * S, y0 - 6, y0, "600 ±0.5", above=False)
    s.dim_v(y0, y0 + D.EVAP_H * S, x0 - 4, x0, "400 ±0.5")
    s.dim_h(x0, x0 + 60 * S, y0 + D.EVAP_H * S + 5, y0 + D.EVAP_H * S, "60")
    s.dim_h(x0 + 60 * S, x0 + 540 * S, y0 + D.EVAP_H * S + 11, y0 + D.EVAP_H * S, "8 × 60 = 480")
    s.dim_v(y0, y0 + 50 * S, x0 + D.EVAP_W * S + 4, x0 + D.EVAP_W * S, "50", left=False)
    s.dim_v(y0 + 50 * S, y0 + 350 * S, x0 + D.EVAP_W * S + 12, x0 + D.EVAP_W * S, "5 × 60 = 300", left=False)
    s.text(x0 + 60, y0 - 14, "구멍 Ø8.2 +0.1/0 × 54, 위치 ±0.1 (두 면판 겹쳐 동시 가공)", size=4.6, ha="center")

    # 모서리·지지봉 단면 4:1
    S4, cx, cy = 4.0, 205.0, 205.0
    s.heading(cx + 25, 282, "상세 E — 모서리 + 지지봉", "4:1")
    s.rect(cx, cy, 2 * S4, 12 * S4, lw=MED, fill=STEEL, hatch="////")                 # 앞 면판
    s.rect(cx + 2 * S4 + 46 * S4 * 0.3, cy, 2 * S4, 12 * S4, lw=MED, fill=STEEL, hatch="////")  # 뒤 면판 (축약)
    s.rect(cx + 2 * S4, cy, 46 * S4 * 0.3, 2 * S4, lw=MED, fill=STEEL, hatch="\\\\\\\\")     # 띠판
    sx = cy + 8 * S4
    s.rect(cx - 0.0, sx - 4 * S4 * 0.5, (4 + 46 * 0.3) * S4, 8 * S4 * 0.5, lw=THIN, fill="#d8dee6")
    s.text(cx + 30, cy + 70, "띠판 46 (축약 도시) · 전체 두께 50", size=4.6)
    s.weld(cx, cy + 1, cx - 30, cy - 18, "fillet", "a2", "141 ER308L", all_round=False)
    s.weld(cx, sx, cx - 30, sx + 22, "fillet", "a1.5", "141 — 면 연마", all_round=True, flush=True)

    # 몰드 전개 1:8
    S8, mx, my = 1 / 8, 300.0, 158.0
    s.heading(mx + 35, 282, "307 몰드 U판 전개 × 2", "1:8 · 점선 = 90° 절곡")
    s.rect(mx, my, 560 * S8, 785 * S8, lw=MED, fill="#f0fbff")
    for yb in (380.0, 405.0):
        s.line(mx, my + yb * S8, mx + 560 * S8, my + yb * S8, lw=THIN, ls=(0, (3, 1.5)))
    s.dim_v(my, my + 785 * S8, mx - 4, mx, "785")
    s.dim_h(mx, mx + 560 * S8, my - 5, my, "560", above=False)
    s.text(mx + 72, my + 190 * S8, "앞면 380", size=4.4)
    s.text(mx + 72, my + 392.5 * S8, "바닥 25", size=4.4)
    s.text(mx + 72, my + 595 * S8, "뒷면 380 (증발기 접촉)", size=4.4)

    s.table(14, 150, [16, 40, 46, 18, 110], [
        ["No", "품명", "소재", "수량", "치수 · 가공"],
        ["301", "면판", "SUS304 t2.0", "2", "600×400 ±0.5, 구멍 Ø8.2 × 54"],
        ["302", "띠판 (긴)", "SUS304 t2.0", "2", "600 × 46"],
        ["303", "띠판 (짧은)", "SUS304 t2.0", "2", "396 × 46, 302 사이 맞대기"],
        ["304", "지지봉", "SUS304 Ø8", "54", "L50.0 ±0.1 — 면판 바깥면과 같은 높이"],
        ["305", "비말 방지판", "SUS304 t1.5", "1", "120×35 L형, 증기 포트 아래 40"],
        ["306", "포트관", "SUS304", "2", "1\" L60 (x 393), 1/4\" L60 (x 153), 위 띠판 관통"],
        ["307", "몰드 U판", "SUS304 t0.8 식품용", "2", "560×785 전개, 2회 절곡"],
        ["308", "몰드 측판", "SUS304 t0.8 식품용", "4", "26.6 × 380, 연속 TIG 후 연마"],
    ], title="부품표", aligns=["center", "left", "left", "center", "left"], size=4.8)
    s.notes(250, 130, "노트", [
        ["조립: 띠판 사각틀 + 305 + 306 용접 → 지지봉을 한쪽 면판에", "꽂아 용접 → 다른 면판 덮고 지지봉·모서리 용접."],
        "지지봉 용접은 바깥면 필렛 후 면 연마 — 몰드 접촉면 평탄도 0.3.",
        "용접 순서는 중앙 → 바깥 (변형 분산). 진공 시험으로 처짐 ≤ 1.",
        "몰드 내면 Ra 0.8 이하, 산세·부동태 처리 (식품 접촉).",
    ], width=160, size=4.8, gap=4.0)
    s.save(pdf)


# ════════════════════════════════════════════════════════════
# P7. 절단 목록 (전체)
# ════════════════════════════════════════════════════════════
def sheet_cutlist(pdf):
    s = sheet(7, "절단 목록 (전체)", "부품번호 · 재질 · 소재 규격 · 절단 치수 · 수량 — 시제품 1대분", "SI-100-CL", "NONE")
    rows = [["No", "품명", "재질", "소재 규격", "절단 · 가공 치수", "수량", "비고"]] + \
           [[a, b, c, d, e, str(f), g] for (a, b, c, d, e, f, g) in CUT_LIST]
    s.table(14, 285, [12, 38, 28, 52, 58, 12, 34], rows, size=4.3, row_h=4.95,
            aligns=["center", "left", "left", "left", "left", "center", "left"])
    # 재료 집계
    steel_m = 18 * D.TUBE_LEN / 1000
    s.table(250, 285, [70, 90], [
        ["소재 집계 (여유 10 % 별도)", "필요량"],
        ["SUS304 Ø50.8×0.8 관", f"{steel_m:.1f} m (6 m 정척 4본)"],
        ["SUS304 Ø42.4×1.5 관", "1.04 m"],
        ["SUS304 Ø219.1×2.0 관", "0.30 m"],
        ["SUS304 판 t2.0", "≈ 0.62 m² (증발기)"],
        ["SUS304 판 t1.5 / t6 / t0.8", "0.09 / 0.08 / 0.93 m²"],
        ["Cu Ø15.88×0.8 관", "9.5 m (15 m 코일 1)"],
        ["Al 1050 t0.3 판", "5.0 m² (판핀 150장)"],
        ["Al □40×40×3 각관", "≈ 9.5 m"],
        ["SUS304 배관 1\" / 3/4\" / 3/8\" / 1/4\"", "2.7 / 1.8 / 0.5 / 1.2 m"],
    ], title="소재 집계", aligns=["left", "left"], size=4.8)
    s.notes(250, 220, "노트", [
        "길이는 시제품 1대분. (현장 맞춤) 항목은 설치 후 실측 절단.",
        "SUS304 관은 ASTM A269 광휘소둔 (BA), 메탄올 접촉부.",
        "Cu 관은 냉매용 탈산동 (C1220), 내부 청정 · 캡 봉인 상태로 입고.",
        "구매품(202, 205, 214, 605, 128, V1·V2·V3·RV1)은 SI-100-000 BOM 사양.",
        "가대 길이는 경사 30° 기준. 20~40° 는 502/503 핀 구멍으로 조정.",
    ], width=160, size=4.8, gap=4.0)
    s.save(pdf)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "SI-100_parts_RevA1.pdf"
    with PdfPages(path) as pdf:
        sheet_tube_parts(pdf)
        sheet_header(pdf)
        sheet_frame(pdf)
        sheet_condenser_parts(pdf)
        sheet_receiver(pdf)
        sheet_evaporator(pdf)
        sheet_cutlist(pdf)
    print(path)


if __name__ == "__main__":
    main()
