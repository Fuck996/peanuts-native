"""Apply the Chinese fork's catalog and About additions to a build checkout."""
from pathlib import Path

HERE = Path(__file__).resolve().parent


def replace_hook(text: str, before: str, after: str, path: Path) -> str:
    if text.count(before) != 1:
        raise RuntimeError(f'{path}: expected one community hook for {before}')
    return text.replace(before, after, 1)


def apply_community(java: Path) -> None:
    dev = java / 'dev/peanuts'
    path = dev / 'Catalog.java'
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
            out.putAll(fetchSource(CommunityCompanions.NAMES, CommunityCompanions.RELEASES, true));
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
            'import dev.nxnative.android.R;',
            'import dev.nxnative.android.R;\nimport dev.peanuts.CommunityCompanions;',
        ),
        (
            '{"Overview", "Games", "Credits", "Licenses"}',
            '{"Overview", "Games", "Credits", "Licenses", "4NPC"}',
        ),
        (
            '            case 3: licenses(a, body, wide); break;',
            '''            case 3: licenses(a, body, wide); break;
            case 4: community(a, body); break;''',
        ),
        (
            '    // ---- Overview ----',
            '''    private static void community(Activity a, LinearLayout body) {
        body.addView(PUi.text(a, "4NPC", 24, R.color.bn_text, 800));
        PUi.add(body, PUi.body(a, "Community adaptations for Peanuts Native."), 8);
        Flow links = new Flow(a, PUi.dp(a, 8));
        links.addView(PUi.button(a, "Xiaohongshu", PUi.Kind.TONAL, v -> open(a, CommunityCompanions.XIAOHONGSHU)));
        links.addView(PUi.button(a, "Bilibili", PUi.Kind.TONAL, v -> open(a, CommunityCompanions.BILIBILI)));
        links.addView(PUi.button(a, "GitHub", PUi.Kind.TONAL, v -> open(a, CommunityCompanions.REPOSITORY)));
        links.addView(PUi.button(a, "MIT License", PUi.Kind.TONAL, v -> open(a, CommunityCompanions.LICENSE)));
        PUi.add(body, links, 14);
    }

    // ---- Overview ----''',
        ),
    ]
    for before, after in changes:
        about = replace_hook(about, before, after, about_path)

    updater_path = java / 'dev/nxnative/android/Updater.java'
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

    updates_path = java / 'dev/nxnative/android/UpdateCheck.java'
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
    path.write_text(catalog)
    about_path.write_text(about)
    updater_path.write_text(updater)
    updates_path.write_text(updates)
