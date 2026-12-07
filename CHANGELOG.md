# Changelog

## Roblox Studio Mobile 0.5.2 (fork of rustudio 0.5.2), by alfar988

### Added
- **32-bit Android support** (`armeabi-v7a`, and `x86` for the emulator): the
  native library builds with cargo and the NDK (`tools/android/build-lib32.sh`),
  `tools/android/merge-apk.py` merges it into the arm64-v8a APK for a universal
  APK that installs on 32-bit and 64-bit devices, and the Android workflow
  builds and publishes `RobloxStudioMobile-universal.apk` and
  `RobloxStudioMobile-armeabi-v7a.apk` next to the 64-bit ones.
- A new original app icon (`tools/icons/generate.py` draws the set).
- A Home screen banner and the app name / developer in the About window.

### Changed
- The universal and armeabi-v7a-only APKs are built from release builds only
  (a debug APK with two ABIs is over 2 GiB, which `zipalign` and Android cannot
  read); `tools/android/merge-apk.py` says so when an APK would be that large.
- **New interface:** the "Midnight" theme (blue-black panels, violet accent,
  rounded corners, soft shadows), rounder Home screen cards, buttons and
  filter chips.
- **Renamed to "Roblox Studio Mobile"**: app label, package id
  (`dev.alfar988.robloxstudiomobile`), window titles, menus, tooltips and
  documentation. Crate names, folders and log tags stay `rustudio`.
- README rewritten (English and Bahasa Indonesia); `LICENSE-MIT` and
  `CREDITS.md` keep rustudio's notices and add this fork's.
- `vendor/mlua-sys`: `lua_Integer` is `i64` on every target (upstream: `i32` on
  32-bit), which is what lets the engine compile for `armeabi-v7a`.
- `rustudio-render`: the draw sort's key-range check compares as `u64` (a
  `1 << 32` shift on a `usize` overflowed on 32-bit targets: `error: this
  arithmetic operation will overflow`).
- On 32-bit targets Luau's native code generator (x86_64 / arm64 only) is
  replaced by a stub, so `--!native` code runs interpreted
  (`vendor/luau0-src/PATCHES.md`), and the decoded-pixel and texture-upload
  caches are 64 MB instead of 192 MB.

- Desktop CI: `tests/ui_glyphs.rs` (which scans the source for characters the
  bundled fonts lack) failed on macOS and Windows, with the same five
  characters, in the original rustudio 0.5.2 source too. Its allowlist now
  names them: private-use stand-ins in the colour-glyph and ligature tests, and
  two glyphs in `src/game_menu.rs` and `src/touch_input.rs`, which no build
  compiles (the live copies are under `crates/`). `cargo test` runs with
  `--no-fail-fast`, so one run lists every failing test.

### Removed
- The old screenshots (`docs/images`), which showed the previous interface.
