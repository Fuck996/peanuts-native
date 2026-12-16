#!/usr/bin/env python3
"""Regression checks for the applied overlay, using program layouts without game data."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts"))
from pack_android import Error, san8r_peer

BASE = "0100C2A01A730000"
ASIA = "010019D01D736000"
PEER = "010019D01D736001"
VERSION = 851968


class Profile(dict):
    def __init__(self, title, **rows):
        super().__init__(rows)
        self.title_id = int(title, 16)


def reject(a, g, folder, version, message):
    try:
        san8r_peer(a, g, folder, version)
    except Error as e:
        assert message in str(e), e
    else:
        raise AssertionError(f"Expected failure: {message}")


def main():
    a = SimpleNamespace(program=0, modules=None, mod_exefs=[], mod_patches=[], mod_nro=[])
    asia = Profile(ASIA, paired_program=PEER)
    with TemporaryDirectory(prefix="san8r-layout-") as tmp:
        folder = Path(tmp)
        assert san8r_peer(a, Profile(BASE), folder, VERSION) is None
        assert san8r_peer(a, asia, folder, VERSION) == ""
        manifest = folder / "nsp-direct.tsv"
        manifest.write_text("format\t1\nsan8r_programs\t1\n")
        assert san8r_peer(a, asia, folder, VERSION) == ""
        peer = folder / f"updates/{VERSION}/program/1/exefs/main.npdm"
        peer.parent.mkdir(parents=True)
        peer.touch()
        reject(a, asia, folder, VERSION, "conflicts")
        manifest.write_text("format\t1\nsan8r_programs\t2\n")
        assert san8r_peer(a, asia, folder, VERSION) == PEER
        reject(a, asia, folder, 0, "selected game version")
        # Unchanged compatibility for an intact pre-marker paired import.
        manifest.write_text("format\t1\n")
        assert san8r_peer(a, asia, folder, VERSION) == PEER
        manifest.unlink()
        reject(a, asia, folder, VERSION, "direct NSP/XCI")
        manifest.write_text("format\t1\nsan8r_programs\t2\n")
        peer.unlink()
        reject(a, asia, folder, VERSION, "program 1 is missing")

    raw = root / "android/app/src/peanuts/res/raw/peanuts_games.json"
    rows = json.loads(raw.read_text(encoding="utf-8"))["games"]
    catalog = {g["title_id"]: g for g in rows}
    assert len(catalog) == len(rows)
    assert "本篇" in catalog[BASE]["name"] and "亚洲版" in catalog[ASIA]["name"]
    for title in (BASE, ASIA):
        assert any(b["number"] == VERSION and b["display"] == "1.1.3" for b in catalog[title]["builds"])
    assert PEER not in catalog
    java = root / "android/app/src/main/java/dev/peanuts"
    sheet = (java / "ui/GameSheet.java").read_text(encoding="utf-8")
    importer = (java / "build/BuildService.java").read_text(encoding="utf-8")
    assert 'nupForPrograms() {\n        if ("010019D01D736000".equals(titleId)) return null;' in sheet
    assert "if (!san8rAsia(r) && !others.isEmpty())" in importer
    assert "&& NspDirect.canDirect(inputs) && directTakes(r, inputs)" in importer

    print("SAN8R: independent catalog entries, standalone and paired layouts passed")


if __name__ == "__main__":
    main()
