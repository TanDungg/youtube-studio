# -*- coding: utf-8 -*-
"""Build verified monotonic _aligned_full_tet.json (58 lines) for 'Tết Về Nhà Đi Con'."""
import json
from pathlib import Path

PROJ = Path(__file__).resolve().parent
d = json.loads((PROJ / "_tet_rescued_whisper.json").read_text(encoding="utf-8"))

for k in ("v1a", "v1b", "pc1_c1", "v2", "pc2_c2a", "c2b", "br_fc1", "fc2_out"):
    ws = d[k]
    print(f"=== {k} ({len(ws)}w) ===")
    print(" ".join(f"{i}:{w['word']}" for i, w in enumerate(ws)))
