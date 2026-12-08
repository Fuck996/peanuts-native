#!/usr/bin/env python3
"""Read the program layout and preserve both programs of Asian SAN8R when present."""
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
patch("nx_direct.c", '        fprintf(mf, "version\\t%u\\n", ver);',
      '        fprintf(mf, "version\\t%u\\n", ver);\n'
      '        if (base_tid == 0x010019D01D736000ULL) fprintf(mf, "san8r_programs\\t%d\\n", second ? 2 : 1);')
# NUP retains only program 0. Refuse conversion only when an included Asian SAN8R
# content record actually carries program 1. Do not infer this from the title ID.
patch("nximport.c", "    // compressed inputs: where solid NCZs are unpacked", """    const int san8r_asia = base_tid == 0x010019D01D736000ULL;
    const char *san8r_direct = "Selected Asian SAN8R content includes program 1; use the original uncompressed NSP/XCI in direct mode to keep both programs";
    if (san8r_asia && base && base->program1[0]) NX_FAIL("%s", san8r_direct);
    // compressed inputs: where solid NCZs are unpacked""")
patch("nximport.c",
      "vers[nv++] = t->version; if (job_ncz_bytes(t, t->program, &sum)) bad = 1;",
      """vers[nv++] = t->version;
              if (san8r_asia && t->program1[0]) { nx_err("%s", san8r_direct); bad = 1; }
              else if (job_ncz_bytes(t, t->program, &sum)) bad = 1;""")
patch("nximport.c", "    o->kind = t->kind; o->version = t->version;", "    o->kind = t->kind; o->version = t->version; o->program_indices = t->program_indices;")
patch("nximport_cli.c", '            for (int i = 0; i < n && i < 32; i++) printf("  size', '            for (int i = 0; i < n && i < 32; i++) printf("  program-indices %s  mask %u\\n", info[i].title_id, info[i].program_indices);\n            for (int i = 0; i < n && i < 32; i++) printf("  size')
# The native regression uses only synthetic fixture data and mock keys already
# provided by the upstream importer tests.
patch("tests/nsp_fixture.h",
      "static void fx_title_ctl(const FxKeys *k,", "static void fx_title_programs(FxNca *peer, const FxKeys *k,")
patch("tests/nsp_fixture.h", "    if (ctl) {   // the control NCA:", """    FxBuf pb = {0}; uint8_t prec[0x38] = {0};
    if (peer) {
        peer->title_id = app + 1; fx_fill(peer->id, 16); fx_fill(peer->key, 16);
        fx_nca(k, peer, &pb);
        nx_sha256(pb.p, pb.n, prec); memcpy(peer->id, prec, 16); memcpy(prec + 0x20, prec, 16);
        for (int q = 0; q < 6; q++) prec[0x30 + q] = (uint8_t)((uint64_t)pb.n >> (8 * q));
        prec[0x36] = 1; prec[0x37] = 1;
    }
    if (ctl) {   // the control NCA:""")
patch("tests/nsp_fixture.h", "fx_w16(h + 0x10, ctl ? 2 : 1);",
      "fx_w16(h + 0x10, 1 + !!ctl + !!peer);")
patch("tests/nsp_fixture.h", "    if (ctl) fx_put(&cnmt, crec, sizeof crec);",
      "    if (ctl) fx_put(&cnmt, crec, sizeof crec);\n    if (peer) fx_put(&cnmt, prec, sizeof prec);")
patch("tests/nsp_fixture.h", "    if (ticket) {   // a ticket", """    if (peer) { fx_hex(hex, peer->id, 16); snprintf(e[ne].name, sizeof e[ne].name, "%s.nca", hex); e[ne].p = pb.p; e[ne++].n = pb.n; }
    if (ticket) {   // a ticket""")
patch("tests/nsp_fixture.h", "free(ctlb.p);\n}\nstatic void fx_title(",
      """free(ctlb.p); free(pb.p);
}
static void fx_title_ctl(const FxKeys *k, const char *path, uint64_t tid, uint64_t app, int kind, uint32_t ver,
                         FxNca *content, int ticket, int ncz, int xci, const FxCtl *ctl) {
    fx_title_programs(NULL, k, path, tid, app, kind, ver, content, ticket, ncz, xci, ctl);
}
static void fx_title(""")
patch("tests/nsp_fixture.h", "FxEnt e[5]; int ne = 0;", "FxEnt e[6]; int ne = 0;")
patch("tests/direct_test.c", "int main(int argc, char **argv) {",
      (Path(__file__).parent / "test_import_layout.h").read_text(encoding="utf-8") + "\nint main(int argc, char **argv) {")
patch("tests/direct_test.c", '    CHECK(!nximport_keys(keys), "keys load");',
      '    CHECK(!nximport_keys(keys), "keys load");\n    test_san8r_layout(&k, dir);')
print("Added secondary-program metadata, staged executable support and native regression tests.")
