#!/usr/bin/env python3
"""Enable the existing nxnative SAN8R profile for an experimental Peanuts APK."""
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
title = "0100C2A01A730000"
profile = root / "dm/games" / title / "game.tsv"
release = root / "peanuts/release-titles.txt"
catalog = root / "peanuts/games.tsv"
name = "三国志8 REMAKE 本篇（实验性）"

rows = profile.read_text(encoding="utf-8").splitlines()
if not any(row.startswith("build\tv851968\t1.1.3\t") for row in rows):
    raise SystemExit("Expected SAN8R 1.1.3 profile is missing; review upstream.")
if title in release.read_text().split():
    raise SystemExit("SAN8R is already enabled upstream; review before applying.")
if any(row.startswith(title + "\t") for row in catalog.read_text().splitlines()):
    raise SystemExit("SAN8R catalog row already exists; review before applying.")

# Only the displayed name changes. Runtime/shader data remain the upstream profile.
profile.write_text("\n".join("name\t" + name if row.startswith("name\t") else row for row in rows) + "\n", encoding="utf-8")
release.write_text(release.read_text().rstrip() + "\n" + title + "\n")
catalog.write_text(catalog.read_text().rstrip() + "\n" + f"{title}\t{name}\t\tno\n", encoding="utf-8")
subprocess.run([sys.executable, str(root / "peanuts/scripts/games_catalog.py")], cwd=root, check=True)
print("Enabled experimental SAN8R 1.1.3; Android gameplay not yet verified.")
