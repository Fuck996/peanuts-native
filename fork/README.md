# Fork overlays

This branch is based on the upstream 0.2.0 release. The source tree remains upstream
English. All fork UI mappings live in `zh-cn/`; the build-only adapter materializes
translations in a disposable checkout before packaging. Existing choice values and
route keys remain English, separately from the displayed Chinese labels. Unknown
labels fall back to English; update the TSV or catalog and run the tests to add coverage.
When updating upstream, merge upstream into the branch without merging generated
Java files. The overlay fails if core hooks cannot be found; review the hook script
when upstream changes those boundaries.

The experimental SAN13PK overlay in `san13pk/` targets Asian title
`0100A9700F27A000`, update 1.2.1 (v196608). It uses the generic host and
a single program, including when an XCI also carries the add-on.

The San14PK profile lives separately in `san14pk/` and is optional. It targets
Chinese title 0100CD4012DCA000, update 1.1.1 (v786432). This is an experimental
import and requires device testing. Its apply script builds the catalogs on top
of the upstream release list without replacing it.

SAN8R has two separate experimental entries in About › Games:

| Entry | Application ID | Profile update | Build input |
| --- | --- | --- | --- |
| SAN8R standalone | 0100C2A01A730000 | 1.1.3 (v851968) | The matching base ROM and update, or their own dump/NUP. No Asian PK input is required. This profile runs program 0 only. |
| SAN8R Asia | 010019D01D736000 | 1.1.3 (v851968) | Build the base game alone when the input has only program 0. When there is a program 1, retain both from the original uncompressed NSP/XCI in direct mode. |

One ROM file is not necessarily one program: the package and update determine the
layout, not the file count. The PK program is internal, not a third library entry.
See [the Asian profile notes](san8rpk/README.md). Apple-platform results and pack
checks do not establish Android gameplay compatibility. Other game versions or
application IDs are not covered by these two profiles.

The Chinese title overlay uses the game's own Simplified Chinese name where available,
then Traditional Chinese, retaining the underlying name and all IDs/paths. No
translation is invented for a game without Chinese metadata. Existing probes are
refreshed on first scan after the APK update.

The branch-only Actions workflow creates an APK using the existing signing identity.
It fails closed if the signing certificate is absent or differs from the pinned
fingerprint. No APK is installed or published automatically.

Local check (fresh disposable checkout):
```sh
python fork/zh-cn/apply.py
python fork/zh-cn/test_catalog.py
python fork/zh-cn/test_routes.py
python fork/san14pk/apply.py
python fork/san8r/apply.py
python fork/san13pk/apply.py
sh peanuts/scripts/check-profiles.sh $(cat peanuts/release-titles.txt)
```
