#!/usr/bin/env python3
"""Enable the single-program Asian SAN13PK 1.2.1 profile in a disposable build tree."""
from pathlib import Path
import shutil
import subprocess
import sys

here = Path(__file__).resolve().parent
root = here.parents[1]
title = '0100A9700F27A000'
source = here / 'dm/games' / title
target = root / 'dm/games' / title
release = root / 'peanuts/release-titles.txt'
catalog = root / 'peanuts/games.tsv'

ids = release.read_text(encoding='utf-8')
rows = catalog.read_text(encoding='utf-8')
if target.exists() or title in ids.split() or any(line.startswith(title + '\t') for line in rows.splitlines()):
    raise SystemExit('SAN13PK is already present. Review the upstream profile before applying.')
profile = (source / 'game.tsv').read_text(encoding='utf-8').splitlines()
if (f'title_id\t{title}' not in profile or 'package\tv196608' not in profile
        or not any(line.startswith('build\tv196608\t1.2.1\t') for line in profile)):
    raise SystemExit('Expected the Asian SAN13PK 1.2.1 profile.')
shutil.copytree(source, target)
release.write_text(ids.rstrip() + '\n' + title + '\n', encoding='utf-8')
entry = f'{title}\t三国志13 威力加强版（实验性）\t\tno\t\t\tSAN13PK,三國志13 with 威力加強版,Romance of the Three Kingdoms XIII'
catalog.write_text(rows.rstrip() + '\n' + entry + '\n', encoding='utf-8')
subprocess.run([sys.executable, str(root / 'peanuts/scripts/games_catalog.py')], cwd=root, check=True)
print('Enabled experimental SAN13PK 1.2.1.')
