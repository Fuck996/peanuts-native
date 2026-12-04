"""Keep a completed, still playable build out of the active build panel after an APK update."""
from pathlib import Path
root = Path(__file__).resolve().parents[2]
path = root / 'android/app/src/ondevice/java/dev/nxnative/android/Ondevice.java'
src = path.read_text()
old = 'if (job == null || ready && listed(job)) {'
new = '''if (job == null || !alive && listed(job) && (ready || completedPlayable(job))) {'''
anchor = '        /** Play needs the pack (Pack.read: pack.tsv and its modules) and its shader library of this APK\'s version */'
method = '''        /** A completed job of an earlier APK remains a completed job. Let the listed game's own card
         * offer an optional shader update; do not turn the remembered build into an active job. */
        boolean completedPlayable(Job j) {
            if (!"done".equals(j.state())) return false;
            try {
                Pack p = Pack.read(j.pack());
                if (!p.titleId.equals(j.titleId()) || p.unfinishedModule() != null || p.simulated) return false;
                return Pack.libraryProblem(j.pack(), j.titleId()) == null
                        || Pack.playableLibrary(j.pack(), j.titleId()) != null
                        || Pack.legacyLibrary(j.pack(), j.titleId()) != null;
            } catch (IOException e) {
                return false;
            }
        }

'''
assert src.count(old) == 1 and src.count(anchor) == 1, 'Upstream build card changed; review the fix.'
path.write_text(src.replace(old,new).replace(anchor,method+anchor))
