package dev.nxnative.android;

import android.content.Context;
import android.content.Intent;
import android.util.AtomicFile;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import org.json.JSONObject;

/** Internal, single-use handoff for this application's two programs. No direct PK launch. */
final class ProgramSwitch {
    static final String BASE = "010019D01D736000", PK = "010019D01D736001";
    static final String EXTRA = "pn_pk_transition";
    private static final long MAX_AGE = 24L * 60 * 60 * 1000;
    private static final int MAX_PARAM = 256;
    private ProgramSwitch() {}
    static boolean isPair(String id) { return BASE.equals(id) || PK.equals(id); }
    private static File dir(Context c) { return new File(c.getFilesDir(), "san8r-program-switch"); }
    private static AtomicFile session(Context c) { return new AtomicFile(new File(dir(c), "session.json")); }
    private static File canonical(File f) throws IOException { return f.getCanonicalFile(); }

    private static Game baseGame(Context c, File game) throws IOException {
        for (Game g : Game.load(c))
            if (BASE.equals(g.titleId) && canonical(new File(g.gameDir)).equals(canonical(game))) return g;
        return null;
    }
    private static boolean valid(File p, File game, String id) {
        try {
            Pack pack = Pack.read(p);
            return id.equals(pack.titleId) && "851968".equals(pack.version) &&
                    (BASE.equals(id) ? pack.program == 0 : pack.program == 1 && BASE.equals(pack.application)) &&
                    BuildCheck.build(pack, game).ok() && Pack.libraryProblem(p, id) == null;
        } catch (IOException | RuntimeException e) { return false; }
    }
    private static File peer(Context c, File game, File basePack) throws IOException {
        if (!Pack.san8rPairRequired(basePack, BASE)) return null;
        File parent = game.getParentFile();
        File[] places = {new File(basePack, "programs/1"), AppStorage.pack(c, PK),
                new File(parent, PK + "-work/android-pack")};
        for (File p : places) if (valid(p, game, PK)) return canonical(p);
        return null;
    }
    private static void write(AtomicFile file, JSONObject data) throws IOException {
        FileOutputStream out = file.startWrite();
        try { out.write(data.toString().getBytes(StandardCharsets.UTF_8)); file.finishWrite(out); }
        catch (IOException e) { file.failWrite(out); throw e; }
    }

    /** Called only as the host is starting normally, after it has checked its own pack. */
    static void prepare(GameActivity a, String id, File game, File pack, List<String> env) throws IOException {
        if (!isPair(id) || dev.peanuts.build.ShaderCapture.active(a)) return;
        if (!dir(a).isDirectory() && !dir(a).mkdirs()) throw new IOException("Cannot prepare program handoff");
        try {
            AtomicFile state = session(a);
            if (state.getBaseFile().isFile()) {
                try {
                    JSONObject old = new JSONObject(new String(state.readFully(), StandardCharsets.UTF_8));
                    String oldToken = old.optString("token");
                    if (oldToken.matches("[0-9a-f-]{36}")) new File(dir(a), oldToken + ".request").delete();
                } catch (IOException | org.json.JSONException ignored) { /* discard malformed stale state */ }
            }
            state.delete();
            game = canonical(game);
            Game base = baseGame(a, game);
            if (base == null) { if (PK.equals(id)) throw new IOException("缺少原版游戏记录"); return; }
            File p0 = canonical(new File(base.packDir)), p1 = peer(a, game, p0);
            if (p1 == null || !valid(p0, game, BASE)) { if (PK.equals(id)) throw new IOException("需同时构建并验证两个程序"); return; }
            if (!canonical(pack).equals(BASE.equals(id) ? p0 : p1)) { if (PK.equals(id)) throw new IOException("威力加强版程序包不匹配"); return; }
            if (PK.equals(id) && !a.getIntent().getBooleanExtra(EXTRA, false))
                throw new IOException("请从原版程序进入威力加强版");
            String token = UUID.randomUUID().toString();
            JSONObject s = new JSONObject().put("token", token).put("from", id)
                    .put("game", game.getPath()).put("base", p0.getPath()).put("peer", p1.getPath())
                    .put("pid", android.os.Process.myPid()).put("at", System.currentTimeMillis());
            write(state, s);
            env.add("PN_PROGRAM_REQUEST=" + new File(dir(a), token + ".request").getPath());
            env.add("PN_PROGRAM_TARGET=" + (BASE.equals(id) ? 1 : 0));
            Intent i = a.getIntent();
            if (i.getBooleanExtra(EXTRA, false)) {
                int prev = i.getIntExtra("pn_previous_program", -1);
                String param = i.getStringExtra("pn_program_param");
                if (prev == (BASE.equals(id) ? 1 : 0) && param != null &&
                        param.length() <= MAX_PARAM * 2 && param.matches("(?:[0-9a-f]{2})*")) {
                    env.add("PN_PREVIOUS_PROGRAM=" + prev);
                    env.add("PN_LAUNCH_PARAM=" + param);
                }
            }
        } catch (org.json.JSONException e) { throw new IOException("Invalid program handoff", e); }
    }

    static boolean pending(Context c, String expectedFrom) {
        try {
            AtomicFile state = session(c);
            if (!state.getBaseFile().isFile()) return false;
            JSONObject s = new JSONObject(new String(state.readFully(), StandardCharsets.UTF_8));
            String token = s.getString("token"), from = s.getString("from");
            if (!token.matches("[0-9a-f-]{36}") || !isPair(from) ||
                    (expectedFrom != null && !expectedFrom.equals(from))) return false;
            File request = new File(dir(c), token + ".request");
            long age = System.currentTimeMillis() - request.lastModified();
            return request.isFile() && age >= 0 && age <= 120000;
        } catch (IOException | org.json.JSONException | RuntimeException e) { return false; }
    }

    /** Validate a bounded, single-use program request before any destination is considered. */
    static String decode(byte[] b, int expected) {
        if (b == null || b.length < 7 || b.length > 7 + MAX_PARAM ||
                b[0] != 'P' || b[1] != 'N' || b[2] != 'S' || b[3] != 'W' ||
                (b[4] & 255) != expected || expected < 0 || expected > 1 ||
                ((b[5] & 255) | (b[6] & 255) << 8) != b.length - 7) return null;
        StringBuilder out = new StringBuilder();
        for (int j = 7; j < b.length; j++) out.append(String.format(Locale.ROOT, "%02x", b[j] & 255));
        return out.toString();
    }

    /** Runs on the launcher only, after the previous :game process has actually ended. */
    static boolean resume(MainActivity a) {
        AtomicFile state = session(a);
        if (!state.getBaseFile().isFile()) return false;
        File request = null;
        try {
            JSONObject s = new JSONObject(new String(state.readFully(), StandardCharsets.UTF_8));
            String token = s.getString("token"), from = s.getString("from");
            long age = System.currentTimeMillis() - s.getLong("at");
            if (!token.matches("[0-9a-f-]{36}") || !isPair(from) || age < 0 || age > MAX_AGE) { state.delete(); return false; }
            request = new File(dir(a), token + ".request");
            if (!request.isFile() || ExitWatch.alive(a, s.getInt("pid"))) return false;
            long requestAge = System.currentTimeMillis() - request.lastModified();
            if (requestAge < 0 || requestAge > 120000) { request.delete(); state.delete(); return false; }
            if (request.length() < 7 || request.length() > 7 + MAX_PARAM) { request.delete(); state.delete(); return false; }
            byte[] b = Files.readAllBytes(request.toPath());
            // Consume exactly once even if the destination cannot start.
            request.delete(); state.delete();
            int index = BASE.equals(from) ? 1 : 0;
            String params = decode(b, index);
            if (params == null) return false;
            File game = canonical(new File(s.getString("game")));
            Game base = baseGame(a, game);
            if (base == null) return false;
            File p0 = canonical(new File(base.packDir)), p1 = peer(a, game, p0);
            if (p1 == null || !p0.getPath().equals(s.getString("base")) ||
                    !p1.getPath().equals(s.getString("peer")) || !valid(p0, game, BASE)) return false;
            String target = index == 0 ? BASE : PK;
            ExitWatch.shown(a);
            a.startActivity(new Intent(a, GameActivity.class)
                    .putExtra("title_id", target).putExtra("name", base.name)
                    .putExtra("game", game.getPath()).putExtra("pack", (index == 0 ? p0 : p1).getPath())
                    .putExtra("peanuts_list_id", BASE).putExtra(EXTRA, true)
                    .putExtra("pn_previous_program", 1 - index).putExtra("pn_program_param", params));
            return true;
        } catch (IOException | org.json.JSONException | RuntimeException e) {
            if (request != null) request.delete();
            state.delete();
            android.util.Log.w("peanuts", "Program handoff rejected", e);
            return false;
        }
    }
}
