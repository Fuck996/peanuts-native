#!/usr/bin/env python3
"""Materialize the experimental paired game profile and code, for the test APK only."""
from pathlib import Path
import subprocess, sys
here=Path(__file__).resolve().parent
root=here.parents[1]
for script in ("probe-programs.py","pack-shared-romfs.py","pack-pair.py","program-switch.py","direct-build.py"):
 subprocess.run([sys.executable,str(here/script)],cwd=root,check=True)
title="010019D01D736000"; secondary="010019D01D736001"
release=root/"peanuts/release-titles.txt"; catalog=root/"peanuts/games.tsv"
if title in release.read_text().split() or secondary in release.read_text().split(): raise SystemExit("Asia SAN8R already exists upstream")
release.write_text(release.read_text().rstrip()+"\n"+title+"\n",encoding="utf-8")
catalog.write_text(catalog.read_text().rstrip()+"\n"+title+"\t三国志8 REMAKE 亚洲版（含 PK 支持·实验性）\t\tno\n",encoding="utf-8")
subprocess.run([sys.executable,str(root/"peanuts/scripts/games_catalog.py")],cwd=root,check=True)
print("Experimental Asia SAN8R catalog enabled; secondary program is internal, not a separate game.")
