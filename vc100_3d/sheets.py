"""VC-100 Rev B 3D 부품도 (A3, 3장): 조립·단면 / 분해도 / 부품별 3D.

선행: python -m vc100_3d.export, 그리고 web/render.mjs 로 output/vc100/3d/img/*.png 렌더링.
실행: python -m vc100_3d.sheets  →  output/vc100/3d/VC100_RevB_3D.pdf
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.image as mpimg
from matplotlib.backends.backend_pdf import PdfPages

from si100_drawings.drawlib import MED, Sheet

from .model import FIN_N, FIN_PITCH, FIN_T, RELIEF_D, RELIEF_H, WICK_A, Z_TOP

D3 = Path("output/vc100/3d")
IMG = D3 / "img"
TOTAL = 3
PROJECT = "INDIA-VC THERMAL HARDWARE · VC-100 Rev B1 · 3D"
WARN = "3D 모델 = 도면 치수 그대로 (CadQuery). 렌더링 색은 재질 구분용 · STEP 파일이 제작 기준"
DIMS = {
    "base": "68×68×4.0, 포켓 60×60 R3 깊이 3.0, 기둥 Ø2.0 × 100, 홈 0.2×0.2 × 85",
    "wick_a": f"포켓 바닥 {WICK_A:.2f} 두께, 기둥 구멍 Ø2.0 × 100",
    "wick_b": "옆벽 0.30 두께, 높이 2.50",
    "wick_c": "뚜껑 아래 0.20, 기둥 랜드 Ø2.6 × 100, 주입구 Ø2.0",
    "lid": "68×68×1.0, 주입구 Ø1.2 + 카운터보어 Ø3.2×0.30",
    "pinch_off": "Ø3.0/Ø2.0 관 — 압착·접은 탭 4.2×3.4×1.0",
    "solder": "68×68×0.1, 핀치오프 자리 Ø9",
    "fin_stack": f"바닥 2.0 + 핀 {FIN_N} × t{FIN_T:.2f} @{FIN_PITCH:.1f} × 20, 릴리프 Ø{RELIEF_D:.0f}×{RELIEF_H}",
}


def sheet(n, title, sub, dwg, scale):
    return Sheet(n, TOTAL, title, sub, dwg, scale, project=PROJECT, rev="B1", date="2026-11-20", warning=WARN)


def image(s, path, x, y, w, h=None):
    """용지 (x, y) 왼쪽 아래에 폭 w 로 이미지 배치 (비율 유지), 높이를 돌려준다."""
    im = mpimg.imread(path)
    ih, iw = im.shape[:2]
    h = h or w * ih / iw
    if w * ih / iw > h:          # 높이 기준으로 맞춤
        w2 = h * iw / ih
        x += (w - w2) / 2
        w = w2
    else:
        h2 = w * ih / iw
        y += (h - h2) / 2
        h = h2
    s.ax.imshow(im, extent=[x, x + w, y, y + h], zorder=1)
    s.ax.set_xlim(0, 420)
    s.ax.set_ylim(0, 297)
    return h


def sheet_assembly(pdf, info):
    s = sheet(1, "3D 조립도 · 단면", f"VC-100 Rev B / 68 × 68 × {Z_TOP:.1f} / 핀 32 @2.0 / 납땜 접합", "VC-100-3D", "NTS")
    s.heading(120, 282, "조립 — 등각", "핀 쪽 위")
    image(s, IMG / "assembly_iso.png", 14, 168, 214, 104)
    s.heading(330, 282, "단면 — 주입구 줄 (y = +27)", "기둥 · 윅 · 증기층 · 핀치오프")
    image(s, IMG / "section_zoom.png", 250, 168, 160, 104)
    s.heading(80, 160, "아래면 (다이 쪽)", None, size=7.5)
    image(s, IMG / "assembly_bottom.png", 14, 70, 132, 84)
    s.heading(198, 160, "단면 — 전체", None, size=7.5)
    image(s, IMG / "section.png", 150, 70, 96, 84)
    rows = [["도번", "부품", "재질", "질량 g", "z 범위"]]
    for p in info["parts"]:
        rows.append([p["dwg"], p["name"], p["material"], f"{p['mass_g']:.2f}", f"{p['z'][0]:.2f}–{p['z'][1]:.2f}"])
    rows.append(["", "합계 (작동유체 1.66 g 제외)", "", f"{info['mass_g']:.1f}", f"0–{info['height']:.1f}"])
    s.table(250, 158, [20, 52, 38, 20, 30], rows, title="부품 · 질량 (3D 모델 부피 × 밀도)",
            aligns=["left", "left", "left", "right", "center"], size=4.5, row_h=4.2, bold_rows=(len(rows) - 1,))
    s.notes(14, 62, "3D 검증 결과", [
        f"부품 8개 간섭 검사: {'겹침 없음' if not info['clashes'] else info['clashes']}.",
        "질량: 바닥 75.9 g (도면 77.4), 뚜껑 41.3 g (도면 41.4), 핀 스택 60.3 g (Rev B 계산 60.4).",
        ["릴리프를 Ø7 × 1.0 → 1.6으로 수정 — 접힌 핀치오프 관(1.0)이 들어갈 여유 0.5 확보.",
         "VC-201 Rev B1 도면에 반영."],
    ], width=232, size=4.8, gap=4.0)
    s.save(pdf)


def sheet_exploded(pdf):
    s = sheet(2, "3D 분해도", "아래부터: 바닥 → 윅 A/B/C → 뚜껑 → 땜납 → 핀 스택 (핀치오프 관은 3장)", "VC-100-3D", "NTS")
    image(s, IMG / "exploded.png", 14, 58, 392, 226)
    s.save(pdf)


def sheet_parts(pdf, info):
    s = sheet(3, "부품별 3D", "STEP · STL 파일은 output/vc100/3d/ — 파일명 = 도번_부품", "VC-100-3D", "NTS")
    w, h = 96.0, 72.0
    for i, p in enumerate(info["parts"]):
        col, row = i % 4, i // 4
        x = 14 + col * (w + 2)
        y = 186 - row * (h + 46) if row == 0 else 186 - (h + 30) - 20
        y = 190 if row == 0 else 74
        s.rect(x, y - 16, w, h + 20, lw=MED)
        image(s, IMG / f"part_{p['key']}.png", x + 1, y, w - 2, h - 2)
        s.text(x + 2, y - 4, f"{p['dwg']}  {p['name']}", size=5.6, weight="bold")
        s.text(x + 2, y - 9, DIMS[p["key"]], size=4.2)
        s.text(x + 2, y - 13.5, f"{p['material']} · {p['mass_g']:.2f} g", size=4.2, color="#4a5568")
    s.save(pdf)


def main():
    info = json.loads((D3 / "parts.json").read_text())
    path = D3 / "VC100_RevB1_3D.pdf"
    with PdfPages(path) as pdf:
        sheet_assembly(pdf, info)
        sheet_exploded(pdf)
        sheet_parts(pdf, info)
    print(path)


if __name__ == "__main__":
    main()
