#!/usr/bin/env python3
"""JVM regression tests for Chinese title fallback, independent of game files."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
src = root / "android/app/src/main/java/dev/nxnative/android/Nacp.java"
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    test = d / "ChineseTitleTest.java"
    test.write_text("""package dev.nxnative.android;
import java.nio.charset.StandardCharsets;
public class ChineseTitleTest {
    static void title(byte[] b, int lang, String name) {
        byte[] s = name.getBytes(StandardCharsets.UTF_8);
        System.arraycopy(s, 0, b, lang * 0x300, s.length);
    }
    static void eq(String expected, String actual) {
        if (!java.util.Objects.equals(expected, actual)) throw new AssertionError(expected + " != " + actual);
    }
    public static void main(String[] args) {
        byte[] b = new byte[0x4000];
        title(b, 0, "English title"); title(b, 12, "한국어");
        eq(null, Nacp.chineseTitle(b));
        title(b, 13, "測試遊戲");
        eq("測試遊戲", Nacp.chineseTitle(b));
        title(b, 14, "测试游戏");
        eq("测试游戏", Nacp.chineseTitle(b));
        eq(null, Nacp.chineseTitle(new byte[2]));
        eq(null, Nacp.chineseTitle(null));
        System.out.println("5 Chinese-title JVM assertions passed");
    }
}
""", encoding="utf-8")
    subprocess.run(["javac", "-encoding", "UTF-8", "-d", str(d), str(src), str(test)], check=True)
    subprocess.run(["java", "-cp", str(d), "dev.nxnative.android.ChineseTitleTest"], check=True)
