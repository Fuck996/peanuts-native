"""Checks that the generated localization leaves upstream routing and original option values intact."""
from pathlib import Path
import re, unittest
ROOT=Path(__file__).resolve().parents[2]
JAVA=ROOT/'android/app/src/main/java'
class Routes(unittest.TestCase):
    def test_factories(self):
        for p in (JAVA/'dev/nxnative/android/Ui.java',JAVA/'dev/peanuts/ui/PUi.java'):
            text=p.read_text()
            self.assertIn('DisplayZh.set(t, s)', text)
            self.assertIn('DisplayZh.set(value, s)', text)
        adapter=(JAVA/'dev/peanuts/i18n/DisplayZh.java').read_text()
        self.assertIn('setTag(R.id.peanuts_source_text, source)', adapter)
        self.assertIn('view.setText(display(source))', adapter)
        self.assertIn('SpannableStringBuilder', adapter)
    def test_settings_and_games(self):
        for file in ('SettingsPage.java','GamePage.java','PagePlace.java'):
            text=(JAVA/'dev/peanuts/ui'/file).read_text()
            self.assertIn('DisplayZh.source(',text)
        settings=(JAVA/'dev/peanuts/ui/SettingsPage.java').read_text()
        self.assertIn('SettingsSearch.text(x.title, s.label',settings)
        self.assertIn('L10n.tr(x.title)',settings)
        game=(JAVA/'dev/peanuts/ui/GamePage.java').read_text()
        self.assertIn('"Reset to defaults".contentEquals(DisplayZh.source',game)
    def test_imports_are_not_shadowed_by_local_dev_variables(self):
        for name in ('AdvancedPage.java', 'UserSaves.java'):
            text=(JAVA/'dev/nxnative/android'/name).read_text()
            self.assertIn('import dev.peanuts.i18n.L10n;', text)
            self.assertIn('L10n.tr(', text)
            self.assertNotIn('dev.peanuts.i18n.L10n.tr(', text)
    def test_joined_text_and_game_menu_routing(self):
        bottom=(JAVA/'dev/peanuts/ui/BottomPanel.java').read_text()
        self.assertIn('cardPrimary.setText(k.primaryLabel)',bottom)
        self.assertIn('cardSecond.setText(k.secondLabel)',bottom)
        pui=(JAVA/'dev/peanuts/ui/PUi.java').read_text()
        self.assertIn('public void setText(CharSequence s) { DisplayZh.set(label, s); setContentDescription(DisplayZh.display(s)); }',pui)
        self.assertNotIn('DisplayZh.set(cardPrimary,',bottom)
        self.assertNotIn('DisplayZh.set(cardSecond,',bottom)
        menu=(JAVA/'dev/nxnative/android/InGamePanel.java').read_text()
        self.assertIn('DisplayZh.source((TextView) v)',menu)
        self.assertIn('DisplayZh.source((TextView) before)',menu)
        settings=(JAVA/'dev/nxnative/android/GameSettings.java').read_text()
        self.assertIn('DisplayZh.source(s.title)',settings)
    def test_companion_remove_and_hud(self):
        self.assertIn('"Remove".contentEquals(DisplayZh.source(b))',(JAVA/'dev/peanuts/CatalogActivity.java').read_text())
        hud=(JAVA/'dev/peanuts/overlay/HudSettings.java').read_text()
        self.assertIn('DisplayZh.source((CheckBox) v)',hud)
        self.assertIn('pick.on(values[i])',hud)
    def test_reported_dynamic_display_paths(self):
        library=(JAVA/'dev/peanuts/ui/Library.java').read_text()
        self.assertIn('L10n.format("All %d", all)',library)
        self.assertIn('L10n.format("Building %d", building)',library)
        self.assertIn('L10n.format("Ready %d", ready)',library)
        self.assertIn('s.toString().lastIndexOf(" ") + 1',library)
        stats=(JAVA/'dev/peanuts/ui/StatsView.java').read_text()
        self.assertIn('L10n.tr(mode == 1 ? "Docked" : mode == 0 ? "Handheld" : "Live")',stats)
        self.assertIn('return L10n.tr(a);',stats)
        prepare=(JAVA/'dev/peanuts/ui/PrepareCover.java').read_text()
        self.assertIn('DisplayZh.set(count, PUi.joined("Preparing shaders"',prepare)
        dialog=(ROOT/'android/app/src/ondevice/java/dev/nxnative/android/Ondevice.java').read_text()
        self.assertIn('L10n.format("Prepare %s?"',dialog)
        self.assertIn('L10n.format("Making %,d new shaders',dialog)
        self.assertIn('L10n.format("%s, %d DLC.',dialog)
        shader=(JAVA/'dev/nxnative/android/GameSettings.java').read_text()
        self.assertIn('L10n.format("Optional: the game plays as it does now.',shader)
        self.assertIn('setSingleChoiceItems(names, filling(a, g)', shader)
        self.assertIn('DisplayZh.set((TextView) v, labels[position]); v.setEnabled(enabled[position])', shader)
    def test_game_menu_and_stats_settings_text(self):
        menu=(JAVA/'dev/peanuts/ingame/GameMenu.java').read_text()
        self.assertIn('DisplayZh.set(t, it.title)', menu)
        self.assertIn('L10n.format("Playing for %1$d h %2$d min", min / 60, min % 60)', menu)
        stats=(JAVA/'dev/peanuts/ui/StatsView.java').read_text()
        for source in ('names[i]', 'labels[i]', 'label'):
            self.assertIn(f'DisplayZh.set(b, {source});', stats)
        self.assertIn('PUi.text(c, L10n.tr("Brightness")', stats)
        self.assertIn('L10n.format("Game %1$.0f FPS", rate)', stats)
        self.assertIn('pick.accept(k)', stats)
        self.assertIn('fps.set(displayed >= 0 ? displayed : rate);', stats)
        self.assertIn('DisplayZh.set(fpsSource, displayed >= 0 ? "Displayed FPS" : "Game FPS");', stats)
        self.assertIn('1000f / rate', stats)
        self.assertIn('setShown(StatsConfig.preset(k))', stats)
    def test_bottom_panel_and_system_templates(self):
        bottom = (JAVA/'dev/peanuts/ui/BottomPanel.java').read_text()
        self.assertIn('L10n.format("%1$dD AGO", days)', bottom)
        self.assertIn('L10n.format("Companion %1$s", k.companion)', bottom)
        self.assertIn('L10n.tr(k.state)', bottom)
        library = (JAVA/'dev/peanuts/ui/Library.java').read_text()
        self.assertIn('L10n.format("Found %1$s.", found)', library)
        self.assertIn('L10n.format("Queued, %1$s", p.replace(', library)
        saves = JAVA/'dev/nxnative/android/DefaultSaves.java'
        if saves.exists():
            self.assertIn('L10n.format("Keep the one in %1$s: nothing is copied."', saves.read_text())
            mods = (JAVA/'dev/peanuts/ui/ModCatalogUi.java').read_text()
            self.assertIn('L10n.format("Get %1$s", e.name)', mods)

    def test_bottom_screen_local_multiplayer_text(self):
        bottom = (JAVA/'dev/peanuts/ui/BottomPanel.java').read_text()
        self.assertIn('DisplayZh.set(t, has ? s : "");', bottom)
        self.assertIn('cardTogetherLine, cardTogetherLine, together ? PlayTogetherCard.line(', bottom)
        card = (JAVA/'dev/peanuts/ui/PlayTogetherCard.java').read_text()
        self.assertIn('L10n.format("%1$d rooms nearby", n)', card)
        sheet = (JAVA/'dev/peanuts/local/PlayTogether.java').read_text()
        self.assertIn('L10n.format("%1$s, on this Wi-Fi", g.name)', sheet)
        self.assertIn('L10n.format("%1$d rooms nearby", count)', sheet)

    def test_pause_menu_keeps_data_and_localizes_live_text(self):
        pause = (JAVA/'dev/peanuts/ingame/PeanutsTab.java').read_text()
        self.assertIn('DisplayZh.set(h, s)', pause)
        self.assertIn('L10n.format("GPU driver: %1$s", drv)', pause)
        self.assertIn('L10n.format("This session: %1$s, %2$d shaders learned.", st, s.learned)', pause)
        self.assertIn('setType("application/json").putExtra(Intent.EXTRA_STREAM, u)', pause)
        players = (JAVA/'dev/peanuts/ingame/PlayersTab.java').read_text()
        self.assertIn('entry(c, initial(met.get(i)), met.get(i), false, null)', players)
        self.assertIn('t.setText(s);', players)
        self.assertIn('L10n.tr(codeLine)', players)
        self.assertIn('L10n.format("%1$d of %2$d players", f.txt.count, f.txt.max)', players)
        menu = (JAVA/'dev/nxnative/android/InGamePanel.java').read_text()
        self.assertIn('DisplayZh.set(n, notes[i]);', menu)
        fg = (JAVA/'dev/peanuts/smooth/DevView.java').read_text()
        self.assertIn('if (!plain(c)) return L10n.tr(line);', fg)
        self.assertIn('return L10n.tr(w != null ? w : line);', fg)
        controls = (JAVA/'dev/nxnative/android/TouchControls.java').read_text()
        self.assertIn('DisplayZh.set(b, MODE_NAMES[i]);', controls)
        self.assertIn('L10n.format("Opacity %1$d %%", os.getProgress() + 10)', controls)
        self.assertIn('setMode(id - 4000)', controls)
        self.assertIn('"This game".contentEquals(DisplayZh.source((TextView) v))', menu)

if __name__=='__main__': unittest.main()
