# SAN13PK 1.2.1 (experimental)

Only the Asian release 0100A9700F27A000 with update v196608 is targeted.
The application is a single program. The game card may include the same
add-on as the separate DLC package (index 800). Use only one copy.

The Android rewrite succeeds for main, subsdk1 (movie) and sdk. The SDK
and movie module builds match existing SDK 8.2.1 profiles. The survey found
no unsatisfied imports requiring the separate GLSLC module. No game-specific
code patches are applied.

## Shader scan

The scan reads DATA1.S13 and DATA1_2.S13 using their matching DATA0 indexes.
Compressed entries use zp1 blocks. Scanning only the stored bytes missed 232
keys, including all 32 reported missing when the council map drew markers
on a blank background. The full XCI scan and the targeted scan now produce
identical tables with 420 keys (208 vertex, 183 pixel, 29 compute). The second
archive contributes no unique keys in this build.

## RP Duo checks

The on-device packer from 0.2.0.3 translated the new package with dm_pack_cli.
All 431 modules passed the Vulkan 1.3 library check. With Turnip Duo v5.1,
the stock 0.2.0.3 host played the intro in Simplified Chinese and saved the
190 scenario. With the rebuilt library selected for this title, loading that
save showed Pingyuan, the faction map, roads, terrain and colored borders.
Zoom and pan worked at about 30 game frames per second. The log still warned
about the primitive restart index. Longer campaigns, battles, DLC gameplay
and other drivers have not been checked.
