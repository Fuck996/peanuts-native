#!/usr/bin/env python3
"""Prefer the game's own Simplified/Traditional Chinese title in fork UI only."""
from pathlib import Path

root = Path(__file__).resolve().parents[2]
native = "dm/peanuts/import/"
java = "android/app/src/main/java/dev/"
def patch(path, old, new):
    p = root / path
    s = p.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"Title localization anchor changed: {path}: {old[:80]}")
    p.write_text(s.replace(old, new, 1), encoding="utf-8")

# Keep original name unchanged for folder naming and pack identity.
patch(native+"nx_internal.h", "    char name[256], publisher[256];\n", "    char name[256], publisher[256];\n    char name_zh[513];\n")
patch(native+"nximport.h", "    char publisher[256];\n", "    char publisher[256];\n    char name_zh[513];    // native Chinese display name; empty when unavailable\n")
patch(native+"nx_nca.c", "static int nacp_strings(NxNca *ctl, char name[256], char publisher[256])", "static int nacp_strings(NxNca *ctl, char name[256], char publisher[256], char name_zh[513])")
patch(native+"nx_nca.c", "        rc = 0;   // read: a control.nacp with no title entry leaves name and publisher as they were", """        // Chinese fork UI: prefer Simplified Chinese, then Traditional Chinese.
        // The original title remains unchanged for stable storage names.
        const int zh_order[] = {14, 13};
        for (unsigned j = 0; j < sizeof zh_order / sizeof zh_order[0]; j++) {
            int i = zh_order[j];
            if (i < nt && tb[0x300 * i]) {
                snprintf(name_zh, 513, "%.512s", (const char *)tb + 0x300 * i);
                break;
            }
        }
        rc = 0;   // read: a control.nacp with no title entry leaves name and publisher as they were""")
patch(native+"nx_nca.c", "nacp_strings(&ctl, t.name, t.publisher)", "nacp_strings(&ctl, t.name, t.publisher, t.name_zh)")
patch(native+"nximport.c", '    snprintf(o->name, sizeof o->name, "%s", t->name); snprintf(o->publisher, sizeof o->publisher, "%s", t->publisher);', '    snprintf(o->name, sizeof o->name, "%s", t->name); snprintf(o->publisher, sizeof o->publisher, "%s", t->publisher);\n    snprintf(o->name_zh, sizeof o->name_zh, "%s", t->name_zh);')
patch(native+"nximport_jni.c", '            bad |= json_raw(&b, &bn, &bc, ",\\\"publisher\\\":") | json_str(&b, &bn, &bc, info[i].publisher);', '            bad |= json_raw(&b, &bn, &bc, ",\\\"publisher\\\":") | json_str(&b, &bn, &bc, info[i].publisher);\n            bad |= json_raw(&b, &bn, &bc, ",\\\"name_zh\\\":") | json_str(&b, &bn, &bc, info[i].name_zh);')

# Reuse NACP's existing text decoder for folders and NUPs; preserve NUP technical name.
patch(java+"nxnative/android/Nacp.java", "    /** A control folder's details in a language", """    /** Chinese title, no unrelated language fallback; the caller retains its original name. */
    static String chineseTitle(byte[] nacp) {
        if (nacp == null) return null;
        byte[] t = titles(nacp);
        for (int lang : new int[] {14, 13}) {
            if (lang * 0x300 + 0x300 <= t.length) {
                String s = text(t, lang * 0x300, 0x200);
                if (s != null) return s;
            }
        }
        return null;
    }

    /** A control folder's details in a language""")
patch(java+"nxnative/android/Nup.java", "        String version, title, publisher;\n", "        String version, title, publisher;\n        byte[] titleNacp, updateNacp;\n")
patch(java+"nxnative/android/Nup.java", "case 2: m.languages = nacpLanguages(b, at, len); break;", "case 2: m.languages = nacpLanguages(b, at, len); if (len >= 0x3000 && len <= 0x4000) m.titleNacp = Arrays.copyOfRange(b, at, at + len); break;")
patch(java+"nxnative/android/Nup.java", "        out.version = u != null && u.version != null ? u.version : a != null ? a.version : null;", "        out.titleNacp = a == null ? null : a.titleNacp;\n        out.updateNacp = u == null ? null : u.titleNacp;\n        out.version = u != null && u.version != null ? u.version : a != null ? a.version : null;")
# A small public bridge, using package-private readers without reflection.
bridge = root / (java+"nxnative/android/ChineseGameTitle.java")
if bridge.exists():
    raise SystemExit("Chinese title bridge already exists")
bridge.write_text("""package dev.nxnative.android;

import java.io.File;
import java.nio.file.Files;

/** Display-only game title for the Chinese launcher. Never changes game IDs or storage paths. */
public final class ChineseGameTitle {
    private ChineseGameTitle() {}
    public static String read(File file) {
        try {
            if (Nup.isNup(file) || Nup.picked(file)) {
                Nup.Meta meta = Nup.peek(file).gameMeta();
                String name = Nacp.chineseTitle(meta.titleNacp);
                return name != null ? name : Nacp.chineseTitle(meta.updateNacp);
            }
            File control = DumpLayout.controlDir(file);
            return control == null ? null : Nacp.chineseTitle(Files.readAllBytes(new File(control, "control.nacp").toPath()));
        } catch (java.io.IOException | RuntimeException e) {
            return null;
        }
    }
}
""", encoding="utf-8")
lib = java+"peanuts/ui/LibraryScanner.java"
patch(lib, "        final File file; final int kind; final String titleId, appId; final long version; final String name, publisher;", "        final File file; final int kind; final String titleId, appId; final long version; final String name, publisher;\n        String nameZh = \"\";")
patch(lib, "                s.size = o.optLong", "                s.nameZh = o.optString(\"name_zh\", \"\");\n                s.size = o.optLong")
patch(lib, "            if (t.name == null || t.name.isEmpty()) t.name = t.titleId;\n", """            if (t.name == null || t.name.isEmpty()) t.name = t.titleId;
            // The home path has already been calculated from the original technical name.
            String zh = t.base == null ? null : t.base.nameZh;
            if (t.base != null && (t.base.isNup() || t.base.isDump())) {
                zh = dev.nxnative.android.ChineseGameTitle.read(t.base.file);
            }
            if (zh == null || zh.trim().isEmpty())
                for (Source u : t.updates) if (!u.nameZh.trim().isEmpty()) { zh = u.nameZh; break; }
            if (zh != null && !zh.trim().isEmpty()) t.name = zh.trim();
""")
patch(lib, 'String key = f.getPath() + "|" + f.length() + "|" + f.lastModified();', 'String key = f.getPath() + "|" + f.length() + "|" + f.lastModified() + "|zh-title-v1";')
patch(lib, "if (a != null) cache.put(k, a);", 'if (a != null && k.endsWith("|zh-title-v1")) cache.put(k, a);')
# Native fixture: an Asian title with a Korean/English entry and Chinese variants.
test = native+"tests/nup_meta_test.c"
patch(test, '    uint8_t *icon_en = jpeg(3000), *icon_ja = jpeg(2500), *icon_up = jpeg(2800);', """    strcpy((char *)na + 13 * 0x300, "測試遊戲");
    strcpy((char *)na + 14 * 0x300, "测试游戏");
    strcpy((char *)nb + 13 * 0x300, "測試遊戲");
    uint8_t *icon_en = jpeg(3000), *icon_ja = jpeg(2500), *icon_up = jpeg(2800);""")
patch(test, '    dump(&k, upd, TID + 0x800, TID, 1, 0x20000, &cu);', """    dump(&k, upd, TID + 0x800, TID, 1, 0x20000, &cu);
    { NxImportInfo i[2]; int count = 0;
      CHECK(!nximport_probe(base, i, 2, &count) && count == 1 && !strcmp(i[0].name, "Fixture Quest") && !strcmp(i[0].name_zh, "测试游戏"),
            "Chinese Simplified display title, unchanged technical title");
      CHECK(!nximport_probe(upd, i, 2, &count) && count == 1 && !strcmp(i[0].name, "Fixture Quest") && !strcmp(i[0].name_zh, "測試遊戲"),
            "Chinese Traditional fallback with technical title unchanged"); }""")
print("Localized game title overlay materialized")
