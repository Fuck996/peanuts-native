#!/usr/bin/env python3
"""Materialize the fork-only localization into a disposable build checkout, never commit generated sources."""
from pathlib import Path
import argparse, json, re, shutil

from community import apply_community
from pause_menu import localize_pause_menu
from system_ui import localize_system_ui

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
APP = ROOT / 'app/src/main'
JAVA = APP / 'java'
I18N = JAVA / 'dev/peanuts/i18n'
D = 'dev.peanuts.i18n.DisplayZh'
L = 'dev.peanuts.i18n.L10n'
LITERAL = r'"(?:[^"\\]|\\.)*"'
PAIR = re.compile(r'm\.put\(\s*(' + LITERAL + r')\s*,\s*(' + LITERAL + r')\s*\);')

def replace_exact(text, old, new, path, minimum=1):
    pattern = re.compile(r"(?<![\w$])" + re.escape(old))
    n = len(pattern.findall(text))
    if n < minimum:
        raise RuntimeError(f'{path}: expected display hook not found: {old}')
    return pattern.sub(lambda _: new, text)

def localize_play_session(text, path):
    """Translate visible play durations without changing the elapsed-time or ledger data."""
    if path.name in ('GameMenu.java', 'GameRows.java'):
        old = """if (min < 1) return "Just started";
        if (min < 60) return "Playing for " + min + " min";
        return "Playing for " + (min / 60) + " h" + (min % 60 > 0 ? " " + (min % 60) + " min" : "");"""
        new = f"""if (min < 1) return {L}.tr("Just started");
        if (min < 60) return {L}.format("Playing for %1$d min", min);
        return min % 60 == 0 ? {L}.format("Playing for %1$d h", min / 60)
                             : {L}.format("Playing for %1$d h %2$d min", min / 60, min % 60);"""
        return replace_exact(text, old, new, path)
    if path.name == 'PlayLedger.java':
        old = """if (min < 1) return "Less than a minute";
        if (min < 60) return min + " min";
        long h = min / 60, m = min % 60;
        return h >= 100 || m == 0 ? h + " h" : h + " h " + m + " min";"""
        new = f"""if (min < 1) return {L}.tr("Less than a minute");
        if (min < 60) return {L}.format("%1$d min", min);
        long h = min / 60, m = min % 60;
        return h >= 100 || m == 0 ? {L}.format("%1$d h", h) : {L}.format("%1$d h %2$d min", h, m);"""
        return replace_exact(text, old, new, path)
    if path.name == 'PlayTime.java':
        old = 'return name + ": " + PlayLedger.text(ms) + " this time" + (all != null && all.ms > ms ? ", " + PlayLedger.text(all.ms) + " in all" : "");'
        new = f'''return all != null && all.ms > ms
                    ? {L}.format("%1$s: %2$s this time, %3$s in all", name, PlayLedger.text(ms), PlayLedger.text(all.ms))
                    : {L}.format("%1$s: %2$s this time", name, PlayLedger.text(ms));'''
        text = replace_exact(text, ': "Played";', f': {L}.tr("Played");', path)
        return replace_exact(text, old, new, path)
    return text


def overlay():
    labels, parts = {}, {}
    for line in (HERE / 'new-labels.tsv').read_text().splitlines():
        if not line: continue
        key, value = line.split('\t', 1)
        labels[json.dumps(key, ensure_ascii=False)] = json.dumps(value, ensure_ascii=False)
    # JSON strings preserve spaces, tabs and newlines. A class list marks literal parts
    # of composite UI messages. Ordinary labels (-) use the shared display adapters.
    seen = set()
    for line in (HERE / 'labels-023.tsv').read_text().splitlines():
        classes, key, value = line.split('\t')
        if key in seen or not isinstance(json.loads(value), str):
            raise ValueError(f'Invalid or duplicate entry: {key}')
        seen.add(key)
        labels[key] = value
        if classes != '-':
            for name in classes.split(','):
                parts.setdefault(name, set()).add(json.loads(key))
    return labels, parts


def read_catalog():
    mapping = {}
    for p in sorted((HERE / 'java').rglob('*.java')):
        mapping.update(dict(PAIR.findall(p.read_text())))
    mapping.update(overlay()[0])
    return mapping


def localize_parts(text, keys):
    """Wrap only reviewed UI literals. Keep comments, source comparisons and resource keys intact."""
    tokens = re.compile(r"//[^\n]*|/\*[\s\S]*?\*/|'(?:[^'\\]|\\.)*'|" + LITERAL)

    def translate(m):
        raw = m[0]
        if not raw.startswith('"'):
            return raw
        before = text[max(0, m.start()-60):m.start()].rstrip()
        after = text[m.end():m.end()+30].lstrip()
        if (before.endswith(('L10n.tr(', 'L10n.format(', 'case ', '.equals(', '.startsWith(', '.endsWith('))
                or after.startswith(('.equals(', '.contentEquals('))):
            return raw
        try:
            label = json.loads(raw.replace("\\'", "'"))
        except ValueError:
            return raw
        return f'L10n.tr({raw})' if label in keys else raw

    return tokens.sub(translate, text)


def apply():
    if I18N.exists():
        raise RuntimeError('Localization already materialized; use a clean checkout.')
    apply_community(JAVA)
    mapping = read_catalog()
    shutil.copytree(HERE / 'java/dev/peanuts/i18n', I18N)
    labels, parts = overlay()
    rows = [f'        m.put({k}, {v});' for k, v in labels.items()]
    (I18N/'NewZh.java').write_text('package dev.peanuts.i18n;\nfinal class NewZh {\n    static void addTo(java.util.Map<String, String> m) {\n' + '\n'.join(rows) + '\n    }\n}\n')
    p = I18N/'L10n.java'
    p.write_text(replace_exact(p.read_text(), 'OverlayZh.addTo(m);', 'OverlayZh.addTo(m);\n            NewZh.addTo(m);', p))
    dest = APP/'res/values-b+zh+Hans'
    dest.mkdir(exist_ok=True)
    shutil.copy(HERE/'res/strings.xml', dest/'strings.xml')
    (APP/'res/values/peanuts_locale_ids.xml').write_text('<resources><item type="id" name="peanuts_source_text"/></resources>\n')

    # Central UI factory boundaries. Explicitly preserve raw labels for SettingsPage/GamePage routing.
    changed = set()
    for rel in ('dev/peanuts/app/Ui.java', 'dev/peanuts/ui/PUi.java'):
        p = JAVA/rel
        t=p.read_text()
        for old,new in [
            ('t.setText(s);', f'{D}.set(t, s);'),
            ('b.setText(s);', f'{D}.set(b, s);'),
            ('value.setText(s);', f'{D}.set(value, s);'),
            ('label.setText(s);', f'{D}.set(label, s);'),
        ]:
            t=replace_exact(t,old,new,p)
        for name in ('status','tag','note'):
            t=t.replace(f'{name}.setText(s);', f'{D}.set({name}, s);')
        t=t.replace('badge.setText(s == null ? "" : s);', f'{D}.set(badge, s == null ? "" : s);')
        t=t.replace('.setTitle(title)', f'.setTitle({L}.tr(title))').replace('.setMessage(message)', f'.setMessage({D}.display(message))').replace('.setPositiveButton(yes,', f'.setPositiveButton({L}.tr(yes),')
        if p.name == 'PUi.java':
            # Action is a LinearLayout; its label is already translated by the shared hook.
            t=t.replace('setContentDescription(s);', f'setContentDescription({D}.display(s));')
        p.write_text(t); changed.add(p)

    # Keep row titles, groups, icon selection, and control checks on source keys.
    for rel in ('dev/peanuts/ui/SettingsPage.java','dev/peanuts/ui/GamePage.java','dev/peanuts/ui/PagePlace.java'):
        p=JAVA/rel
        t=p.read_text()
        t=re.sub(r'\(\(TextView\) ([^;\n]+?)\)\.getText\(\)', lambda m: D+'.source((TextView) '+m.group(1)+')',t)
        if p.name=='GamePage.java':
            t=t.replace('((Button) v).getText()',D+'.source((Button) v)')
        for var in ('v','val'):
            t=re.sub(r'(?<![\w$])'+var+r'\.getText\(\)',D+'.source('+var+')',t)
        if p.name=='SettingsPage.java':
            # Include both canonical and translated strings when searching; preserve help lookup.
            old='texts.add(SettingsSearch.text(x.title, s.label, SettingsSections.MORE.equals(x.place.group) ? null : x.place.group, '+D+'.source(v)'+'));'
            # actual source includes a null guard
            old='texts.add(SettingsSearch.text(x.title, s.label, SettingsSections.MORE.equals(x.place.group) ? null : x.place.group, v == null ? null : '+D+'.source(v)'+'));'
            new='texts.add(SettingsSearch.text(x.title, s.label, SettingsSections.MORE.equals(x.place.group) ? null : x.place.group, v == null ? null : '+D+'.source(v)'+') + " " + '+L+'.tr(x.title) + " " + '+L+'.tr(s.label) + " " + '+L+'.tr(x.place.group) + " " + (v == null ? "" : v.getText()));'
            t=replace_exact(t,old,new,p)
        p.write_text(t); changed.add(p)

    # Preserve routing keys read back from controls before more display-only hooks.
    for rel in ('dev/peanuts/app/InGamePanel.java', 'dev/peanuts/app/GameSettings.java'):
        p = JAVA/rel
        t=p.read_text()
        t=t.replace('((TextView) v).getText()', D+'.source((TextView) v)')
        t=t.replace('((TextView) before).getText()', D+'.source((TextView) before)')
        t=t.replace('s.title.getText()', D+'.source(s.title)')
        p.write_text(t)
        changed.add(p)

    has_system_ui = (JAVA / 'dev/peanuts/app/DefaultSaves.java').is_file()

    # Only known dictionary literals at UI call sites; leave persisted values, IDs, comparisons,
    # user-entered names, and protocol strings untouched. Apply to fresh upstream each build.
    methods = r'\.(?:setTitle|setMessage|setPositiveButton|setNegativeButton|setNeutralButton|setContentDescription|setHint|setText|setLabel)\(\s*'
    pattern = re.compile('('+methods+')('+LITERAL+r')(?=\s*[,\)])')
    toast = re.compile(r'(\bToasts?\.makeText\(\s*[^,\n]+,\s*)('+LITERAL+r')(?=\s*,)')
    # Only choice arrays passed to Android display APIs, not arrays used for storage.
    array = re.compile(r'(\.set(?:SingleChoiceItems|MultiChoiceItems|Items)\(\s*)(new (?:String|CharSequence)\[\]\s*\{[^{}]*\}|(?:[A-Za-z_$][\w$]*\.)+[A-Z_][A-Z_0-9]*|(?:items|labels|names|choices))(?=\s*,)')
    skip={'HudSettings.java','Overlay.java'}  # direct text-based logic handled below
    for p in JAVA.rglob('*.java'):
        if I18N in p.parents: continue
        t=p.read_text()
        orig=t
        if p.name not in skip:
            t=pattern.sub(lambda m: m[1]+L+'.tr('+m[2]+')' if m[2] in mapping else m[0], t)
            # In-game panel reads exact row labels for its structural layout.
            if p.name == 'SidePanel.java':
                t=re.sub(r'\b([A-Za-z_$][\w$]*)\.setText\('+re.escape(L)+r'\.tr\(('+LITERAL+r')\)\);',
                         lambda m: D+'.set('+m[1]+', '+m[2]+');', t)
        t=toast.sub(lambda m: m[1]+L+'.tr('+m[2]+')' if m[2] in mapping else m[0], t)
        t=array.sub(lambda m:m[1]+L+'.items('+m[2]+')',t)
        # Explicit dynamic dialog labels and buttons in shared builder are safe since callbacks use indices.
        if p.name in ('GameMenu.java', 'GameRows.java', 'Rail.java') and 'dev/peanuts/ingame' in p.as_posix():
            for old, new in [
                ('t.setText(s);', f'{D}.set(t, s);'),
                ('t.setText(it.title);', f'{D}.set(t, it.title);'),
                ('t.setText(it.title());', f'{D}.set(t, it.title());'),
                ('t.setText(label);', f'{D}.set(t, label);'),
                ('title.setText(titleOf(tab >= 0 && tab < names.length ? names[tab] : ""));', f'{D}.set(title, titleOf(tab >= 0 && tab < names.length ? names[tab] : ""));'),
            ]:
                t=t.replace(old,new)
        if p.name == 'BottomPanel.java':
            for name, val in [('t','s'), ('t','has ? s : ""')]:
                t=t.replace(name+'.setText('+val+');',D+'.set('+name+', '+val+');')
        if p.name == 'Library.java':
            t=t.replace('rb.setText(LibrarySort.HINTS[i] == null ? LibrarySort.LABELS[i] : PUi.joined(LibrarySort.LABELS[i], LibrarySort.HINTS[i]));',
                        D+'.set(rb, LibrarySort.HINTS[i] == null ? LibrarySort.LABELS[i] : PUi.joined(LibrarySort.LABELS[i], LibrarySort.HINTS[i]));')
            t=t.replace('coverChip.setText(b.failed ? "Build stopped" : PUi.joined("Building", b.percent + " %"));',
                        D+'.set(coverChip, b.failed ? "Build stopped" : PUi.joined("Building", b.percent + " %"));')
        if p.name == 'SidePanel.java':
            for name,val in [('fpsNow','Prefs.HEAT_TEXT'), ('fpsNow','runs'), ('b','v == 0 ? "Game owned" : v + " fps"')]:
                t=t.replace(name+'.setText('+val+');',D+'.set('+name+', '+val+');')
        if p.name == 'Library.java':
            t = replace_exact(t, 'findCaption.setText(findText.isEmpty() ? "Find" : findText);',
                              f'findCaption.setText(findText.isEmpty() ? {L}.tr("Find") : findText);', p)
            t = replace_exact(t, 'R.drawable.ic_search, "Find", "Find a game",',
                              f'R.drawable.ic_search, {L}.tr("Find"), {L}.tr("Find a game"),', p)
        if p.parent.name in ('ingame', 'launch'):
            t = localize_play_session(t, p)
        # Format only known UI phrases at their display call sites, not stored values.
        dynamic = {
            'QuickButton.java': [
                ('"Quick menu button: " + name(k)', '"Quick menu button: %s", '+L+'.tr(name(k))'),
                ('name(k) + " is a button games use"', '"%s is a button games use", '+L+'.tr(name(k))'),
                ('no + " Press another button, or Back to cancel."', '"%s Press another button, or Back to cancel.", '+L+'.tr(no)'),
                ('name(k) + " now opens the quick menu in a game"', '"%s now opens the quick menu in a game", '+L+'.tr(name(k))'),
            ],
            'GameSettings.java': [
                ('"GPU timing · " + g.name', '"GPU timing · %s", g.name'),
                ('"Resolution \\u00b7 " + g.name', '"Resolution · %s", g.name'),
                ('"3D scene · " + g.name', '"3D scene · %s", g.name'),
                ('"Game language · " + g.name', '"Game language · %s", g.name'),
                ('"Display · " + g.name', '"Display · %s", g.name'),
                ('"Frame rate cap · " + g.name', '"Frame rate cap · %s", g.name'),
                ('"Extra environment · " + g.name', '"Extra environment · %s", g.name'),
                ('"CRT filter · " + g.name', '"CRT filter · %s", g.name'),
                ('"Aspect ratio · " + g.name', '"Aspect ratio · %s", g.name'),
            ],
            'Library.java': [
                ('"Build " + total + " games?"', '"Build %d games?", total'),
            ],
            'SidePanel.java': [
                ('"Restart the game to apply " + Prefs.paceLabel(chosen) + "."', '"Restart the game to apply %s.", '+L+'.tr(Prefs.paceLabel(chosen))'),
                ('"This game moves in whole frames: " + chosen + " fps runs at " + held + " fps, at full game speed."', '"This game moves in whole frames: %s fps runs at %s fps, at full game speed.", chosen, held'),
            ],
        }
        for old, args in dynamic.get(p.name, []):
            t=t.replace(old, L+'.format('+args+')')
        if p.name == 'QuickButton.java':
            t=t.replace('.setMessage("While it opens the quick menu, the game no longer gets this button: whatever the game does with it stops working. "',
                        '.setMessage('+L+'.tr("While it opens the quick menu, the game no longer gets this button: whatever the game does with it stops working. ")')
            t=t.replace('+ "A button games leave free, such as an extra button on the back of the controller, is better.")',
                        '+ '+L+'.tr("A button games leave free, such as an extra button on the back of the controller, is better."))')
        if p.name == 'Library.java':
            t=t.replace('.setMessage(!PeanutsPrefs.hasKeys(a) ? "Add your keys first in Settings › Console, then build." : "Add your firmware first in Settings › Console, then build.")',
                        '.setMessage('+L+'.tr(!PeanutsPrefs.hasKeys(a) ? "Add your keys first in Settings › Console, then build." : "Add your firmware first in Settings › Console, then build."))')
            t=t.replace('total == 1 ? "Build 1 game?" : '+L+'.format(', 'total == 1 ? '+L+'.tr("Build 1 game?") : '+L+'.format(')
        if p.name=='PadFocus.java':
            t=t.replace('super.setPositiveButton(text,',f'super.setPositiveButton({L}.tr(text),')
        if p.name=='Overlay.java':
            t=replace_exact(t,'master.setText("Show the overlay over the game" + (masterNote != null ? masterNote : ""));',D+'.set(master, "Show the overlay over the game" + (masterNote != null ? masterNote : ""));',p)
        if p.name=='BottomPanel.java':
            for name, value in [('exTitle','e.title'), ('exPlace','e.place'), ('exText','e.text'), ('exNow','e.value'), ('cardState','k.state'), ('buildBody','b.body')]:
                t=replace_exact(t,name+'.setText('+value+');',D+'.set('+name+', '+value+');',p)
            t=t.replace('exDefault.setText("App default: " + e.deflt);','exDefault.setText(String.format('+L+'.tr("App default: %s"), '+L+'.tr(e.deflt)));')
        if p.name=='SidePanel.java':
            for name, value in [('t','TAB_NAMES[i]'),('h','t'),('n','t'),('b','ScreenMode.NAMES[k]'),('b','Prefs.paceLabel(choices[i])'),('cb','opt.label'),('b','p.modeLabel(k)'),('b','names[i]'),('l','what[k]'),('b','PanelLook.NAMES[i]')]:
                t=t.replace(name+'.setText('+value+');',D+'.set('+name+', '+value+');')
        if p.name=='HudSettings.java':
            t=t.replace('((CheckBox) v).getText()', D+'.source((CheckBox) v)').replace('b.getText()',D+'.source(b)')
            t=t.replace('name.setText(title);',f'{D}.set(name, title);').replace('val.setText(names[i] +',f'val.setText({L}.tr(names[i]) +')
            t=t.replace('t.setText(title);', f'{D}.set(t, title);').replace('b.setText(names[i]);', f'{D}.set(b, names[i]);').replace('name.setText("Items");', f'{D}.set(name, "Items");')
            t=t.replace('.setTitle(title)',f'.setTitle({L}.tr(title))').replace('.setNegativeButton("Cancel",',f'.setNegativeButton({L}.tr("Cancel"),')
        t = localize_pause_menu(t, p.name, replace_exact)
        t = localize_system_ui(t, p, replace_exact, has_system_ui)
        # A fully qualified expression can be shadowed by a local variable named
        # "dev" (e.g. AdvancedPage and UserSaves). Import the adapter types instead.
        imports = []
        for fqcn in (D, L):
            if fqcn + '.' in t:
                short = fqcn.rsplit('.', 1)[1]
                t = t.replace(fqcn + '.', short + '.')
                if 'import ' + fqcn + ';' not in t:
                    imports.append('import ' + fqcn + ';')
        if imports:
            t = re.sub(r'(?m)^(package [\w.]+;)', lambda m: m[1] + '\n\n' + '\n'.join(imports), t, count=1)
        if t!=orig:
            p.write_text(t); changed.add(p)
    # Dynamic labels must be formatted before the display adapter sees them.
    def hook(rel, pairs):
        p = ROOT / rel
        t = p.read_text()
        for old, new in pairs:
            t = replace_exact(t, old, new, p)
        for fqcn in (D, L):
            if fqcn + '.' in t:
                short = fqcn.rsplit('.', 1)[1]
                t = t.replace(fqcn + '.', short + '.')
                if 'import ' + fqcn + ';' not in t:
                    t = re.sub(r'(?m)^(package [\w.]+;)', lambda m: m[1] + '\nimport ' + fqcn + ';', t, count=1)
        p.write_text(t); changed.add(p)

    base = 'app/src/main/java/'
    hook(base+'dev/peanuts/app/Ui.java', [
        ('t.setText("●  " + s)', 't.setText("●  " + '+D+'.display(s))'),
        ('new android.text.SpannableString("●  " + s)', 'new android.text.SpannableString("●  " + '+D+'.display(s))'),
        ('text(a, "!  " + s,', 'text(a, "!  " + '+D+'.display(s),'),
    ])
    hook(base+'dev/peanuts/ui/PUi.java', [
        ('t.setText(TextUtils.concat("●  ", s))', 't.setText(TextUtils.concat("●  ", '+D+'.display(s)))'),
        ('text(a, "!  " + s,', 'text(a, "!  " + '+D+'.display(s),'),
    ])
    hook(base+'dev/peanuts/ui/Library.java', [
        ('"All " + all', L+'.format("All %d", all)'),
        ('"Ready " + ready', L+'.format("Ready %d", ready)'),
        ('"Build needed " + toBuild', L+'.format("Build needed %d", toBuild)'),
        ('new SpannableString("Building " + building)', 'new SpannableString('+L+'.format("Building %d", building))'),
        ('R.color.pn_primary)), 9, s.length()', 'R.color.pn_primary)), s.toString().lastIndexOf(" ") + 1, s.length()'),
    ])
    hook(base+'dev/peanuts/ui/PrepareCover.java', [
        ('"For the graphics driver " + driver', L+'.format("For the graphics driver %s", driver)'),
        ('count.setText(PUi.joined("Preparing shaders", String.format(Locale.US, "%,d of %,d", done, total), (int) (100L * done / total) + "%"))',
         D+'.set(count, PUi.joined("Preparing shaders", '+L+'.format("%,d of %,d", done, total), (int) (100L * done / total) + "%"))'),
    ])
    hook(base+'dev/peanuts/ui/StartView.java', [('status.setText(s)', D+'.set(status, s)')])
    hook(base+'dev/peanuts/ui/GameStats.java', [
        ('String.format(Locale.ROOT, "%dh%02d", minutes / 60, minutes % 60) : minutes + "m"',
         L+'.format("%1$dh%2$02d", minutes / 60, minutes % 60) : '+L+'.format("%1$dm", minutes)'),
    ])
    hook(base+'dev/peanuts/ui/StatsView.java', [
        ('fpsSource.setText(displayed >= 0 ? "Displayed FPS" : "Game FPS");',
         D+'.set(fpsSource, displayed >= 0 ? "Displayed FPS" : "Game FPS");'),
        ('R.drawable.ic_settings, "Stats settings",', 'R.drawable.ic_settings, '+L+'.tr("Stats settings"),'),
        ('{StatsConfig.BAT, "Power",', '{StatsConfig.BAT, "Battery",'),
        ('"CPU cap " + Math.round(cap * 100) + "%"', L+'.format("CPU cap %1$d%%", Math.round(cap * 100))'),
        ('bento ? (peaked ? "\\u25B2" + socPeak + "\\u00B0 peak" : "Now") : peaked ? "Temp \\u25B2" + socPeak + "\\u00B0" : "Temp"',
         'bento ? (peaked ? '+L+'.format("▲%1$d° peak", socPeak) : '+L+'.tr("Now")) : peaked ? '+L+'.format("Temp ▲%1$d°", socPeak) : '+L+'.tr("Temp")'),
        ('lab.setText(charging ? "Charging" : left < 0 ? "Battery" : PUi.joined("Bat", until));',
         D+'.set(lab, charging ? "Charging" : left < 0 ? "Battery" : PUi.joined('+L+'.tr("Bat"), until));'),
        ('b.setText(names[i]);', D+'.set(b, names[i]);'),
        ('b.setText(labels[i]);', D+'.set(b, labels[i]);'),
        ('b.setText(label);', D+'.set(b, label);'),
        ('new String[] {"Last 30 s", "Live"}', 'new String[] {"Last 30 s", "Real time"}'),
        ('PUi.text(c, "Brightness", 16', 'PUi.text(c, '+L+'.tr("Brightness"), 16'),
        ('String.format(Locale.ROOT, "game %.0f fps", rate)', L+'.format("Game %1$.0f FPS", rate)'),
        ('R.drawable.ic_back, backLabel,', 'R.drawable.ic_back, '+L+'.tr(backLabel),'),
        ('modeText.setText((mode == 1 ? "Docked" : mode == 0 ? "Handheld" : "Live") +', 'modeText.setText('+L+'.tr(mode == 1 ? "Docked" : mode == 0 ? "Handheld" : "Live") +'),
        ('modeText.setText((m == 0 ? "Docked" : "Handheld") +', 'modeText.setText('+L+'.tr(m == 0 ? "Docked" : "Handheld") +'),
        ('return "30 FPS (hot)";', 'return '+L+'.tr("30 FPS (hot)");'),
        ('return a;\n        String b = h.capLabel', 'return '+L+'.tr(a);\n        String b = h.capLabel'),
        ('return a + " \\u2192 " + b;', 'return '+L+'.tr("Game".equals(a) ? "Game owned" : a) + " \\u2192 " + '+L+'.tr("Game".equals(b) ? "Game owned" : b);'),
        ('thrText.setText(now == GameStats.COOL ? "Cool" : now == GameStats.WARM ? "Warm" : now == GameStats.THROTTLING ? "Throttling" : "GPU-bound")', D+'.set(thrText, now == GameStats.COOL ? "Cool" : now == GameStats.WARM ? "Warm" : now == GameStats.THROTTLING ? "Throttling" : "GPU-bound")'),
    ])
    hook(base+'dev/peanuts/app/GameSettings.java', [
        ('setSingleChoiceItems(L10n.items(names), filling(a, g)', 'setSingleChoiceItems(names, filling(a, g)'),
        ('v.setEnabled(enabled[position]); v.setAlpha', 'if (v instanceof TextView) '+D+'.set((TextView) v, labels[position]); v.setEnabled(enabled[position]); v.setAlpha'),
        ('"Optional: the game plays as it does now. This version of " + a.getString(R.string.app_name) + " makes shaders with an updated translator. "',
         L+'.format("Optional: the game plays as it does now. This version of %s makes shaders with an updated translator.", a.getString(R.string.app_name)) + " "'),
        ('+ "Updating makes this game\'s shaders again on the phone, which can take a long time for a big game: keep the phone charging."',
         '+ '+L+'.tr("Updating makes this game\'s shaders again on the phone, which can take a long time for a big game: keep the phone charging.")'),
    ])
    hook(base+'dev/peanuts/app/MainActivity.java', [
        ('ShaderLibs.LEGACY_WARNING', L+'.tr(ShaderLibs.LEGACY_WARNING)'),
    ])
    hook('app/src/ondevice/java/dev/peanuts/app/Job.java', [
        ('return "under a minute left";', 'return '+L+'.tr("under a minute left");'),
        ('"about " + m + " min left"', L+'.format("about %d min left", m)'),
        ('String.format(Locale.getDefault(), "about %d h %02d min left",', L+'.format("about %d h %02d min left",'),
    ])
    hook(base+'dev/peanuts/app/ShaderLibs.java', [
        ('String.format(Locale.ROOT, "about %d-%d minutes",', L+'.format("about %d-%d minutes",'),
        ('(paused ? "Ready · shader update paused" : "Ready · updating shaders") + count', L+'.tr(paused ? "Ready · shader update paused" : "Ready · updating shaders") + count'),

    ])
    hook('app/src/ondevice/java/dev/peanuts/app/Ondevice.java', [
        ('String.format(Locale.getDefault(), "Making %,d new shaders for this phone, %s, in the background. The other %,d are kept from before.",',
         L+'.format("Making %,d new shaders for this phone, %s, in the background. The other %,d are kept from before.",'),
        ('"Making the game\'s shaders for this phone, " + (p != null ? ShaderLibs.minutesText(p.shaderTotal) : "about 20 to 35 minutes") + ", in the background."',
         L+'.format("Making the game\'s shaders for this phone, %s, in the background.", p != null ? ShaderLibs.minutesText(p.shaderTotal) : '+L+'.tr("about 20 to 35 minutes"))'),
        ('"Converting the game\'s code takes a few minutes. " + shadersText(pd, r.titleId)', L+'.tr("Converting the game\'s code takes a few minutes.") + " " + shadersText(pd, r.titleId)'),
        ('"Converting the game\'s code takes a few minutes. Then the app makes its shaders for this phone, " + ShaderLibs.jobMinutesText(Profile.of(r.titleId).shaderTotal) + ", in the background."',
         L+'.format("Converting the game\'s code takes a few minutes. Then the app makes its shaders for this phone, %s, in the background.", ShaderLibs.jobMinutesText(Profile.of(r.titleId).shaderTotal))'),
        ('code ? "Prepare again" : "Prepare", (d, w)', L+'.tr(code ? "Prepare again" : "Prepare"), (d, w)'),
        ('setNeutralButton("Pick another pack folder",', 'setNeutralButton('+L+'.tr("Pick another pack folder"),'),

        ('"Prepare " + prof.name + "?"', L+'.format("Prepare %s?", '+L+'.tr(prof.name))'),
        ('String text = String.format(Locale.getDefault(), "%s, %d DLC.', 'String text = '+L+'.format("%s, %d DLC.'),
        ('(!shown.isEmpty() ? PrepareText.capital(shown) : r.version == 0 ? "Base game" : "With an update") + (r.untested ? ", an untested game version" : "")',
         L+'.tr(!shown.isEmpty() ? PrepareText.capital(shown) : r.version == 0 ? "Base game" : "With an update") + (r.untested ? '+L+'.tr(", an untested game version") : "")'),
        ('ShaderLibs.jobMinutesText(prof.shaderTotal), r.free', L+'.tr(ShaderLibs.jobMinutesText(prof.shaderTotal)), r.free'),
        ('setPositiveButton("Prepare",', 'setPositiveButton('+L+'.tr("Prepare"),'),
        ('setNegativeButton("Cancel",', 'setNegativeButton('+L+'.tr("Cancel"),'),
        ('go.setText(running ? "Pause" : "done".equals(st) && !job.apkChanged() ? "Prepare again" : failed ? "Retry" : "pending".equals(st) ? "Start" : "Resume")',
         D+'.set(go, running ? "Pause" : "done".equals(st) && !job.apkChanged() ? "Prepare again" : failed ? "Retry" : "pending".equals(st) ? "Start" : "Resume")'),
    ])
    hook(base+'dev/peanuts/app/InGamePanel.java', [
        ('"Open the in-game panel".contentEquals(', L+'.tr("Open the in-game panel").contentEquals('),
    ])
    hook(base+'dev/peanuts/ui/GameSheet.java', [
        ('"What the build needs: the .nup it imports and the pack it makes, a rough "\n                + "estimate. A warning never stops Build: the build checks the space itself before it imports."',
         L+'.tr("What the build needs: the .nup it imports and the pack it makes, a rough estimate. A warning never stops Build: the build checks the space itself before it imports.")'),
    ])
    hook(base+'dev/peanuts/app/SiteUpload.java', [
        ('"The report about " + game + " was not sent: " + r.error()', L+'.format("The report about %1$s was not sent: %2$s", game, r.error())'),
        ('"The report about " + game + " could not be sent."', L+'.format("The report about %1$s could not be sent.", game)'),
    ])
    hook(base+'dev/peanuts/app/SiteSend.java', [
        ('ArrayAdapter<String> ad = new ArrayAdapter<>(a, android.R.layout.simple_spinner_item, all);',
         'ArrayAdapter<CharSequence> ad = new ArrayAdapter<>(a, android.R.layout.simple_spinner_item, '+L+'.items(all));'),
        ('t.append("\\nThe log, as ").append(d.logName == null ? "run.log" : d.logName)\n                        .append(size > PREVIEW ? " (" + dev.peanuts.build.BuildLogBundle.size(Math.min(size, SiteRules.LOG_UNPACKED_MAX)) + " at most; its end is shown here):\\n\\n" : ":\\n\\n")',
         't.append(size > PREVIEW ? '+L+'.format("\\nThe log, as %1$s (%2$s at most; its end is shown here):\\n\\n", d.logName == null ? "run.log" : d.logName, dev.peanuts.build.BuildLogBundle.size(Math.min(size, SiteRules.LOG_UNPACKED_MAX))) : '+L+'.format("\\nThe log, as %1$s:\\n\\n", d.logName == null ? "run.log" : d.logName))'),
    ])
    hook(base+'dev/peanuts/ingame/GameMenu.java', [
        ('note.setText(s == null ? "" : s);', D+'.set(note, s == null ? "" : s);'),
        ('value.setText(v == null ? "" : v);', D+'.set(value, v == null ? "" : v);'),
    ])
    hook(base+'dev/peanuts/ingame/Doctor.java', [
        ('Math.abs(d) + " fps " + (d > 0 ? "more" : "less") + " than last time"',
         L+'.format(d > 0 ? "%1$d fps more than last time" : "%1$d fps less than last time", Math.abs(d))'),
    ])
    hook(base+'dev/peanuts/ingame/PeanutsTab.java', [
        ('played.setText(min < 1 ? "Just started" : GameStats.duration(min));',
         'played.setText(min < 1 ? '+L+'.tr("Just started") : GameStats.duration(min));'),
        ('against.setText(line);', D+'.set(against, line);'),
    ])
    hook(base+'dev/peanuts/ui/Sheet.java', [
        ('p[0].setText(t);', D+'.set(p[0], t);'),
        ('p[1].setText(m);', D+'.set(p[1], m);'),
    ])
    hook(base+'dev/peanuts/ui/KitImportUi.java', [
        ('"This kit was not used: " + message.trim()', '"This kit was not used: " + '+L+'.tr(message.trim())'),
    ])
    hook(base+'dev/peanuts/app/ShaderLibs.java', [
        ('return UNKNOWN_MINUTES;', 'return '+L+'.tr(UNKNOWN_MINUTES);'),
        ('String.format(l, "%,d shaders", n) : "the game\'s shaders"',
         'String.format(l, '+L+'.tr("%,d shaders"), n) : '+L+'.tr("the game\'s shaders")'),
    ])
    hook(base+'dev/peanuts/ui/StatsView.java', [
        ('fgText.setText(fg + ', 'fgText.setText('+L+'.tr(fg) + '),
    ])
    hook(base+'dev/peanuts/ingame/SaveTimeline.java', [
        ('say.setText(why);', D+'.set(say, why);'),
    ])
    hook(base+'dev/peanuts/ingame/Rail.java', [
        ('help.setText(line == null ? "" : line);', D+'.set(help, line == null ? "" : line);'),
        ('item.setContentDescription(name);', 'item.setContentDescription('+L+'.tr(name));'),
        ('a.setContentDescription(label);', 'a.setContentDescription('+L+'.tr(label));'),
    ])
    hook(base+'dev/peanuts/app/SidePanel.java', [
        ('setContentDescription(TAB_NAMES[i] + " tab, "', 'setContentDescription('+L+'.tr(TAB_NAMES[i]) + " tab, "'),
        ('p.measureText(TAB_NAMES[i])', 'p.measureText('+L+'.tr(TAB_NAMES[i]))'),
        ('(on ? ", selected" : "")', '(on ? '+L+'.tr(", selected") : "")'),
    ])
    # Localize displayed dates only. The stamp in a save's filename is fixed.
    date = ('ofPattern("d MMMM yyyy", Locale.ENGLISH)', 'ofPattern('+L+'.tr("d MMMM yyyy"), Locale.ENGLISH)')
    hook(base+'dev/peanuts/ingame/SaveNames.java', [
        date,
        ('ofPattern("EEEE", Locale.ENGLISH)', 'ofPattern("EEEE", '+L+'.displayLocale())'),
        ('"EEE HH:mm" : "d MMM", Locale.ENGLISH', '"EEE HH:mm" : '+L+'.tr("d MMM"), '+L+'.displayLocale()'),
    ])
    hook(base+'dev/peanuts/ingame/SessionCard.java', [
        date, ('c.drawText(f.numbers[i][1],', 'c.drawText('+L+'.tr(f.numbers[i][1]),'),
    ])
    # Run last, so structural hooks above always match the original English.
    for root in (JAVA, ROOT / 'app/src/ondevice/java'):
        for path in root.rglob('*.java'):
            if path.stem not in parts: continue
            original = path.read_text()
            result = localize_parts(original, parts[path.stem])
            if result != original:
                if 'import ' + L + ';' not in result:
                    result = re.sub(r'(?m)^(package [\w.]+;)', r'\1\n\nimport '+L+';', result, count=1)
                path.write_text(result)
                changed.add(path)
    print(f'Materialized {len(mapping)} label mappings and {len(changed)} generated UI source files.')

if __name__ == '__main__':
    apply()
