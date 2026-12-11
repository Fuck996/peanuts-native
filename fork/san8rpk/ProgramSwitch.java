package dev.nxnative.android;

import android.content.Context;
import java.io.File;
import java.io.IOException;

/** Locates the internal SAN8R peer pack for the application's single Home card. */
final class ProgramSwitch {
    static final String BASE = "010019D01D736000", PK = "010019D01D736001";

    private ProgramSwitch() {}

    static Game peer(Context context, Game card) {
        File base = new File(card.packDir);
        if (!new File(base, "pack.tsv").isFile() || !Pack.san8rPairRequired(base, BASE)) return null;
        File game = new File(card.gameDir).getAbsoluteFile();
        File[] candidates = {new File(base, "programs/1"), AppStorage.pack(context, PK),
                new File(game.getParentFile(), PK + "-work/android-pack")};
        for (File candidate : candidates) {
            try {
                Pack pack = Pack.read(candidate);
                if (!PK.equals(pack.titleId) || !BASE.equals(pack.application) || pack.program != 1
                        || !"851968".equals(pack.version) || pack.builds.isEmpty()) continue;
                if (!BuildCheck.build(pack, game).ok()) continue;
                return new Game(PK, card.name, card.gameDir, candidate.getPath());
            } catch (IOException | RuntimeException unused) {
                // An absent or invalid candidate cannot replace the matching peer pack.
            }
        }
        return null;
    }
}
