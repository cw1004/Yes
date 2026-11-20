"""VC-100 Rev B 3D 모델 내보내기 + 간섭·질량 점검.

실행: python -m vc100_3d.export  →  output/vc100/3d/ 에 STEP·STL·GLB, parts.json
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import cadquery as cq
import trimesh

from .model import PARTS, Z_TOP, build_all

OUT = Path("output/vc100/3d")
DENSITY = {"Cu C1100 OFHC": 8.94, "Cu C1100": 8.94, "Cu 분말 45–75 µm": 8.96 * 0.45,
           "Sn-5Sb": 7.25, "Al 1100-H14": 2.71}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shapes = build_all()

    # 간섭 (부피 > 0.01 mm³ 이면 겹침)
    clashes = []
    for a, b in itertools.combinations(shapes, 2):
        v = shapes[a].val().intersect(shapes[b].val()).Volume()
        if v > 0.01:
            clashes.append((a, b, round(v, 3)))
    print("간섭:", clashes or "없음")

    info = []
    asm = cq.Assembly(name="VC-100_RevB")
    scene = trimesh.Scene()
    for p in PARTS:
        sh = shapes[p.key]
        vol = sh.val().Volume()
        mass = vol * DENSITY[p.material] / 1000
        cq.exporters.export(sh, str(OUT / f"{p.dwg.replace(' ', '_')}_{p.key}.step"))
        stl = OUT / f"{p.dwg.replace(' ', '_')}_{p.key}.stl"
        cq.exporters.export(sh, str(stl), tolerance=0.01, angularTolerance=0.1)
        asm.add(sh, name=p.key, color=cq.Color(*p.color))
        mesh = trimesh.load(stl)
        mesh.visual.face_colors = [int(c * 255) for c in p.color] + [255]
        scene.add_geometry(mesh, node_name=p.key, geom_name=p.key)
        bb = sh.val().BoundingBox()
        info.append({"key": p.key, "dwg": p.dwg, "name": p.name, "material": p.material,
                     "volume_mm3": round(vol, 1), "mass_g": round(mass, 2),
                     "z": [round(bb.zmin, 2), round(bb.zmax, 2)], "color": p.color})
        print(f"{p.dwg:<9} {p.name:<22} {vol:9.1f} mm³ {mass:7.2f} g  z {bb.zmin:.2f}–{bb.zmax:.2f}")
    asm.save(str(OUT / "VC-100_RevB_assembly.step"))
    scene.export(OUT / "VC-100_RevB.glb")
    total = sum(i["mass_g"] for i in info)
    print(f"합계 (물 제외) {total:.1f} g, 높이 {Z_TOP:.1f} mm")
    (OUT / "parts.json").write_text(json.dumps({"parts": info, "clashes": clashes, "height": Z_TOP,
                                                "mass_g": round(total, 1)}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
