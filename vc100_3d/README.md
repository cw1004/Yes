# VC-100 Rev B1 3D 모델

도면 VC-100 Rev A 세트 + Rev B1 변경값으로 만든 3D CAD 모델과 3D 부품도입니다.

| 파일 (`files/`) | 용도 |
| --- | --- |
| `VC-100_RevB_assembly.step` | 조립품 (색 포함) — CAD·견적·가공 업체 전달용 |
| `VC-1xx_*.step`, `VC-2xx_*.step` | 부품별 STEP 8개 |
| `VC-100_RevB.glb` | 웹 3D 뷰어용 |
| `VC100_RevB1_3D.pdf` | 3D 부품도 3장 (조립·단면 / 분해도 / 부품별) |
| `parts.json` | 부품별 부피·질량·높이, 간섭 검사 결과 |

## 다시 만들기

```bash
pip install cadquery trimesh numpy matplotlib
python -m vc100_3d.export      # STEP·STL·GLB → output/vc100/3d/ (간섭·질량 점검 출력)
# 렌더링: three@0.160.0, playwright@1.56.1 를 설치한 폴더에 web/render.html, GLB, parts.json 복사 후
node vc100_3d/web/render.mjs <그 폴더> output/vc100/3d/img
python -m vc100_3d.sheets      # → output/vc100/3d/VC100_RevB1_3D.pdf
```

## 3D 검증

- 부품 8개 사이 간섭 없음.
- 질량: 바닥 75.9 g (도면 77.4), 뚜껑 41.3 g (도면 41.4), 핀 스택 60.3 g (계산 60.4).
- 핀치오프 릴리프를 Ø7 × 1.0 → 1.6 으로 수정 (접힌 관 1.0 + 여유 0.5) → Rev B1.
