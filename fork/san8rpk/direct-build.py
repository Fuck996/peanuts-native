#!/usr/bin/env python3
"""Select the existing direct loader for this two-program game (NUP lacks the second program)."""
from pathlib import Path
root=Path(__file__).resolve().parents[2]
def patch(file, old, new):
 p=root/file; s=p.read_text(encoding="utf-8")
 if s.count(old)!=1: raise SystemExit(f"direct-build anchor changed: {file}: {old[:60]}")
 p.write_text(s.replace(old,new,1),encoding="utf-8")
base="android/app/src/main/java/dev/peanuts/"
patch(base+"ui/GameSheet.java", "if (title == null || !PeanutsPrefs.directNsp(a) || title.base == null", 'if (title == null || (!PeanutsPrefs.directNsp(a) && !"010019D01D736000".equals(title.titleId)) || title.base == null')
p=base+"build/BuildService.java"
patch(p, "    private File stepImport(BuildRequest r) throws IOException {\n", """    private static boolean pairedPk(BuildRequest r) { return "010019D01D736000".equals(r.titleId); }
    private static boolean hasPkProgram(File dir) {
        return new File(dir, "updates/851968/program/1/exefs/main.npdm").isFile();
    }
    private File stepImport(BuildRequest r) throws IOException {
""")
patch(p, "if (takeOk && NspDirect.upToDate(r.base, desired))", "if (takeOk && NspDirect.upToDate(r.base, desired) && (!pairedPk(r) || hasPkProgram(r.base)))")
patch(p, "            // Convert existing direct build + new (compressed) update/DLC inputs into a .nup and remove direct/ once complete.", """            if (pairedPk(r)) throw new IOException("三国志8威力加强版需要原始未压缩 XCI/NSP 及1.1.3更新，直读模式须保留所选更新和追加内容。");
            // Convert existing direct build + new (compressed) update/DLC inputs into a .nup and remove direct/ once complete.""")
patch(p, '        if (!r.needsImport()) { log("import: not needed, the base is a .nup or a dump");', '        if (!r.needsImport() && pairedPk(r)) throw new IOException("三国志8威力加强版需要原始XCI/NSP，普通NUP只包含原版程序。");\n        if (!r.needsImport()) { log("import: not needed, the base is a .nup or a dump");')
patch(p, "if (!again && dev.peanuts.PeanutsPrefs.directNsp(this) && NspDirect.canDirect(inputs) && directTakes(r, inputs))", "if (!again && (dev.peanuts.PeanutsPrefs.directNsp(this) || pairedPk(r)) && NspDirect.canDirect(inputs) && directTakes(r, inputs))")
patch(p, "if (NspDirect.upToDate(directDir, inputs))", "if (NspDirect.upToDate(directDir, inputs) && (!pairedPk(r) || hasPkProgram(directDir)))")
patch(p, "        return runNupImport(r, inputs, dir, out, again, importDest, packVolume);", """        if (pairedPk(r)) throw new IOException("三国志8威力加强版需要原始未压缩XCI/NSP及1.1.3更新，不能转为普通NUP。");
        return runNupImport(r, inputs, dir, out, again, importDest, packVolume);""")
# Both programs must be present before a paired job is considered complete.
patch("android/app/src/ondevice/java/dev/nxnative/android/Job.java",
      "        present[REWRITE] = Outputs.codeComplete(pack(), codeModules());",
      """        present[REWRITE] = Outputs.codeComplete(pack(), codeModules());
        if ("010019D01D736000".equals(titleId()))
            present[REWRITE] &= Outputs.codeComplete(new File(pack(), "programs/1"), java.util.List.of("main", "subsdk0", "sdk"));""")
patch("android/app/src/main/java/dev/nxnative/android/Pack.java",
      "    static String libraryProblem(File dir, String titleId) {\n",
      """    static String libraryProblem(File dir, String titleId) {
        if ("010019D01D736000".equals(titleId) && new File(dir, "pack.tsv").isFile()) {
            File peer = new File(dir, "programs/1");
            try {
                Pack p = read(peer);
                if (!"010019D01D736001".equals(p.titleId) || p.program != 1 ||
                        !"010019D01D736000".equals(p.application) || p.unfinishedModule() != null)
                    return "三国志8威力加强版的第二程序尚未构建，请重新构建。";
            } catch (IOException e) {
                return "三国志8威力加强版的第二程序尚未构建，请重新构建。";
            }
            String problem = libraryProblem(peer, "010019D01D736001");
            if (problem != null) return "SAN8R PK: " + problem;
        }
""")
print("Direct mode and paired build recovery enabled exclusively for SAN8R PK")
