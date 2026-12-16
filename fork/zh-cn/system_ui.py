"""Translate composed text at the library and system display boundaries."""

L = 'dev.peanuts.i18n.L10n'


LIBRARY = {
    'PlayTogetherCard.java': [
        ('return n == 1 ? "1 room nearby: " + name + "\'s room" : n + " rooms nearby";',
         'return n == 1 ? L10n.format("1 room nearby: %1$s", L10n.format("%1$s\'s room", name)) : L10n.format("%1$d rooms nearby", n);'),
    ],
    'PlayTogether.java': [
        ('LocalText.where(g.name)',
         'L10n.format("%1$s, on this Wi-Fi", g.name)'),
        ('.setNegativeButton(LocalText.CLOSE,',
         '.setNegativeButton(L10n.tr(LocalText.CLOSE),'),
        ('String n = LocalText.nearby(RoomBrowser.nearby(rooms, titleId));',
         'int count = RoomBrowser.nearby(rooms, titleId);\n            String n = count < 1 ? null : count == 1 ? L10n.tr("1 room nearby") : L10n.format("%1$d rooms nearby", count);'),
    ],
    'BottomPanel.java': [
        ('"Companion " + k.companion', 'L10n.format("Companion %1$s", k.companion)'),
        ('cardMark.setContentDescription(k.state)', 'cardMark.setContentDescription(L10n.tr(k.state))'),
        ('AboutPage.number(n) + " cracked"', 'L10n.format("%1$s cracked", AboutPage.number(n))'),
        ('AboutPage.number(m) + (reached ? ", reached" : "")',
         'reached ? L10n.format("%1$s, reached", AboutPage.number(m)) : AboutPage.number(m)'),
        ('return "TODAY";', 'return L10n.tr("TODAY");'),
        ('return "YESTERDAY";', 'return L10n.tr("YESTERDAY");'),
        ('return days + "D AGO";', 'return L10n.format("%1$dD AGO", days);'),
        ('SimpleDateFormat("MMM d",', 'SimpleDateFormat(L10n.tr("MMM d"),'),
        ('return "Last played today";', 'return L10n.tr("Last played today");'),
        ('return "Last played yesterday";', 'return L10n.tr("Last played yesterday");'),
        ('return "Last played " + days + " days ago";', 'return L10n.format("Last played %1$d days ago", days);'),
        ('return "Last played on " + java.text.DateFormat.getDateInstance(java.text.DateFormat.MEDIUM).format(new java.util.Date(at));',
         'return L10n.format("Last played on %1$s", java.text.DateFormat.getDateInstance(java.text.DateFormat.MEDIUM).format(new java.util.Date(at)));'),
    ],
    'Library.java': [
        ('return p.isEmpty() ? "Queued" : "Queued, " + p;',
         'return p.isEmpty() ? L10n.tr("Queued") : L10n.format("Queued, %1$s", p.replace(" of ", L10n.tr(" of ")));'),
        ('"The build of " + name + " stops. What it made so far is kept, and the next build goes on from there."',
         'L10n.format("The build of %1$s stops. What it made so far is kept, and the next build goes on from there.", name)'),
        ('(ask ? "" : ", for later")', '(ask ? "" : L10n.tr(", for later"))'),
        ('(k.askFound ? "" : ", for later")', '(k.askFound ? "" : L10n.tr(", for later"))'),
        ('k.state + ", " + unsignedMark', 'L10n.format("%1$s, %2$s", L10n.tr(k.state), L10n.tr(unsignedMark))'),
        ('i.body = (d.isEmpty() ? "Working" : d.endsWith(".") ? d.substring(0, d.length() - 1) : d) + ". It goes on with the screens off.";',
         '''String detail = d.isEmpty() ? L10n.tr("Working") : L10n.tr(d);
            if (detail.endsWith(".") || detail.endsWith("。")) detail = detail.substring(0, detail.length() - 1);
            i.body = L10n.format("%1$s. It goes on with the screens off.", detail);'''),
        ('"the game at " + versionWords(t, LibraryScanner.baseVersion(t)) : "the game"',
         'L10n.format("the game at %1$s", versionWords(t, LibraryScanner.baseVersion(t))) : L10n.tr("the game")'),
        ('items.add("update " + versionWords(t, u));', 'items.add(L10n.format("update %1$s", versionWords(t, u)));'),
        ('items.add(n == 1 ? "1 DLC" : n + " DLC");', 'items.add(L10n.format("%1$d DLC", n));'),
        ('''StringBuilder s = new StringBuilder("Found ");
        for (int i = 0; i < items.size(); i++) s.append(i == 0 ? "" : i == items.size() - 1 ? " and " : ", ").append(items.get(i));
        s.append('.');
        if (t.versionState == LibraryScanner.VersionState.UNSUPPORTED && t.recommendedVersion > 0) s.append(" This app supports ").append(versionWords(t, t.recommendedVersion)).append('.');
        return s.toString();''',
         '''StringBuilder found = new StringBuilder();
        for (int i = 0; i < items.size(); i++) {
            found.append(i == 0 ? "" : L10n.tr(i == items.size() - 1 ? " and " : ", ")).append(items.get(i));
        }
        String supported = t.versionState == LibraryScanner.VersionState.UNSUPPORTED && t.recommendedVersion > 0
                ? L10n.format(" This app supports %1$s.", versionWords(t, t.recommendedVersion)) : "";
        return L10n.format("Found %1$s.", found) + supported;'''),
    ],
    'UpdateFound.java': [
        ('''String d = f.dlcs.isEmpty() ? "" : f.dlcs.size() == 1 ? "1 add-on" : f.dlcs.size() + " add-ons";
        if (f.update > 0) return "Update " + updateName + (d.isEmpty() ? "" : " and " + d) + " found";
        return (f.dlcs.size() == 1 ? "An add-on" : d.substring(0, 1).toUpperCase(Locale.ROOT) + d.substring(1)) + " found";''',
         '''int count = f.dlcs.size();
        if (f.update > 0) {
            if (count == 0) return L10n.format("Update %1$s found", updateName);
            if (count == 1) return L10n.format("Update %1$s and 1 add-on found", updateName);
            return L10n.format("Update %1$s and %2$d add-ons found", updateName, count);
        }
        return count == 1 ? L10n.tr("An add-on found") : L10n.format("%1$d add-ons found", count);'''),
    ],
}


SYSTEM = {
    'Folders.java': [
        ('''has ? "Or play the app's own copy, saved " + DefaultSaves.when(SaveCompare.newest(app)) + ", from before the saves folder was set or last "
                + "turned off: it is copied into the saves folder, and the game plays it from there. The copy in the app stays as it is."
                : "Or start a new save there: the game starts with no save."''',
         '''has ? L10n.format("Or play the app's own copy, saved %1$s, from before the saves folder was set or last turned off: it is copied into the saves folder, and the game plays it from there. The copy in the app stays as it is.", DefaultSaves.when(SaveCompare.newest(app)))
                : L10n.tr("Or start a new save there: the game starts with no save.")'''),
        ('has ? "Use the app\'s copy" : "Start a new save"', 'L10n.tr(has ? "Use the app\'s copy" : "Start a new save")'),
    ],
    'ClearDataPage.java': [
        ('''folder == null ? "Your saves, " + size(saves) + "." : "The saves in the app's storage, " + size(saves) + ". Your saves folder "
                + folder + " stays: set it again in Settings › Library afterwards, and your games play their saves from it again."''',
         '''folder == null ? L10n.format("Your saves, %1$s.", size(saves)) : L10n.format("The saves in the app's storage, %1$s. Your saves folder %2$s stays: set it again in Settings › Library afterwards, and your games play their saves from it again.", size(saves), folder)'''),
    ],
    'GameActivity.java': [
        ('''"Your save was copied into " + into + " (" + app + "). The old folder " + old + " is kept as it was."''',
         '''L10n.format("Your save was copied into %1$s (%2$s). The old folder %3$s is kept as it was.", into, app, old)'''),
        ('''"Your save could not be copied into " + into + " (" + r.message + "). This start plays it where it is, " + old + "."''',
         '''L10n.format("Your save could not be copied into %1$s (%2$s). This start plays it where it is, %3$s.", into, r.message, old)'''),
    ],
    'TouchControls.java': [
        ('"Remove the layout " + s.active.name + "?"', 'L10n.format("Remove the layout %1$s?", s.active.name)'),
        ('"This game uses its layout " + Presets.remove(s).active.name + " instead."',
         'L10n.format("This game uses its layout %1$s instead.", Presets.remove(s).active.name)'),
        ('"Color: " + (c.color == null ? "as the others" : c.color)', 'L10n.format("Color: %1$s", c.color == null ? L10n.tr("as the others") : c.color)'),
        ('title + ": look"', 'L10n.format("%1$s: look", L10n.tr(title))'),
        ('title + ": color"', 'L10n.format("%1$s: color", L10n.tr(title))'),
    ],
    'Library.java': [
        ('findText.isEmpty() ? "Find a game" : "Find: " + findText',
         'findText.isEmpty() ? L10n.tr("Find a game") : L10n.format("Find: %1$s", findText)'),
        ('"View: " + HomeViews.NAMES[homeView] + ". Press for the next view, hold to choose"',
         'L10n.format("View: %1$s. Press for the next view, hold to choose", L10n.tr(HomeViews.NAMES[homeView]))'),
    ],
    'DefaultSaves.java': [
        ('"The save was not copied: " + e', 'L10n.format("The save was not copied: %1$s", e)'),
        ('root != null ? root : "the app\'s storage"', 'root != null ? root : L10n.tr("the app\'s storage")'),
        ('? "never" : new java.text.SimpleDateFormat', '? L10n.tr("never") : new java.text.SimpleDateFormat'),
        ('r.stop != null ? "Saves folder not changed" : to != null ? "Saves folder set" : "Saves folder turned off"',
         'L10n.tr(r.stop != null ? "Saves folder not changed" : to != null ? "Saves folder set" : "Saves folder turned off")'),
        ('''new StringBuilder(d.label).append(" has a different save in each place.\\n\\n")
                .append("Played until now, in ").append(where(from)).append(": saved ").append(when(d.from)).append(fromNewer ? " (newer)" : "").append('\\n')
                .append("In ").append(where(to)).append(": saved ").append(when(d.there)).append(!tie && !fromNewer ? " (newer)" : "")
                .append("\\n\\nThe one you keep plays. Nothing is deleted: a save copied over is backed up first.")''',
         '''new StringBuilder(L10n.format("%1$s has a different save in each place.", d.label)).append("\\n\\n")
                .append(L10n.format("Played until now, in %1$s: saved %2$s", where(from), when(d.from))).append(fromNewer ? L10n.tr(" (newer)") : "").append('\\n')
                .append(L10n.format("In %1$s: saved %2$s", where(to), when(d.there))).append(!tie && !fromNewer ? L10n.tr(" (newer)") : "")
                .append("\\n\\n").append(L10n.tr("The one you keep plays. Nothing is deleted: a save copied over is backed up first."))'''),
        ('''new StringBuilder("The times come from the save's files, and a folder that another app or a sync app writes can keep old times, so check them.")
                .append("\\n\\nKeep the one played until now: it is copied into ").append(where(to))
                .append(", and the one there is backed up first (the game's Saves tab › Restore saves lists it).")
                .append("\\nKeep the one in ").append(where(to)).append(": nothing is copied.")
                .append("\\n\\nEither way, the save in ").append(where(from)).append(" stays as it is.");''',
         '''new StringBuilder(L10n.tr("The times come from the save's files, and a folder that another app or a sync app writes can keep old times, so check them."))
                .append("\\n\\n").append(L10n.format("Keep the one played until now: it is copied into %1$s, and the one there is backed up first (the game's Saves tab › Restore saves lists it).", where(to)))
                .append('\\n').append(L10n.format("Keep the one in %1$s: nothing is copied.", where(to)))
                .append("\\n\\n").append(L10n.format("Either way, the save in %1$s stays as it is.", where(from)));'''),
        ('s.append("Copied: ").append(String.join(", ", done)).append(". The save that was there is backed up: the game\'s Saves tab › Restore saves lists it.");',
         's.append(L10n.format("Copied: %1$s. The save that was there is backed up: the game\'s Saves tab › Restore saves lists it.", String.join(L10n.tr(", "), done)));'),
        ('''.append("Not copied: ").append(String.join("; ", failed))
                        .append(". ").append(NOT_CHANGED).append(" The one played until now is still where it was, and plays.")''',
         '''.append(L10n.format("Not copied: %1$s. %2$s", String.join("; ", failed), L10n.tr(NOT_CHANGED)))
                        .append(L10n.tr(" The one played until now is still where it was, and plays."))'''),
        ('''s.append(asks ? "Each game's save goes into " : "Each game's save is now in ").append(where(to)).append(to != null ? ", in a folder named after its title ID" : "")
                    .append(asks ? ", once you have chosen which save plays for the games below." : ".");''',
         '''String place = to != null ? L10n.format("%1$s, in a folder named after its title ID", where(to)) : where(to);
            s.append(L10n.format(asks ? "Each game's save goes into %1$s, once you have chosen which save plays for the games below."
                    : "Each game's save is now in %1$s.", place));'''),
        ('s.append("\\n\\nCopied: ").append(String.join(", ", r.copied)).append(". The old copies stay where they were: nothing was deleted.");',
         's.append("\\n\\n").append(L10n.format("Copied: %1$s. The old copies stay where they were: nothing was deleted.", String.join(L10n.tr(", "), r.copied)));'),
        ('s.append("\\n\\nAlready there, the same save: ").append(String.join(", ", r.same)).append(\'.\');',
         's.append("\\n\\n").append(L10n.format("Already there, the same save: %1$s.", String.join(L10n.tr(", "), r.same)));'),
        ('s.append("\\n\\nA different save in each place: ").append(String.join(", ", n)).append(". You choose next which one plays.");',
         's.append("\\n\\n").append(L10n.format("A different save in each place: %1$s. You choose next which one plays.", String.join(L10n.tr(", "), n)));'),
        ('s.append("\\n\\nA game with its own save folder (its Folders) keeps that one.");',
         's.append("\\n\\n").append(L10n.tr("A game with its own save folder (its Folders) keeps that one."));'),
    ],
    'ModCatalogUi.java': [
        ('all.get(0).name + ", tested in Peanuts Native" : all.size() + " mods tested in Peanuts Native"',
         'L10n.format("%1$s, tested in Peanuts Native", all.get(0).name) : L10n.format("%1$d mods tested in Peanuts Native", all.size())'),
        ('"Its download page on " + host(src.link()) + ", in your browser. Add the zip with Add mod."',
         'L10n.format("Its download page on %1$s, in your browser. Add the zip with Add mod.", host(src.link()))'),
        ('"Converts it for your version of " + g.name + " when you add it"',
         'L10n.format("Converts it for your version of %1$s when you add it", g.name)'),
        ('"Works on " + s.game + " with its mod kit"', 'L10n.format("Works on %1$s with its mod kit", s.game)'),
        ('"Works on " + s.game', 'L10n.format("Works on %1$s", s.game)'),
        ('"Does not work on " + s.game', 'L10n.format("Does not work on %1$s", s.game)'),
        ('"By " + e.by + ". From " + host(e.site != null ? e.site : e.source().link()) + "."',
         'L10n.format("By %1$s. From %2$s.", e.by, host(e.site != null ? e.site : e.source().link()))'),
        ('''e.name + " comes from its makers' site, " + host(src.link()) + ". Download it there, then open the download with Add mod, or share it with Peanuts Native."''',
         '''L10n.format("%1$s comes from its makers' site, %2$s. Download it there, then open the download with Add mod, or share it with Peanuts Native.", e.name, host(src.link()))'''),
        ('"It was made for another version of " + g.name + ". Its mod kit converts it for yours when you add it."',
         'L10n.format("It was made for another version of %1$s. Its mod kit converts it for yours when you add it.", g.name)'),
        ('"Get " + e.name', 'L10n.format("Get %1$s", e.name)'),
        ('"No app here opens web pages. Open " + link + " on another device."',
         'L10n.format("No app here opens web pages. Open %1$s on another device.", link)'),
    ],
    'TouchPage.java': [
        ('title = "Replace your layout and colors?";', 'title = L10n.tr("Replace your layout and colors?");'),
        ('m.append("The layout for all games, the colors and the settings become the file\'s");',
         'm.append(L10n.tr("The layout for all games, the colors and the settings become the file\'s"));'),
        ('games.size() == 1 ? ", and so do one game\'s own layout and settings" : ", and so do " + games.size() + " games\' own layouts and settings"',
         'games.size() == 1 ? L10n.tr(", and so do one game\'s own layout and settings") : L10n.format(", and so do %1$d games\' own layouts and settings", games.size())'),
        ('m.append(". Other games keep theirs.");', 'm.append(L10n.tr(". Other games keep theirs."));'),
        ('m.append("The layout for all games and the colors become the file\'s. Games with their own layout keep it.");',
         'm.append(L10n.tr("The layout for all games and the colors become the file\'s. Games with their own layout keep it."));'),
        ('ra ? "Use the RetroArch layout?" : "Use the " + from + " profile?"',
         'ra ? L10n.tr("Use the RetroArch layout?") : L10n.format("Use the %1$s profile?", from)'),
        ('''m.append("The layout for all games on this screen becomes the ").append(ra ? "overlay's " : "profile's ").append(b.taken)
                    .append(" controls; the ones it does not have are hidden. The colors, other screens and games with their own layout stay.");''',
         '''m.append(L10n.format("The layout for all games on this screen becomes the %1$s %2$d controls; the ones it does not have are hidden. The colors, other screens and games with their own layout stay.", L10n.tr(ra ? "overlay's" : "profile's"), b.taken));'''),
        ('skins.size() == 1 ? "Use the skin " + skins.values().iterator().next().name + "?" : "Use these skins?"',
         'skins.size() == 1 ? L10n.format("Use the skin %1$s?", skins.values().iterator().next().name) : L10n.tr("Use these skins?")'),
        ('m.append("It is kept on this device and used for all games.");',
         'm.append(L10n.tr("It is kept on this device and used for all games."));'),
        ('''m.append(b.whole ? " Its skins come with it: " + String.join(", ", names) + "." : " Its skin " + String.join(", ", names) + " is kept on this device and used for all games.");''',
         '''m.append(L10n.format(b.whole ? " Its skins come with it: %1$s." : " Its skin %1$s is kept on this device and used for all games.", String.join(L10n.tr(", "), names)));'''),
        ('m.append(" The skin ").append(old.name).append(" on this device is replaced.");',
         'm.append(L10n.format(" The skin %1$s on this device is replaced.", old.name));'),
        ('''m.append(designs.size() == 1 ? " Your design " + designs.get(0) + " is replaced by the file's." : " Your designs " + String.join(", ", designs) + " are replaced by the file's.");''',
         '''m.append(L10n.format(designs.size() == 1 ? " Your design %1$s is replaced by the file's." : " Your designs %1$s are replaced by the file's.", String.join(L10n.tr(", "), designs)));'''),
        ('m.append(" Left out, as there is no place for them here: ").append(String.join(", ", b.left)).append(\'.\');',
         'm.append(L10n.format(" Left out, as there is no place for them here: %1$s.", String.join(L10n.tr(", "), b.left)));'),
        ('m.append(" Made by a newer Peanuts: what this version does not use is kept and goes out again with Export.");',
         'm.append(L10n.tr(" Made by a newer Peanuts: what this version does not use is kept and goes out again with Export."));'),
    ],
    'TouchSkins.java': [
        ('"As for all games: " + all', 'L10n.format("As for all games: %1$s", L10n.tr(all))'),
        ('game + ": its own"', 'L10n.format("%1$s: its own", game)'),
        ('"Delete " + s.name + "?"', 'L10n.format("Delete %1$s?", s.name)'),
        ('"Replace " + old.name + "?"', 'L10n.format("Replace %1$s?", old.name)'),
        ('''"The skin " + old.name + (old.version != null ? " " + old.version : "") + " on this device becomes " + s.name + (s.version != null ? " " + s.version : "") + "."''',
         '''L10n.format("The skin %1$s on this device becomes %2$s.", old.name + (old.version != null ? " " + old.version : ""), s.name + (s.version != null ? " " + s.version : ""))'''),
        ('s.name + " imported and in use"', 'L10n.format("%1$s imported and in use", s.name)'),
        ('why + " Nothing was changed."', 'L10n.format("%1$s Nothing was changed.", L10n.tr(why))'),
    ],
}


def localize_system_ui(text, path, replace_exact, upstream):
    """Apply UI templates without translating routing keys, save paths or mod names."""
    for old, new in LIBRARY.get(path.name, ()):
        text = replace_exact(text, old, new.replace('L10n.', L + '.'), path)
    if upstream:
        for old, new in SYSTEM.get(path.name, ()):
            text = replace_exact(text, old, new.replace('L10n.', L + '.'), path)
    return text
