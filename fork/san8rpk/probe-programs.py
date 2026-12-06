#!/usr/bin/env python3
"""Expose program-0/1 presence for the PK port without changing import behavior."""
from pathlib import Path
root = Path(__file__).resolve().parents[2]
base = "dm/peanuts/import/"
def patch(name, old, new):
    p = root / base / name
    s = p.read_text(encoding="utf-8")
    if s.count(old) != 1:
        raise SystemExit(f"program metadata anchor changed: {name}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")
patch("nx_internal.h", "    char name[256], publisher[256];", """    char name[256], publisher[256];
    unsigned program_indices; // bit 0/1: metadata records present for these program indices
    char program1[33], control1[33];
    uint8_t program1_sha[32], control1_sha[32];
    uint64_t program1_size, control1_size;""")
patch("nximport.h", "    char publisher[256];", """    char publisher[256];
    unsigned program_indices;""")
patch("nx_nca.c", "            const uint8_t *r = b + ro; int ct = r[0x36];", """            const uint8_t *r = b + ro; int ct = r[0x36];
            // The last byte is the content record's program index.
            // Record the presence only; do not change the downstream selection or launch yet.
            if (ct == 1 && r[0x37] < 2) t.program_indices |= 1u << r[0x37];""")
patch("nx_nca.c", "            if (ct == 1 && !t.program[0])", """            if (r[0x37] == 1 && ct == 1) {
                hexid(t.program1, r + 0x20); memcpy(t.program1_sha, r, 32); t.program1_size = sz;
            }
            if (r[0x37] == 1 && ct == 3) {
                hexid(t.control1, r + 0x20); memcpy(t.control1_sha, r, 32); t.control1_size = sz;
            }
            if (ct == 1 && (!t.program[0] || r[0x37] == 0))""")
patch("nx_nca.c", "else if (ct == 3 && !t.control[0])", "else if (ct == 3 && (!t.control[0] || r[0x37] == 0))")
# Reuse the already validated direct importer and its atomic staging directory.
patch("nx_direct.c", "    // Control NACP (optional: display version and supported languages)", """    // When the selected application carries program index 1, preserve its
    // separate executable tree. The main title remains program 0; this is
    // not a direct launch path or an add-on entitlement decision.
    const NxTitle *second = upd && upd->program1[0] ? upd : base && base->program1[0] ? base : NULL;
    if (second) {
        NxNca p1; memset(&p1, 0, sizeof p1);
        if (open_direct_nca(&p1, second, second->program1, "secondary program")) goto fail;
        int sec = nx_nca_find_section(&p1, NX_FS_PFS0);
        char dir1[1400], exe1[1450];
        if (sec < 0 || snprintf(dir1, sizeof dir1, "%s/program/1", ver_dir) >= (int)sizeof dir1 ||
            snprintf(exe1, sizeof exe1, "%s/exefs", dir1) >= (int)sizeof exe1) {
            nx_nca_close(&p1); NX_FAIL("secondary program has no executable section or path is too long");
        }
        NxNode *tree1 = nx_pfs0_tree(&p1, sec);
        if (!tree1) { nx_nca_close(&p1); goto fail; }
        int valid = nx_node_find(tree1, "main") != NULL && nx_node_find(tree1, "main.npdm") != NULL;
        long long bytes1 = 0, done1 = 0;
        for (int i = 0; i < tree1->nkids; i++) if (!tree1->kids[i]->is_dir) bytes1 += (long long)tree1->kids[i]->size;
        nx_node_free(tree1);
        if (!valid || nx_sec_verify(&p1, sec, leaf_of(second == upd ? upd_path : base_path))) {
            nx_nca_close(&p1); NX_FAIL("secondary program executable integrity/identity check failed");
        }
        if (progress) progress(user, "program/1/exefs", 0, bytes1);
        int extract1 = extract_pfs0_dir(&p1, sec, exe1, &done1, bytes1, progress, user);
        nx_nca_close(&p1);
        if (extract1) goto fail;
        if (second->control1[0]) {
            NxTitle ctl1 = *second;
            memcpy(ctl1.control, second->control1, sizeof ctl1.control);
            extract_control_nacp(&ctl1, dir1);
        }
    }

    // Control NACP (optional: display version and supported languages)""")
patch("nximport.c", "    o->kind = t->kind; o->version = t->version;", "    o->kind = t->kind; o->version = t->version; o->program_indices = t->program_indices;")
patch("nximport_cli.c", '            for (int i = 0; i < n && i < 32; i++) printf("  size', '            for (int i = 0; i < n && i < 32; i++) printf("  program-indices %s  mask %u\\n", info[i].title_id, info[i].program_indices);\n            for (int i = 0; i < n && i < 32; i++) printf("  size')
print("Added secondary-program metadata and staged executable support (no release changes)")
