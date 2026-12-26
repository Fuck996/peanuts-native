"""Validate fork-only language resources and keep translation separate from preferences."""
from collections import Counter
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'app/src/main'
I18N = APP / 'java/dev/peanuts/i18n'
PAIR = re.compile(r'm\.put\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\);')
FORMAT = re.compile(r'%(?:\d+\$)?[,\-+0]*\d*(?:\.\d+)?[sdfoxXeEgG%]')


class Catalog(unittest.TestCase):
    def test_translation_tables(self):
        known = {}
        for path in sorted(p for p in I18N.glob('*.java') if p.name != 'DisplayZh.java'):
            pairs = PAIR.findall(path.read_text(encoding='utf-8'))
            self.assertGreater(len(pairs), 0, path)
            self.assertEqual(len(pairs), len(dict(pairs)), path)
            for english, chinese in pairs:
                with self.subTest(resource=path.name, english=english):
                    self.assertEqual(Counter(FORMAT.findall(english)), Counter(FORMAT.findall(chinese)))
                    self.assertNotEqual(english, 'Peanuts Native')
                    self.assertNotIn('花生', chinese, 'keep the brand in English')
                known[english] = chinese
        for required in ('Library', 'Upscaler', 'Frame generation', 'Settings'):
            self.assertIn(required, known)

    def test_xml_formats_and_array_indices(self):
        base = ET.parse(APP / 'res/values/strings.xml').getroot()
        zh = ET.parse(APP / 'res/values-b+zh+Hans/strings.xml').getroot()
        src = {e.attrib['name']: e for e in base}
        for e in zh:
            n = e.attrib['name']
            self.assertIn(n, src)
            self.assertEqual(e.tag, src[n].tag, n)
            self.assertEqual(len(e), len(src[n]), n)
            self.assertEqual(FORMAT.findall(''.join(e.itertext())), FORMAT.findall(''.join(src[n].itertext())), n)
            self.assertNotEqual(n, 'app_name')

    @unittest.skipUnless(shutil.which('javac') and shutil.which('java'), 'no JDK')
    def test_locale_switch_jvm(self):
        with tempfile.TemporaryDirectory(prefix='peanuts_zh_') as tmp:
            test = Path(tmp) / 'CatalogSmoke.java'
            test.write_text("""
import java.util.Locale;
import dev.peanuts.i18n.L10n;
public final class CatalogSmoke {
    public static void main(String[] args) {
        Locale initial = Locale.getDefault();
        try {
            Locale.setDefault(Locale.forLanguageTag("zh-Hans-CN"));
            if (!"设置".equals(L10n.tr("Settings"))) throw new AssertionError("Simplified Chinese");
            if (!"快捷菜单按键".equals(L10n.tr("Quick menu button"))) throw new AssertionError("New settings labels");
            if (!"构建 3 个游戏？".equals(L10n.format("Build %d games?", 3))) throw new AssertionError("Dynamic UI template");
            if (!"全部 4".equals(L10n.format("All %d", 4))) throw new AssertionError("Filter count");
            if (!"正在构建 2".equals(L10n.format("Building %d", 2))) throw new AssertionError("Building count");
            if (!"就绪 3".equals(L10n.format("Ready %d", 3))) throw new AssertionError("Ready count");
            if (!"由游戏决定".equals(L10n.tr("GAME OWNED"))) throw new AssertionError("Runtime frame cap");
            if (!"底座模式".equals(L10n.tr("Docked")) || !"掌机模式".equals(L10n.tr("Handheld"))) throw new AssertionError("Runtime console mode");
            if (!"由游戏决定".equals(L10n.tr("Game owned"))) throw new AssertionError("New runtime frame cap");
            if (!"测试版更新".equals(L10n.tr("Beta updates"))) throw new AssertionError("New update menu");
            if (!"约 2–5 分钟".equals(L10n.format("about %d-%d minutes", 2, 5))) throw new AssertionError("Prepare estimate");
            if (!"备份存档".equals(L10n.tr("Back up the save"))) throw new AssertionError("Save backup label");
            if (!"已游玩 7 分钟".equals(L10n.format("Playing for %1$d min", 7L))) throw new AssertionError("Minutes played");
            if (!"已游玩 1 小时".equals(L10n.format("Playing for %1$d h", 1L))) throw new AssertionError("Hours played");
            if (!"已游玩 2 小时 7 分钟".equals(L10n.format("Playing for %1$d h %2$d min", 2L, 7L))) throw new AssertionError("Elapsed total");
            if (!"亮度 70 %".equals(L10n.format("Brightness %1$d %%", 70))) throw new AssertionError("Brightness");
            if (!"完整".equals(L10n.tr("Full")) || !"实时".equals(L10n.tr("Real time")) ||
                    !"像素位移".equals(L10n.tr("Pixel shifter"))) throw new AssertionError("Stats settings");
            if (!"本次游玩报告".equals(L10n.tr("Session report"))) throw new AssertionError("Pause menu report");
            if (!"卡顿 6 次".equals(L10n.format("%1$d stutters", 6))) throw new AssertionError("Stutter count");
            if (!"1% 低帧率 28".equals(L10n.format("1%% low %1$.0f", 28.0))) throw new AssertionError("Low FPS format");
            if (!"当前：正在生成插帧。".equals(L10n.tr("Now: generating"))) throw new AssertionError("Raw LSFG state");
            if (!"不透明度 75%".equals(L10n.format("Opacity %1$d %%", 75))) throw new AssertionError("Control opacity");
            if (!"已满".equals(L10n.tr("Room full", "Full"))) throw new AssertionError("Room status");
            if (!"本地联机".equals(L10n.tr("Play together"))) throw new AssertionError("Library bottom-screen multiplayer");
            if (!"连接同一 Wi-Fi 或手机热点，即可尝试本地联机。".equals(L10n.tr("With others on this Wi-Fi or a phone's hotspot. Not tested yet."))) throw new AssertionError("Library bottom-screen multiplayer description");
            if (!"附近有 3 个房间".equals(L10n.format("%1$d rooms nearby", 3))) throw new AssertionError("Library bottom-screen room count");
            if (!"通过房间代码或地址加入".equals(L10n.tr("Join with code or address"))) throw new AssertionError("Join local room");
            if (!"2 / 8 名玩家".equals(L10n.format("%1$d of %2$d players", 2, 8))) throw new AssertionError("Room occupancy");
            if (!"已添加房间 C008M。游戏内搜索房间时即可看到。".equals(L10n.format("Room %1$s added. It shows up when the game looks for rooms.", "C008M"))) throw new AssertionError("Room code preserved");
            if (!"存档时间线".equals(L10n.tr("Save timeline"))) throw new AssertionError("Save timeline");
            if (!"每秒 6 次".equals(L10n.format("%1$d times a second", 6))) throw new AssertionError("Turbo per second");
            if (!"每 2 秒 6 次".equals(L10n.format("%1$d times in %2$d seconds", 6, 2))) throw new AssertionError("Turbo over interval");
            if (!"每 2 秒 1 次".equals(L10n.format("once in %1$d seconds", 2)) || !"每秒 1 次".equals(L10n.tr("once a second"))) throw new AssertionError("Single turbo");
            if (!"本次保留了 1 份存档，刚刚保存了最新一份。".equals(L10n.format("%1$d save kept this session, the last one %2$s.", 1, L10n.tr("just now")))) throw new AssertionError("Recent save");
            if (!"本次保留了 3 份存档，3 分钟前保存了最新一份。".equals(L10n.format("%1$d saves kept this session, the last one %2$s.", 3, L10n.format("%1$d min ago", 3)))) throw new AssertionError("Save timestamp");
            if (!"帧率上限 30 FPS".equals(L10n.format("%1$d fps limit", 30)) || !"卡顿次数".equals(L10n.tr("STUTTERS")) || !"耗电量".equals(L10n.tr("ENERGY")) || !"最高温度".equals(L10n.tr("PEAK HEAT"))) throw new AssertionError("Report labels");
            if (!"无法发送关于《Game XYZ》的报告。".equals(L10n.format("The report about %1$s could not be sent.", "Game XYZ"))) throw new AssertionError("Report title preserved");

            if (!"帧率上限".equals(L10n.tr("Limit"))) throw new AssertionError("Limit");
            if (!"有可用工具包".equals(L10n.tr("Kit available"))) throw new AssertionError("Kits");
            if (!"游玩期间新增 7 个".equals(L10n.format("%1$d new while playing", 7))) throw new AssertionError("Shader count");
            if (!"1,234 个着色器".equals(L10n.format("%,d shaders", 1234))) throw new AssertionError("Grouped number");
            if (!"2026年3月7日".equals(java.time.LocalDate.of(2026,3,7).format(java.time.format.DateTimeFormatter.ofPattern(L10n.tr("d MMMM yyyy"), L10n.displayLocale())))) throw new AssertionError("Save date");
            if (!"Peanuts Native".equals(L10n.tr("Peanuts Native"))) throw new AssertionError("brand");
            String[] original = {"Cancel", "Peanuts Native"};
            CharSequence[] display = L10n.items(original);
            if (!"取消".equals(display[0]) || !"Cancel".equals(original[0])) throw new AssertionError("labels only");
            Locale.setDefault(Locale.TAIWAN);
            if (!"Settings".equals(L10n.tr("Settings"))) throw new AssertionError("Traditional Chinese fallback");
            Locale.setDefault(Locale.ENGLISH);
            if (!"Settings".equals(L10n.tr("Settings"))) throw new AssertionError("English fallback");
            if (!"7 new while playing".equals(L10n.format("%1$d new while playing", 7))) throw new AssertionError("Shader fallback");
            if (!"Save timeline".equals(L10n.tr("Save timeline"))) throw new AssertionError("Save fallback");
            if (!"Full".equals(L10n.tr("Room full", "Full"))) throw new AssertionError("English room status");
            if (!"Brightness 70 %".equals(L10n.format("Brightness %1$d %%", 70))) throw new AssertionError("English brightness");
        } finally {
            Locale.setDefault(initial);
        }
    }
}
""", encoding='utf-8')
            subprocess.run(['javac', '-encoding', 'UTF-8', '-d', tmp, *map(str, sorted(p for p in I18N.glob('*.java') if p.name != 'DisplayZh.java')), str(test)], check=True)
            subprocess.run(['java', '-cp', tmp, 'CatalogSmoke'], check=True)


if __name__ == '__main__':
    unittest.main()
