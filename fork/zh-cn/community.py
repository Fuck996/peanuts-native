"""Apply the Chinese fork's catalog and About additions to a build checkout."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def replace_hook(text: str, before: str, after: str, path: Path) -> str:
    if text.count(before) != 1:
        raise RuntimeError(f'{path}: expected one community hook for {before}')
    return text.replace(before, after, 1)


def apply_community(java: Path) -> None:
    dev = java / 'dev/peanuts'
    path = dev / 'companion/Catalog.java'
    catalog = path.read_text()
    changes = [
        (
            '        Map<String, String> names = new HashMap<>();',
            '''        Map<String, List<Item>> out = new LinkedHashMap<>();
        IOException upstreamFailure = null;
        try {
            out.putAll(fetchSource(NAMES, RELEASES, false));
        } catch (IOException e) {
            upstreamFailure = e;
        }
        try {
            // One source owns the full version history for a title.
            out.putAll(fetchSource(dev.peanuts.CommunityCompanions.NAMES, dev.peanuts.CommunityCompanions.RELEASES, true));
        } catch (IOException e) {
            android.util.Log.w(Companion.TAG, "community companion catalog: " + e);
        }
        if (out.isEmpty() && upstreamFailure != null) throw upstreamFailure;
        return out;
    }

    private static Map<String, List<Item>> fetchSource(String namesUrl, String releasesUrl, boolean listedOnly) throws IOException {
        Map<String, String> names = new HashMap<>();''',
        ),
        ('new JSONArray(get(NAMES))', 'new JSONArray(get(namesUrl))'),
        (
            '} catch (Exception e) { android.util.Log.w(Companion.TAG, "catalog names: " + e); }',
            '''} catch (Exception e) {
            if (listedOnly) throw new IOException("community companion names", e);
            android.util.Log.w(Companion.TAG, "catalog names: " + e);
        }''',
        ),
        ('for (JSONObject r : allReleases())', 'for (JSONObject r : allReleases(releasesUrl))'),
        (
            'String title = m.group(1).toUpperCase(Locale.ROOT);',
            '''String title = m.group(1).toUpperCase(Locale.ROOT);
                    if (listedOnly && !names.containsKey(title)) continue;''',
        ),
        (
            'private static List<JSONObject> allReleases() throws IOException {',
            'private static List<JSONObject> allReleases(String url) throws IOException {',
        ),
        ('            String url = RELEASES;\n', ''),
    ]
    for before, after in changes:
        catalog = replace_hook(catalog, before, after, path)

    about_path = dev / 'ui/AboutPage.java'
    about = about_path.read_text()
    changes = [
        (
            'import android.widget.ImageView;',
            'import android.widget.HorizontalScrollView;\nimport android.widget.ImageView;',
        ),
        (
            '{"Overview", "Games", "Credits", "Licenses"}',
            '{"Overview", "Games", "Credits", "Licenses", "Mod Creator"}',
        ),
        (
            '        PUi.Segmented seg = new PUi.Segmented(a, TABS, tab, i -> {',
            '''        HorizontalScrollView tabStrip = ModCreatorAbout.tabStrip(a);
        PUi.Segmented seg = new PUi.Segmented(a, TABS, tab, i -> {''',
        ),
        (
            '''        LinearLayout.LayoutParams sp = wide ? new LinearLayout.LayoutParams(PUi.dp(a, 380), ViewGroup.LayoutParams.WRAP_CONTENT) : PUi.fill();
        if (wide) sp.gravity = Gravity.END;
        PUi.add(col, seg, wide ? 4 : 12, sp);''',
            '''        ModCreatorAbout.setTabs(tabStrip, seg);
        PUi.add(col, tabStrip, wide ? 4 : 12, PUi.fill());''',
        ),
        (
            '    private static void render(Activity a, LinearLayout body, boolean wide, CharSequence buildTag, Runnable update, Runnable faq) {',
            '    private static void render(Activity a, LinearLayout body, HorizontalScrollView tabStrip, boolean wide, CharSequence buildTag, Runnable update, Runnable faq) {',
        ),
        (
            '            case 3: licenses(a, body, wide); break;',
            '''            case 3: licenses(a, body, wide); break;
            case 4: ModCreatorAbout.fill(a, body); break;''',
        ),
        (
            '''        ViewGroup col = body.getParent() instanceof ViewGroup ? (ViewGroup) body.getParent() : null;   // the tabs: down goes here (the page's ScrollView
        if (col != null) for (int i = 0; i < col.getChildCount(); i++) {                             // moves the focus by its own search, nearest first)
            if (!(col.getChildAt(i) instanceof PUi.Segmented)) continue;
            ViewGroup seg = (ViewGroup) col.getChildAt(i);
            for (int k = 0; k < seg.getChildCount(); k++) seg.getChildAt(k).setNextFocusDownId(first.getId());
        }''',
            '        ModCreatorAbout.focusBelow(tabStrip, first);',
        ),
        (
            'if (!id.isEmpty()) PUi.add(names, PUi.text(a, id, 15, R.color.pn_text_2, 600), 2);',
            'if (!id.isEmpty()) PUi.add(names, PUi.text(a, ModCreatorAbout.version(), 15, R.color.pn_text_2, 600), 2);',
        ),
    ]
    if about.count('render(a, body, wide, buildTag, update, faq);') != 2:
        raise RuntimeError(f'{about_path}: expected the initial render and the tab callback')
    about = about.replace('render(a, body, wide, buildTag, update, faq);',
                          'render(a, body, tabStrip, wide, buildTag, update, faq);')
    for before, after in changes:
        about = replace_hook(about, before, after, about_path)

    updater_path = java / 'dev/peanuts/app/Updater.java'
    updater = replace_hook(
        updater_path.read_text(),
        '        List<UpdateCheck.Source> l = new ArrayList<>();',
        """        List<UpdateCheck.Source> l = new ArrayList<>();
        if (o.isEmpty() && BuildConfig.APPLICATION_ID.equals(dev.peanuts.CommunityCompanions.APK_PACKAGE)) {
            l.add(UpdateCheck.github(dev.peanuts.CommunityCompanions.APK_REPOSITORY, true));
            return l;
        }""",
        updater_path,
    )

    updates_path = java / 'dev/peanuts/app/UpdateCheck.java'
    updates = updates_path.read_text()
    changes = [
        (
            '        final String name, api, accept, page; final List<String> assetHosts;',
            '        final String name, api, accept, page; final List<String> assetHosts; final boolean forkApk;',
        ),
        (
            '            this.name = name; this.api = api; this.accept = accept; this.page = page; this.assetHosts = Arrays.asList(assetHosts);',
            """            this(name, api, accept, page, false, assetHosts);
        }
        Source(String name, String api, String accept, String page, boolean forkApk, String... assetHosts) {
            this.name = name; this.api = api; this.accept = accept; this.page = page;
            this.forkApk = forkApk;
            this.assetHosts = Arrays.asList(assetHosts);""",
        ),
        (
            '    static Source github(String repo) {',
            """    static Source github(String repo) { return github(repo, false); }

    static Source github(String repo, boolean forkApk) {""",
        ),
        (
            'repo + "/releases", GITHUB_HOST, "objects.githubusercontent.com");',
            'repo + "/releases", forkApk, GITHUB_HOST, "objects.githubusercontent.com");',
        ),
        (
            '            if (BAD_DIGEST.equals(sha256(a.digest))) continue;',
            """            String digest = sha256(a.digest);
            if (BAD_DIGEST.equals(digest)) continue;
            if (r.source.forkApk) {
                int[] version = tagVersion(r.tag);
                if (version == null || !a.name.equals("Peanuts-Native-" + text(version) + "-zh-CN.apk") ||
                        digest == null || a.size <= 0 ||
                        !a.url.equals(r.source.page + "/download/" + r.tag + "/" + a.name)) continue;
            }""",
        ),
    ]
    for before, after in changes:
        updates = replace_hook(updates, before, after, updates_path)

    project = HERE / 'java/dev/peanuts/CommunityCompanions.java'
    (dev / project.name).write_bytes(project.read_bytes())
    creator = HERE / 'java/dev/peanuts/ui/ModCreatorAbout.java'
    (dev / 'ui' / creator.name).write_bytes(creator.read_bytes())
    drawables = java.parent / 'res/drawable'
    for icon in (HERE / 'res/drawable').glob('pn_creator_*'):
        (drawables / icon.name).write_bytes(icon.read_bytes())
    path.write_text(catalog)
    about_path.write_text(about)
    updater_path.write_text(updater)
    updates_path.write_text(updates)
