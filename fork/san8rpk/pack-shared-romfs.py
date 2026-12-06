#!/usr/bin/env python3
"""Development-only: allow a distinct secondary program to use its application's shared RomFS."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[2]
for d in (Path(__file__).parent/"dm/games").iterdir():
    target=root/"dm/games"/d.name
    if target.exists(): raise SystemExit(f"Review existing profile before applying: {target}")
    shutil.copytree(d,target)
base=root/"dm/games/010019D01D736000"
peer=root/"dm/games/010019D01D736001"
for name in ("shader_map.tsv","shader_facts.tsv","shader_pairs.tsv","pso_pairs.tsv"):
    shutil.copyfile(base/name,peer/name)
p=root/"scripts/pack_android.py"
s=p.read_text(encoding="utf-8")
old="        if a.program: exe, romfs = vdir / 'exefs', vdir / 'romfs'\n"
new="""        if a.program:
            exe, romfs = vdir / 'exefs', vdir / 'romfs'
            if g.get('shared_program0_romfs', '0') == '1':
                if romfs.is_dir() and any(True for _ in romfs.iterdir()):
                    raise Error(f'{vdir}: secondary program actually has its own RomFS; review the profile')
                if conorig is None or not conorig.is_dir():
                    raise Error(f'{vdir}: shared application RomFS is missing')
                romfs = conorig
"""
if s.count(old)!=1: raise SystemExit("Android program packer anchor changed")
p.write_text(s.replace(old,new,1),encoding="utf-8")
print("Provisional exact-build profiles and opt-in shared RomFS packer installed; not on release list.")
