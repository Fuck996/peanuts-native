// Injected into direct_test.c by the fork overlay; no game files needed.
static void test_san8r_layout(const FxKeys *keys, const char *dir) {
    static const char id[] = "010019D01D736000";
    const uint64_t tid = 0x010019D01D736000ULL;
    FxGame g;
    fx_game(keys, dir, "san8r", tid, 0, 0, &g);
    char pair[600], out[600], file[660], nup[600];
    snprintf(pair, sizeof pair, "%s/san8r-paired.nsp", dir);
    snprintf(out, sizeof out, "%s/san8r-direct", dir);
    snprintf(nup, sizeof nup, "%s/san8r.nup", dir);
    const char *solo[] = {g.base, g.upd}, *both[] = {g.base, pair};

    FxNca main = {0}, peer = {0}; uint8_t build[32];
    fx_exefs(&main.sec[0], build);
    fx_exefs(&peer.sec[0], build);
    fx_title_programs(&peer, keys, pair, tid + 0x800, tid, 1, 131072, &main, 0, 0, 0, NULL);
    free(main.sec[0].body.p); free(peer.sec[0].body.p);

    CHECK(!nximport_write_nup(nup, solo, 2, id, NULL, NULL), "SAN8R solo converts to NUP: %s", nximport_last_error());
    CHECK(nximport_write_nup(nup, both, 2, id, NULL, NULL) != 0 && strstr(nximport_last_error(), "includes program 1"),
          "SAN8R refuses a lossy paired NUP: %s", nximport_last_error());
    CHECK(file_exists(nup), "SAN8R rejected conversion leaves existing NUP untouched");
    CHECK(!nximport_extract_exefs(out, both, 2, id, NULL, NULL), "SAN8R direct retains both programs: %s", nximport_last_error());
    snprintf(file, sizeof file, "%s/updates/131072/program/1/exefs/main.npdm", out);
    CHECK(file_exists(file), "SAN8R staged peer code");
    snprintf(file, sizeof file, "%s/nsp-direct.tsv", out);
    char *rows = read_text(file);
    CHECK(rows && strstr(rows, "\nsan8r_programs\t2\n"), "SAN8R pair manifest");
    free(rows);
    CHECK(!nximport_extract_exefs(out, solo, 2, id, NULL, NULL), "SAN8R rebuilds solo over paired: %s", nximport_last_error());
    rows = read_text(file);
    CHECK(rows && strstr(rows, "\nsan8r_programs\t1\n"), "SAN8R solo manifest");
    free(rows);
    snprintf(file, sizeof file, "%s/updates/131072/program/1/exefs/main.npdm", out);
    CHECK(!file_exists(file), "SAN8R solo rebuild has no stale peer");
}
