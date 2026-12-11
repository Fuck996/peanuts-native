#!/usr/bin/env python3
"""Resolve the fork's nested SAN8R pack through upstream's program handoff."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[2]
java = root / "android/app/src/main/java/dev/nxnative/android"


def patch(name, old, new):
    path = java / name
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise SystemExit(f"SAN8R handoff anchor changed: {name}: {old}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


shutil.copyfile(Path(__file__).with_name("ProgramSwitch.java"), java / "ProgramSwitch.java")
patch("Edition.java", "    static boolean offered(Game g) {\n",
      "    static boolean offered(Game g) {\n"
      "        if (ProgramSwitch.BASE.equals(g.titleId)) return false;\n")
patch("Edition.java", "    static Game program(Context c, Game card, int n) {\n",
      "    static Game program(Context c, Game card, int n) {\n"
      "        if (ProgramSwitch.BASE.equalsIgnoreCase(card.titleId) && n == 1) return ProgramSwitch.peer(c, card);\n")
patch("GameActivity.java", "            if (prevProgram >= 0 && prevProgram < 16) env.add(", """            if (ProgramSwitch.PK.equals(id) && prevProgram != 0 && !dev.peanuts.build.ShaderCapture.active(this))
                throw new IOException("请从原版程序进入威力加强版。");
            if (prevProgram >= 0 && prevProgram < 16) env.add(""")
print("SAN8R paired packs use the upstream Android program handoff.")
