# Resident Evil Revelations (`0100643002136000`)

<!-- games table row: build=1.0.1 | sdk=1.6.0 | engine=Capcom MT Framework -->

## Status

Android bring-up. Update v65536, main `99e56e5136a1316b0fe9e3fb6dd2dd2f`. The XCI passes the importer probe and ExeFS/RomFS integrity checks. The Android rewrite recognizes the bit-guarded offset table. The ARC v9 / headed-SPK split found 121,428 shaders in `nativeNXx64/sa/NX_64/root.arc`.

## RP Duo

The optional infrared camera setup in this build opens `irs` directly. On RP Duo the missing service leaves the interface null and the game stops at `main+0xacd240`. With the exact-build patch applied to the Android pack, save creation and main menu input work. Vulkan currently skips `DrawTexture`, and the startup sequence includes a black screen that can be advanced with A.
