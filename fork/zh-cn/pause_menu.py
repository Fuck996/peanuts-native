"""Route the pause menu's static and live UI text through the fork catalog."""

L = 'dev.peanuts.i18n.L10n'
D = 'dev.peanuts.i18n.DisplayZh'


def localize_pause_menu(text, name, replace):
    # These hooks run after direct dictionary literals have been translated.
    if name == 'PeanutsTab.java':
        pairs = [
            ('h.setText(s);', f'{D}.set(h, s);'),
            ('n.setText(s);', f'{D}.set(n, s);'),
            ('b.setText(s);', f'{D}.set(b, s);'),
            ('t.setText(s);', f'{D}.set(t, s);'),
            ('n.setText(name);', f'{D}.set(n, name);'),
            ('b.setText(badge.toUpperCase(Locale.ROOT));', f'{D}.set(b, {L}.tr(badge).toUpperCase(Locale.ROOT));'),
            ('b.setText(Power.NAMES[i]);', f'{D}.set(b, Power.NAMES[i]);'),
            ('b.setText(names[i]);', f'{D}.set(b, names[i]);'),
            ('notNow.setText(why);', f'{D}.set(notNow, why);'),
            ('minutes <= 0 ? "No goal" :', f'minutes <= 0 ? {L}.tr("No goal") :'),
            ('nuts.setContentDescription(total + " peanuts cracked");', f'nuts.setContentDescription({L}.format("%1$d peanuts cracked", total));'),
            ('String.format(Locale.ROOT, "1%% low %.0f", l)', f'{L}.format("1%% low %1$.0f", l)'),
            ('Session.charging() ? "Charging" :', f'Session.charging() ? {L}.tr("Charging") :'),
            ('String.format(Locale.ROOT, "%.1f W average", avg)', f'{L}.format("%1$.1f W average", avg)'),
            ('GameStats.duration(left) + " left"', f'{L}.format("%1$s left", GameStats.duration(left))'),
            ('"peak " + pk', f'{L}.format("peak %1$d", pk)'),
            ('String.format(Locale.ROOT, "%.1f Wh used", Session.whUsed())', f'{L}.format("%1$.1f Wh used", Session.whUsed())'),
            ('st == 1 ? "1 stutter" : st + " stutters"', f'{L}.format(st == 1 ? "%1$d stutter" : "%1$d stutters", st)'),
            ('s.append("GPU driver: ").append(drv)', f's.append({L}.format("GPU driver: %1$s", drv))'),
            ('.append("Settings: ").append(set)', f'.append({L}.format("Settings: %1$s", set))'),
            ('Intent.EXTRA_SUBJECT, "Peanuts session report"', f'Intent.EXTRA_SUBJECT, {L}.tr("Peanuts session report")'),
            ('createChooser(send, "Export the session report")', f'createChooser(send, {L}.tr("Export the session report"))'),
            ('createChooser(send, "Share the session report")', f'createChooser(send, {L}.tr("Share the session report"))'),
            ('return "On. The last backup did not finish: " + why;', f'return {L}.format("On. The last backup did not finish: %1$s", {L}.tr(why));'),
            ('return "Off. Keeps the newest 10 of its own backups. They come back with Restore saves on the game\'s page.";',
             f'return {L}.tr("Off. Keeps the newest 10 of its own backups. They come back with Restore saves on the game\'s page.");'),
            ('return "On. Nothing backed up yet: the game has not saved since.";', f'return {L}.tr("On. Nothing backed up yet: the game has not saved since.");'),
            ('return "On. " + n + (n == 1 ? " backup" : " backups") + " this session, the last one " + (min < 1 ? "just now" : min + " min ago") + ".";',
             f'''String when = min < 1 ? {L}.tr("just now") : {L}.format("%1$d min ago", min);
        return {L}.format(n == 1 ? "On. %1$d backup this session, the last one %2$s."
                                 : "On. %1$d backups this session, the last one %2$s.", n, when);'''),
            ('String st = "This session: " + s.stutters + (s.stutters == 1 ? " stutter" : " stutters");',
             f'String st = {L}.format(s.stutters == 1 ? "%1$d stutter" : "%1$d stutters", s.stutters);'),
            ('return st + ". Not available for this game yet.";', f'return {L}.format("This session: %1$s. Not available for this game yet.", st);'),
            ('return st + ". On: the shaders this game uses are made before its next start, so it stutters less.";',
             f'return {L}.format("This session: %1$s. On: the shaders this game uses are made before its next start, so it stutters less.", st);'),
            ('return st + (s.learned >= 0 ? ", " + s.learned + " shaders learned" : "") + "." + (s.ready > 0 ? " " + s.ready + " are ready for the next start." : "");',
             f'''String summary = s.learned >= 0
                ? {L}.format("This session: %1$s, %2$d shaders learned.", st, s.learned)
                : {L}.format("This session: %1$s.", st);
        return s.ready > 0 ? summary + " " + {L}.format("%1$d are ready for the next start.", s.ready) : summary;'''),
        ]
    elif name == 'Power.java':
        pairs = [
            ('s.append("Charging.")', f's.append({L}.tr("Charging."))'),
            ('s.append(String.format(java.util.Locale.ROOT, "Now %.1f W", w)).append(left > 0 ? ", about " + dev.peanuts.ui.GameStats.duration(left) + " left." : ".")',
             f's.append(left > 0 ? {L}.format("Now %1$.1f W, about %2$s left.", w, dev.peanuts.ui.GameStats.duration(left)) : {L}.format("Now %1$.1f W.", w))'),
            ('s.append("About ").append(dev.peanuts.ui.GameStats.duration(left)).append(" left.")',
             f's.append({L}.format("About %1$s left.", dev.peanuts.ui.GameStats.duration(left)))'),
            ('"the game\'s own rate" : cur + " fps"', f'{L}.tr("the game\'s own rate") : cur + " fps"'),
            ('.append("The time to play for is over; the cap stays at ").append(at).append(\'.\')',
             f'.append({L}.format("The time to play for is over; the cap stays at %1$s.", at))'),
            ('.append("To last another ").append(dev.peanuts.ui.GameStats.duration((int) Math.ceil(l / 60_000.0))).append(", Peanuts holds ").append(at).append(\'.\')',
             f'.append({L}.format("To last another %1$s, Peanuts holds %2$s.", dev.peanuts.ui.GameStats.duration((int) Math.ceil(l / 60_000.0)), at))'),
            ('.append("Frame rate cap: ").append(at).append(\'.\')', f'.append({L}.format("Frame rate cap: %1$s.", at))'),
        ]
    elif name == 'InGamePeanuts.java':
        pairs = [
            ('s.append("the game\'s own frame rate")', f's.append({L}.tr("the game\'s own frame rate"))'),
            ('s.append(cap).append(" fps cap")', f's.append({L}.format("%1$d fps cap", cap))'),
            ('.append(Power.NAMES[p])', f'.append({L}.tr(Power.NAMES[p]))'),
            ('.append("play for ").append(dev.peanuts.ui.GameStats.duration(g))',
             f'.append({L}.format("play for %1$s", dev.peanuts.ui.GameStats.duration(g)))'),
            ('.append("learning shaders")', f'.append({L}.tr("learning shaders"))'),
            ('.append("save guard")', f'.append({L}.tr("Save guard"))'),
        ]
    elif name == 'InGamePanel.java':
        pairs = [
            ('h.setText(s);', f'{D}.set(h, s);'),
            ('b.setText(names[i]);', f'{D}.set(b, names[i]);'),
            ('n.setText(notes[now]);', f'{D}.set(n, notes[now]);'),
            ('n.setText(notes[i]);', f'{D}.set(n, notes[i]);'),
        ]
    elif name == 'Lsfg.java':
        pairs = [
            ('b.setText(labels[i]);', f'{D}.set(b, labels[i]);'),
            ('st.setText(status);', f'{D}.set(st, status);'),
            ('mode.setText(dev.peanuts.smooth.DevView.panel(c, "Mode: performance (the only shader set Eden\'s LSFG uses)"));',
             f'{D}.set(mode, dev.peanuts.smooth.DevView.panel(c, "Mode: performance (the only shader set Eden\'s LSFG uses)"));'),
            ('t.setText(dev.peanuts.smooth.DevView.panel(c, "Not in this build (built with -PnxLsfg=false)."));',
             f'{D}.set(t, dev.peanuts.smooth.DevView.panel(c, "Not in this build (built with -PnxLsfg=false)."));'),
        ]
    elif name == 'DevView.java':
        pairs = [
            ('if (!plain(c)) return line;', f'if (!plain(c)) return {L}.tr(line);'),
            ('return w != null ? w : line;', f'return {L}.tr(w != null ? w : line);'),
        ]
    elif name == 'PlayerWords.java':
        pairs = [
            ('return "Now: paused. At " + hz.group(1) + " Hz the screen has no room for extra frames.";',
             f'return {L}.format("Now: paused. At %1$s Hz the screen has no room for extra frames.", hz.group(1));'),
        ]
    elif name == 'TouchControls.java':
        pairs = [
            ('b.setText(MODE_NAMES[i]);', f'{D}.set(b, MODE_NAMES[i]);'),
            ('b.setText(names[i]);', f'{D}.set(b, names[i]);'),
            ('"Opacity " + (os.getProgress() + 10) + " %"', f'{L}.format("Opacity %1$d %%", os.getProgress() + 10)'),
            ('"Size " + (ss.getProgress() + 60) + " %"', f'{L}.format("Size %1$d %%", ss.getProgress() + 60)'),
        ]
    elif name == 'StepSlider.java':
        pairs = [
            ('return label + ": " + names[index];', f'return {L}.format("%1$s: %2$s", {L}.tr(label), {L}.tr(names[index]));'),
            ('l.setText(left == null ? "" : left);', f'{D}.set(l, left == null ? "" : left);'),
            ('r.setText(right == null ? "" : right);', f'{D}.set(r, right == null ? "" : right);'),
        ]
    elif name == 'SidePanel.java':
        pairs = [
            ('new android.text.SpannableStringBuilder(label + "  ")',
             f'new android.text.SpannableStringBuilder({L}.tr(label) + "  ")'),
            ('(one != null ? one.name : "none") + (chosen.isEmpty() ? " (automatic)" : "")',
             f'chosen.isEmpty() ? {L}.format("%1$s (automatic)", one != null ? one.name : {L}.tr("None"))'
             f' : one != null ? one.name : {L}.tr("None")'),
            ('"Button mapping: " + sum + ", applies at the next start"',
             f'{L}.format("Button mapping: %1$s, applies at the next start", sum)'),
        ]
    elif name == 'TouchPage.java':
        pairs = [
            ('name + ": its own settings"', f'{L}.format("%1$s: its own settings", name)'),
            ('"After " + s + " s. Tap the screen to bring it back"', f'{L}.format("After %1$d s. Tap the screen to bring it back", s)'),
            ('"Reset " + names[k] + "\'s layout?"', f'{L}.format("Reset %1$s\'s layout?", names[k])'),
            ('sb.setContentDescription(title);', f'sb.setContentDescription({L}.tr(title));'),
            ('SHIFT_WORDS[k][0], steps', f'{L}.tr(SHIFT_WORDS[k][0]), steps'),
            ('SHIFT_WORDS[k][1], SHIFT_WORDS[k][2]', f'{L}.tr(SHIFT_WORDS[k][1]), {L}.tr(SHIFT_WORDS[k][2])'),
        ]
    elif name == 'PlayersList.java':
        pairs = [
            ('h.name + "\'s room"', f'{L}.format("%1$s\'s room", h.name)'),
            ('r.nodes.size() + " of " + r.max', f'{L}.format("%1$d of %2$d", r.nodes.size(), r.max)'),
            ('"Remove " + (w.node.name.isEmpty() ? "this player" : w.node.name) + " from the room?"',
             f'{L}.format("Remove %1$s from the room?", w.node.name.isEmpty() ? {L}.tr("this player") : w.node.name)'),
            ('(w.node.name.isEmpty() ? "The player" : w.node.name) + " was removed from the room."',
             f'{L}.format("%1$s was removed from the room.", w.node.name.isEmpty() ? {L}.tr("The player") : w.node.name)'),
            ('(w.node.name.isEmpty() ? "The player" : w.node.name) + " already left the room."',
             f'{L}.format("%1$s already left the room.", w.node.name.isEmpty() ? {L}.tr("The player") : w.node.name)'),
            ('"Couldn\'t remove " + (w.node.name.isEmpty() ? "the player" : w.node.name) + ". They are still in the room. Try again."',
             f'{L}.format("Couldn\'t remove %1$s. They are still in the room. Try again.", w.node.name.isEmpty() ? {L}.tr("the player") : w.node.name)'),
            ('"Joined " + min + " min ago"', f'{L}.format("Joined %1$d min ago", min)'),
            ('min < 120 ? "Joined 1 hour ago" : "Joined " + min / 60 + " hours ago"',
             f'min < 120 ? {L}.tr("Joined 1 hour ago") : {L}.format("Joined %1$d hours ago", min / 60)'),
            ('return count(r) + " players." + (code != null ? " Room code " + code : "");',
             f'return code != null ? {L}.format("%1$s players. Room code %2$s", count(r), code) : {L}.format("%1$s players.", count(r));'),
        ]
    elif name == 'PlayersTab.java':
        # Translate captions at their callers. The shared text view also displays player names.
        pairs = [
            ('n.setText(PlayersList.note(r));', f'{D}.set(n, PlayersList.note(r));'),
            ('in.setHint(LocalText.CODE_FIELD);', f'in.setHint({L}.tr(LocalText.CODE_FIELD));'),
            ('.setTitle(LocalText.CODE_BUTTON)', f'.setTitle({L}.tr(LocalText.CODE_BUTTON))'),
            ('.setPositiveButton(LocalText.JOIN_BUTTON,', f'.setPositiveButton({L}.tr(LocalText.JOIN_BUTTON),'),
            ('text(c, state,', f'text(c, {L}.tr(state),'),
            ('text(c, title, 12, Look.TAN', f'text(c, {L}.tr(title), 12, Look.TAN'),
            ('text(c, title, 17,', f'text(c, {L}.tr(title), 17,'),
            ('text(c, line, 12, Look.TAN', f'text(c, {L}.tr(line), 12, Look.TAN'),
            ('text(c, codeLine,', f'text(c, {L}.tr(codeLine),'),
            ('text(c, LocalText.CODE_FOR,', f'text(c, {L}.tr(LocalText.CODE_FOR),'),
            ('new StringBuilder("Room code")', f'new StringBuilder({L}.tr("Room code"))'),
            ('spelled + ". " + LocalText.CODE_FOR', f'spelled + ". " + {L}.tr(LocalText.CODE_FOR)'),
            ('title + ". " + line', f'{L}.tr(title) + ". " + {L}.tr(line)'),
            ('title + ", " + count + " " + unit : title',
             f'{L}.format("%1$s, %2$s", {L}.tr(title), {L}.format("%1$s " + unit, count)) : {L}.tr(title)'),
            ('LocalText.CODE_BUTTON + ". " + LocalText.CODE_SUB', f'{L}.tr(LocalText.CODE_BUTTON) + ". " + {L}.tr(LocalText.CODE_SUB)'),
            ('text(c, LocalText.SAME_WIFI,', f'text(c, {L}.tr(LocalText.SAME_WIFI),'),
            ('entry(c, null, LocalText.NO_ROOMS,', f'entry(c, null, {L}.tr(LocalText.NO_ROOMS),'),
            ('entry(c, "#", LocalText.CODE_BUTTON, false, LocalText.CODE_SUB)',
             f'entry(c, "#", {L}.tr(LocalText.CODE_BUTTON), false, {L}.tr(LocalText.CODE_SUB))'),
            ("LocalText.room(name)", f'{L}.format("%1$s\'s room", name)'),
            ('LocalText.players(f.txt.count, f.txt.max)',
             f'f.txt.max <= 0 ? {L}.tr(LocalText.NOT_OPEN) : {L}.format("%1$d of %2$d players", f.txt.count, f.txt.max)'),
            ('!open ? LocalText.MARK_NOT_OPEN : full ? LocalText.MARK_FULL : LocalText.MARK_OPEN;',
             f'!open ? LocalText.MARK_NOT_OPEN : full ? {L}.tr("Room full", LocalText.MARK_FULL) : {L}.tr("Room open", LocalText.MARK_OPEN);'),
            ('if (mark != null) r.addView(pill(c, mark,',
             f'mark = "Build first".equals(mark) ? {L}.tr("Local room: build first", mark) : {L}.tr(mark);\n'
             f'        if (mark != null) r.addView(pill(c, mark,'),
            ('LocalText.codeAdded(RoomCode.encode(at.ip, at.port))',
             f'{L}.format("Room %1$s added. It shows up when the game looks for rooms.", RoomCode.encode(at.ip, at.port))'),
            ('pill(c, "Host",', f'pill(c, {L}.tr("Host"),'),
            ('w.name(), name.isEmpty(), w.self ? "This device" : joined',
             f'name.isEmpty() ? {L}.tr(w.name()) : w.name(), name.isEmpty(), w.self ? {L}.tr("This device") : {L}.tr(joined)'),
            ('TextView t = text(c, s, 12, color, false);', f'TextView t = text(c, {L}.tr(s), 12, color, false);'),
            ('TextView rm = text(c, "Remove",', f'TextView rm = text(c, {L}.tr("Remove"),'),
        ]
    elif name == 'LocalStart.java':
        pairs = [('Toasts.makeText(a, LocalText.CHECKING_MODS,', f'Toasts.makeText(a, {L}.tr(LocalText.CHECKING_MODS),')]
    elif name == 'OnlineCard.java':
        pairs = [('t.setText(s);', f'{D}.set(t, s);')]
    else:
        return text
    for old, new in pairs:
        text = replace(text, old, new, name)
    return text
