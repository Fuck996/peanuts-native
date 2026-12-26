"""Route the pause menu's static and live UI text through the fork catalog."""

L = 'dev.peanuts.i18n.L10n'
D = 'dev.peanuts.i18n.DisplayZh'


def localize_pause_menu(text, name, replace):
    # These hooks run after direct dictionary literals have been translated.
    if name == 'PeanutsTab.java':
        pairs = [
            ('b.setText(s);', f'{D}.set(b, s);'),
            ('t.setText(s);', f'{D}.set(t, s);'),
            ('n.setText(name);', f'{D}.set(n, name);'),
            ('notNow[0].setText(why);', f'{D}.set(notNow[0], why);'),
            ('"You played " + GameStats.duration((int) (l.played / 60000))', f'{L}.format("You played %1$s", GameStats.duration((int) (l.played / 60000)))'),
            ('minutes <= 0 ? "No goal" :', f'minutes <= 0 ? {L}.tr("No goal") :'),
            ('String.format(Locale.ROOT, "1%% low %.0f", l)', f'{L}.format("1%% low %1$.0f", l)'),
            ('Session.charging() ? "charging" :', f'Session.charging() ? {L}.tr("Charging") :'),
            ('String.format(Locale.ROOT, "%.1f W average", avg)', f'{L}.format("%1$.1f W average", avg)'),
            ('GameStats.duration(left) + " left"', f'{L}.format("%1$s left", GameStats.duration(left))'),
            ('"peak " + pk', f'{L}.format("peak %1$d", pk)'),
            ('Intent.EXTRA_SUBJECT, "Peanuts session report"', f'Intent.EXTRA_SUBJECT, {L}.tr("Peanuts session report")'),
            ('createChooser(send, "Share the session report")', f'createChooser(send, {L}.tr("Share the session report"))'),
            ('send(a, j, "application/json", "Export the session report");', f'send(a, j, "application/json", {L}.tr("Export the session report"));'),
            ('cap + " fps limit"', f'{L}.format("%1$d fps limit", cap)'),
            ('"The last save was not kept: " + why', f'{L}.format("The last save was not kept: %1$s", {L}.tr(why))'),
            ('return n + (n == 1 ? " save" : " saves") + " kept this session, the last one " + (min < 1 ? "just now" : min + " min ago") + ".";',
             f'return {L}.format(n == 1 ? "%1$d save kept this session, the last one %2$s." : "%1$d saves kept this session, the last one %2$s.", n, min < 1 ? {L}.tr("just now") : {L}.format("%1$d min ago", min));'),
            ('return (s.ahead > 0 ? s.ahead + " were ready before the start, " : "") + (s.learned >= 0 ? s.learned + " new while playing" : "learning");',
             f'return (s.ahead > 0 ? {L}.format("%1$d were ready before the start, ", s.ahead) : "") + (s.learned >= 0 ? {L}.format("%1$d new while playing", s.learned) : {L}.tr("learning"));'),
            ('return "Not learning";', f'return {L}.tr("Not learning");'),
            ('return "Waits for the game to save.";', f'return {L}.tr("Waits for the game to save.");'),
            ('return "Off. When it is on, the newest 10 stay, and those you keep for good.";', f'return {L}.tr("Off. When it is on, the newest 10 stay, and those you keep for good.");'),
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
            ('.append("Frame rate limit: ").append(at).append(\'.\')', f'.append({L}.format("Frame rate cap: %1$s.", at))'),
        ]
    elif name == 'InGamePeanuts.java':
        pairs = [
            ('s.append("the game\'s own frame rate")', f's.append({L}.tr("the game\'s own frame rate"))'),
            ('s.append(cap).append(" fps limit")', f's.append({L}.format("%1$d fps cap", cap))'),
            ('.append(Power.NAMES[p])', f'.append({L}.tr(Power.NAMES[p]))'),
            ('.append("play for ").append(dev.peanuts.ui.GameStats.duration(g))',
             f'.append({L}.format("play for %1$s", dev.peanuts.ui.GameStats.duration(g)))'),
            ('.append("learning shaders")', f'.append({L}.tr("learning shaders"))'),
            ('.append("save timeline")', f'.append({L}.tr("Save timeline"))'),
        ]
    elif name == 'Row.java':
        pairs = [(f'{view}.setText({value});', f'{D}.set({view}, {value});')
                 for view, value in (('label', 'name'), ('label', 's'), ('sub', 's'), ('value', 's'),
                                     ('value', 'words.apply(at)'), ('value', 'words.apply(i)'), ('value', 'now'))]
        pairs.append(('at < 0 ? "None" : names[at]', f'at < 0 ? {L}.tr("None") : {L}.tr(names[at])'))
    elif name in ('Cards.java', 'Pop.java'):
        pairs = [('t.setText(s);', f'{D}.set(t, s);')]
        if name == 'Cards.java':
            pairs.append(('h.setText(name);', f'{D}.set(h, name);'))
    elif name == 'Sheet.java':
        pairs = [('t.setText(s);', f'{D}.set(t, s);'),
                 ('value.setText(names[index]);', f'{D}.set(value, names[index]);'),
                 ('title = t; return this;', f'title = {D}.display(t); return this;'),
                 ('message = m; return this;', f'message = {D}.display(m); return this;')]
        for action in ('Positive', 'Negative', 'Neutral'):
            pairs.append((f'super.set{action}Button(s,', f'super.set{action}Button({D}.display(s),'))
    elif name == 'HudSettings.java':
        pairs = [('b.setText(all[s][i][1]);', f'{D}.set(b, all[s][i][1]);')]
    elif name == 'Lsfg.java':
        pairs = [
            ('b.setText(labels[i]);', f'{D}.set(b, labels[i]);'),
            ('b.setText(FrameGenChoice.label(o[i]));', f'{D}.set(b, FrameGenChoice.label(o[i]));'),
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
            ('t.setText(s);', f'{D}.set(t, s);'),
            ('c.drawText(t, b.centerX(),', f'c.drawText({L}.tr(t), b.centerX(),'),
            ('return (times == 1 ? "once" : times + " times") + (seconds == 1 ? " a second" : " in " + seconds + " seconds");',
             f'return seconds == 1 ? (times == 1 ? {L}.tr("once a second") : {L}.format("%1$d times a second", times)) : (times == 1 ? {L}.format("once in %1$d seconds", seconds) : {L}.format("%1$d times in %2$d seconds", times, seconds));'),
            ('STICK_NAMES[StickFloat.mode(ctl.mode)]', f'(StickFloat.mode(ctl.mode) == 0 ? {L}.tr("Fixed stick", "Fixed") : STICK_NAMES[StickFloat.mode(ctl.mode)])'),
            ('setMultiChoiceItems(PRESS_NAMES,', f'setMultiChoiceItems({L}.items(PRESS_NAMES),'),
            *[(f'return "{label}";', f'return {L}.tr("{label}");')
              for label in ('Left stick', 'Right stick', 'D-pad', 'Home', 'Capture')],
            ('c.drawText(forGame ? "Editing this game\'s own layout" : "Editing the layout for all games",',
             f'c.drawText({L}.tr(forGame ? "Editing this game\'s own layout" : "Editing the layout for all games"),'),
            ('c.drawText(hint,', f'c.drawText({L}.tr(hint),'),
        ]
    elif name == 'StepSlider.java':
        pairs = [('return label + ": " + names[index];', f'return {L}.format("%1$s: %2$s", {L}.tr(label), {L}.tr(names[index]));')]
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
