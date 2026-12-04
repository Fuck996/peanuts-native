"""Run the patched card predicate against cases without Android or game files."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / 'android/app/src/ondevice/java/dev/nxnative/android/Ondevice.java'

class FinishedCard(unittest.TestCase):
    def test_completed_playable_is_not_building(self):
        src = PATH.read_text()
        method = re.search(r'        boolean completedPlayable\(Job j\) \{.*?\n        \}', src, re.S).group()
        condition = re.search(r'if \((job == null \|\| !alive && listed\(job\).*?)\) \{ keepScreen', src).group(1)
        fixture = '''
import java.io.*;
class Test {
    static class Job {
        String s = "done";
        boolean listed = true;
        String state() { return s; }
        String titleId() { return "game"; }
        File pack() { return new File("."); }
    }
    static class Pack {
        static boolean valid = true, current = false, playable = true, legacy = false, broken = false;
        String titleId = "game";
        boolean simulated = false;
        static Pack read(File f) throws IOException {
            if (broken) throw new IOException();
            return new Pack();
        }
        String unfinishedModule() { return valid ? null : "main"; }
        static String libraryProblem(File f, String id) { return current ? null : "old"; }
        static File playableLibrary(File f, String id) { return playable ? f : null; }
        static File legacyLibrary(File f, String id) { return legacy ? f : null; }
    }
    boolean listed(Job j) { return j.listed; }
''' + method + '''
    boolean hide(Job job, boolean alive, boolean ready) { return ''' + condition + '''; }
    static void check(boolean ok) { if (!ok) throw new AssertionError(); }
    public static void main(String[] args) {
        Test t = new Test(); Job j = new Job();
        check(t.hide(j, false, false)); // completed earlier APK, playable
        check(!t.hide(j, true, false)); // active build
        j.listed = false; check(!t.hide(j, false, false)); j.listed = true;
        j.s = "failed"; check(!t.hide(j, false, false)); j.s = "done";
        Pack.playable = false; check(!t.hide(j, false, false));
        Pack.legacy = true; check(t.hide(j, false, false));
        Pack.legacy = false; Pack.current = true; check(t.hide(j, false, false));
        Pack.valid = false; check(!t.hide(j, false, false)); Pack.valid = true;
        Pack.broken = true; check(!t.hide(j, false, false)); Pack.broken = false;
        check(t.hide(j, false, true)); check(t.hide(null, false, false));
    }
}
'''
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 'Test.java'
            p.write_text(fixture)
            subprocess.run(['javac', str(p)], check=True)
            subprocess.run(['java', '-cp', d, 'Test'], check=True)
if __name__ == '__main__':
    unittest.main()
