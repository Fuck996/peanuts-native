#!/usr/bin/env python3
"""Development-only Android program handoff with verified peer packs and normal game request."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[2]
def patch(name,old,new):
    p=root/name; s=p.read_text(encoding="utf-8")
    if s.count(old)!=1: raise SystemExit(f"handoff anchor changed: {name}: {old[:70]}")
    p.write_text(s.replace(old,new,1),encoding="utf-8")
java="android/app/src/main/java/dev/nxnative/android/"
shutil.copyfile(Path(__file__).parent/"ProgramSwitch.java",root/(java+"ProgramSwitch.java"))
patch(java+"GameActivity.java", '            int r = Native.start(args, env.toArray(new String[0]), log.getPath(), files.getPath());', '''            if (ProgramSwitch.PK.equals(id) && !dev.peanuts.build.ShaderCapture.active(this) &&
                    !getIntent().getBooleanExtra(ProgramSwitch.EXTRA, false))
                throw new IOException("请从原版程序进入威力加强版");
            ProgramSwitch.prepare(this, id, game, packDir, env);
            int r = Native.start(args, env.toArray(new String[0]), log.getPath(), files.getPath());''')
patch(java+"GameActivity.java", '"DM_GUEST_VULKAN", "HOME"','"DM_GUEST_VULKAN", "HOME", "PN_PROGRAM_REQUEST", "PN_PROGRAM_TARGET", "PN_PREVIOUS_PROGRAM", "PN_LAUNCH_PARAM"')
patch(java+"GameActivity.java", '        else if (saved == null) start();\n        else {', '        else if (saved == null) start();\n        else if (ProgramSwitch.pending(this, id)) end(); // normal handoff: return to launcher instead of crash notice\n        else {')
patch(java+"MainActivity.java", '        ExitWatch.resume(this);\n', '        if (ProgramSwitch.resume(this)) return;\n        ExitWatch.resume(this);\n')
patch(java+"MainActivity.java", '    private void updateTick() {\n','    private void updateTick() {\n        if (resumed && ProgramSwitch.resume(this)) return;\n')
# Do not let the existing Switch 2 edition toggle launch PK directly.
patch(java+"Edition.java", '    static boolean offered(Game g) {\n', '    static boolean offered(Game g) {\n        if (ProgramSwitch.BASE.equals(g.titleId)) return false;\n')
p="dm/host/hle_oe.c"
patch(p, '#include <ctype.h>', '#include <ctype.h>\n#if defined(__ANDROID__)\n#include <fcntl.h>\n#include <unistd.h>\n#endif')
old='// Launch parameter (present only when another program launched this one with one; returns bool): the host never passes one'
new='''// An Android game may supply a one-shot program transition through a validated private launcher session.
#if defined(__ANDROID__)
enum { PN_PARAM_MAX = 256 };
extern void svc_guest_range(uint8_t **base, size_t *size);
static int pn_guest_buffer(const void *ptr, size_t n) {
    if (!n) return 1;
    uint8_t *base = NULL; size_t size = 0;
    svc_guest_range(&base, &size);
    uintptr_t a = (uintptr_t)ptr, b = (uintptr_t)base;
    return base && a >= b && n <= size && a - b <= size - n &&
           !dm_guest_unmapped(a, n);
}
static int pn_hex_digit(char c) {
    return c >= '0' && c <= '9' ? c - '0' :
           c >= 'a' && c <= 'f' ? c - 'a' + 10 : -1;
}
static _Atomic int pn_param_popped;
static int pn_pop_parameter(size_t *out, void *buf, size_t cap) {
    const char *hex = getenv("PN_LAUNCH_PARAM");
    if (!hex) return 0;
    size_t chars = strlen(hex);
    if ((chars & 1) || chars > PN_PARAM_MAX * 2) return 0;
    size_t len = chars / 2;
    if (len > cap || !pn_guest_buffer(out, sizeof *out) || !pn_guest_buffer(buf, len)) return 0;
    uint8_t data[PN_PARAM_MAX];
    for (size_t i = 0; i < len; i++) {
        int a = pn_hex_digit(hex[2*i]), b = pn_hex_digit(hex[2*i+1]);
        if (a < 0 || b < 0) return 0;
        data[i] = (uint8_t)(a * 16 + b);
    }
    if (atomic_exchange(&pn_param_popped, 1)) return 0;
    if (len && plat_mem_write((uintptr_t)buf, data, len)) return 0;
    return !plat_mem_write((uintptr_t)out, &len, sizeof len);
}
static int pn_switch_program(int index, const void *param, size_t n) {
    const char *path = getenv("PN_PROGRAM_REQUEST"), *target = getenv("PN_PROGRAM_TARGET");
    if (!path || !target || index < 0 || index > 1 ||
            target[0] != '0' + index || target[1] || n > PN_PARAM_MAX || !pn_guest_buffer(param, n)) return 0;
    uint8_t data[7 + PN_PARAM_MAX] = {'P','N','S','W',(uint8_t)index,(uint8_t)n,(uint8_t)(n >> 8)};
    if (n && plat_mem_read((uintptr_t)param, data + 7, n)) return 0;
    int fd = open(path, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, 0600);
    if (fd < 0) return 0;
    size_t total = 7 + n, done = 0;
    while (done < total) {
        ssize_t r = write(fd, data + done, total - done);
        if (r < 0 && errno == EINTR) continue;
        if (r <= 0) break;
        done += (size_t)r;
    }
    int ok = done == total && !fsync(fd);
    if (close(fd)) ok = 0;
    if (!ok) { unlink(path); return 0; }
    LOG("oe: validated program transition to %d", index);
    dm_host_shutdown("oe::ExecuteProgram");
    return 1;
}
#endif
// Launch parameter (present only when another program launched this one with one).'''
patch(p,old,new)
patch(p, 'unsigned, h_oe_PopLaunchParam, size_t *out, void *buf, size_t n) { (void)buf; (void)n; if (out) *out = 0; return 0; }', '''unsigned, h_oe_PopLaunchParam, size_t *out, void *buf, size_t n) {
#if defined(__ANDROID__)
    if (pn_pop_parameter(out, buf, n)) return 1;
#endif
    (void)buf; (void)n; if (out) *out = 0; return 0;
}''')
patch(p, 'int, h_oe_PrevProgram, void) { return -1; }', '''int, h_oe_PrevProgram, void) {
#if defined(__ANDROID__)
    const char *p = getenv("PN_PREVIOUS_PROGRAM");
    if (p && p[0] && !p[1] && (p[0] == '0' || p[0] == '1')) return p[0] - '0';
#endif
    return -1;
}''')
patch(p, '    (void)param; LOG("[RED] oe::ExecuteProgram', '''#if defined(__ANDROID__)
    if (pn_switch_program(index, param, n)) return;
#endif
    (void)param; LOG("[RED] oe::ExecuteProgram''')
print("Android validated two-program handoff staged (not on release list).")
