# SAN13PK 1.2.1 (experimental)

Only the Asian release 0100A9700F27A000 with update v196608 is targeted.
The application is a single program. The game card may include the same
add-on as the separate DLC package (index 800). Use only one copy.

The Android rewrite succeeds for main, subsdk1 (movie) and sdk. The SDK
and movie module builds match existing SDK 8.2.1 profiles. The survey found
no unsatisfied imports requiring the separate GLSLC module. The shader map
has 188 keys (69 vertex, 90 pixel, 29 compute). A targeted scan of a single
XCI reproduced the full scan. No game-specific code patches are applied.

## Device packer check

The Retroid Pocket Duo ran the 0.2.0.1 packer libraries through dm_pack_cli
with the 1.2.1 profile. The rewritten main, subsdk1 and sdk matched the
desktop Android rewrite byte for byte. All 188 shader keys translated.
Reading the resulting library back validated all 198 modules for Vulkan 1.3.
The packer runs offline, so this check does not exercise the GPU or confirm
that the game boots.

## Gameplay checks still required

Device checks should cover startup movies, Chinese text, scenario selection,
map rendering, controller input, time progression, save/load and DLC access.
