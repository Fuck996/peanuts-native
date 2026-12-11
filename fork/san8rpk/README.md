# SAN8R PK (Asia) — experimental Android test
User's actual game metadata: application 010019D01D736000; update 851968 (1.1.3);
five add-ons; secondary 010019D01D736001. Both program IDs and all three modules
were verified after direct import. The SDK/subsdk builds match upstream SAN8R.

Reference https://github.com/seedds/nxnative/issues/3644 (Mac only): PK uses the
application's shared RomFS. The two actual game shader splits produced identical
ordered keys (59,363), facts and shader package files (byte comparison); exact
Asia program-0 shader source locations are kept once and copied for the internal
program. No game executable, ROM, shader binary, or key is in the repo.

The direct importer stages the independent PK program's executable files alongside
program 0. In-process and normal paired code packing passed locally for the real
game. The upstream Android program handoff starts a fresh game process and forwards the
one-shot parameter. The fork resolves the internal PK pack only for the base
card and checks its program identity and build; enter PK from the game. Local Java/NDK compile checks pass.
Android device execution, actual shader library creation and program switching
are not yet verified; label as experimental. The APK build includes the internal
program's profile but only one Asia catalog entry. Program 0 alone no longer
requires a second pack. If the selected source carries program 1, use the
original uncompressed XCI/NSP; conversion to NUP would drop it. An existing
NUP holds only program 0 and cannot be used to reconstruct PK. A completed
base-only pack does not use a stale PK pack from an earlier build. Do not
uninstall an earlier APK just to rebuild the game.
