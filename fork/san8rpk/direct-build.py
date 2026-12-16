#!/usr/bin/env python3
"""Prefer direct import for Asian SAN8R without making program 1 mandatory."""
from pathlib import Path

root = Path(__file__).resolve().parents[2]


def patch(file, old, new):
    p = root / file
    s = p.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"direct-build anchor changed: {file}: {old[:60]}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")


base = "android/app/src/main/java/dev/peanuts/"
patch(base + "ui/GameSheet.java",
      "    private String nupForPrograms() {\n",
      '    private String nupForPrograms() {\n        if ("010019D01D736000".equals(titleId)) return null;\n')
patch(base + "ui/GameSheet.java",
      "private boolean isDirectBuild() {\n        if (title == null || !PeanutsPrefs.directNsp(a) || title.base == null",
      'private boolean isDirectBuild() {\n        if (title == null || (!PeanutsPrefs.directNsp(a) && !"010019D01D736000".equals(title.titleId)) || title.base == null')
p = base + "build/BuildService.java"
patch(p, "    private File stepImport(BuildRequest r) throws IOException {\n", """    private static boolean san8rAsia(BuildRequest r) { return "010019D01D736000".equals(r.titleId); }

    private static boolean san8rDirectReady(BuildRequest r, File dir) {
        if (!san8rAsia(r)) return true;
        try {
            NspDirect.Manifest m = NspDirect.read(dir);
            List<String> rows = java.nio.file.Files.readAllLines(new File(dir, "nsp-direct.tsv").toPath());
            String ver = m.version == 0 ? "base" : "updates/" + m.version;
            boolean hasPeer = new File(dir, ver + "/program/1/exefs/main.npdm").isFile();
            // Older paired imports did not write the marker. Reuse if intact.
            return rows.contains("san8r_programs\\t1") ? !hasPeer : hasPeer;
        } catch (IOException e) { return false; }
    }

    private File stepImport(BuildRequest r) throws IOException {
""")
patch(p, "if (takeOk && NspDirect.upToDate(r.base, desired))",
      "if (takeOk && NspDirect.upToDate(r.base, desired) && san8rDirectReady(r, r.base))")
patch(p, "if (!again && importId(r).equals(r.titleId) && dev.peanuts.PeanutsPrefs.directNsp(this) && NspDirect.canDirect(inputs) && directTakes(r, inputs))",
      "if (!again && importId(r).equals(r.titleId) && (dev.peanuts.PeanutsPrefs.directNsp(this) || san8rAsia(r)) && NspDirect.canDirect(inputs) && directTakes(r, inputs))")
patch(p, "if (NspDirect.upToDate(directDir, inputs))",
      "if (NspDirect.upToDate(directDir, inputs) && san8rDirectReady(r, directDir))")

# Asia already supplies the paired ExeFS in direct mode. Keep the upstream NUP
# fallback for other multi-program titles and the update/DLC choice check for all.
patch(p, "String others = BuildPipeline.otherPrograms(r.titleId);\n        if (!others.isEmpty()) {",
      "String others = BuildPipeline.otherPrograms(r.titleId);\n        if (!san8rAsia(r) && !others.isEmpty()) {")

# Recover the second rewrite only for input that has a second program, never for a solo NUP/dump.
patch("android/app/src/ondevice/java/dev/nxnative/android/Job.java",
      "        present[REWRITE] = Outputs.codeComplete(pack(), codeModules());",
      """        present[REWRITE] = Outputs.codeComplete(pack(), codeModules());
        if (ProgramSwitch.BASE.equals(titleId()) && DumpLayout.programDir(dump(), 1) != null)
            present[REWRITE] &= Outputs.codeComplete(new File(pack(), "programs/1"), java.util.List.of("main", "subsdk0", "sdk"));""")
patch("android/app/src/main/java/dev/nxnative/android/Pack.java",
      "    static String libraryProblem(File dir, String titleId) {\n",
      """    static String libraryProblem(File dir, String titleId) {
        if (san8rPairRequired(dir, titleId)) {
            File peer = new File(dir, "programs/1");
            try {
                Pack p = read(peer);
                if (!ProgramSwitch.PK.equals(p.titleId) || p.program != 1 ||
                        !ProgramSwitch.BASE.equals(p.application) || p.unfinishedModule() != null)
                    return "三国志8威力加强版的第二程序尚未构建，请重新构建。";
            } catch (IOException | RuntimeException e) {
                return "三国志8威力加强版的第二程序尚未构建，请重新构建。";
            }
            String problem = libraryProblem(peer, ProgramSwitch.PK);
            if (problem != null) return "SAN8R PK: " + problem;
        }
""")
patch("android/app/src/main/java/dev/nxnative/android/Pack.java",
      "    private static String one(Map", """    /** Existing Asian packs predate the program-count row and were always paired. */
    static boolean san8rPairRequired(File dir, String titleId) {
        if (!ProgramSwitch.BASE.equals(titleId)) return false;
        File manifest = new File(dir, "pack.tsv");
        if (!manifest.isFile()) return false;
        try {
            return !Files.readAllLines(manifest.toPath(), StandardCharsets.UTF_8).contains("san8r_programs\\t1");
        } catch (IOException e) { return true; }
    }

    private static String one(Map""")
print("Solo and paired Asian SAN8R builds can share one catalog entry.")
