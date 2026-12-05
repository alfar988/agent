<p align="center">
  <img src="assets/icons/rustudio-256.png" width="128" alt="Roblox Studio Mobile icon">
</p>

<h1 align="center">Roblox Studio Mobile</h1>

<p align="center">
  <b>A native Roblox Studio for Android phones and tablets, in 32-bit and 64-bit.</b><br>
  Open, edit and test Roblox places on a touch screen, with real Luau, physics and rendering. No Wine, no emulator.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Android-8.0%2B-3DDC84?logo=android&logoColor=white" alt="Android 8.0+">
  <img src="https://img.shields.io/badge/ABI-armeabi--v7a%20%C2%B7%20arm64--v8a%20%C2%B7%20x86__64-7C5CFF" alt="ABIs">
  <img src="https://img.shields.io/badge/Rust-1.95%2B-DEA584?logo=rust&logoColor=white" alt="Rust 1.95+">
  <img src="https://img.shields.io/badge/License-MIT%20OR%20Apache--2.0-2B7BFF" alt="License">
  <img src="https://img.shields.io/badge/Developer-alfar988-7C5CFF" alt="Developer: alfar988">
</p>

<p align="center">
  English · <a href="README.id.md">Bahasa Indonesia</a>
</p>

---

## Overview

Roblox Studio Mobile is a complete place editor that runs as a normal Android
app. It reads and writes `.rbxl` / `.rbxlx` places and `.rbxm` / `.rbxmx`
models, runs them with the real Luau VM, and drives the whole editor with
fingers: tap, hold to drag, two-finger camera, long press for menus, and a
soft keyboard with its own Cut / Copy / Paste bar.

It is built in Rust on top of the open-source
[rustudio](https://github.com/rippelz/rustudio) engine and developed by
**alfar988**, with a new interface, a new identity and support for 32-bit
(`armeabi-v7a`) devices next to 64-bit ones. See [What's different](#whats-different-from-upstream).

## Highlights

- **A full editor on a phone.** Explorer, Properties, Output, script editor with
  Luau completions, move / scale / rotate tools, terrain brushes, pop-out
  panels, undo / redo and Studio's menus.
- **Play and Run.** Separate server and client, remotes, physics that follows
  Studio's solver, R15 / R6 characters, sounds, tweens, 2D and 3D GUIs, and the
  game's own touch controls.
- **Real Luau.** The Luau VM with most of the engine API real games use
  ([what's missing](docs/ENGINE-GAPS.md)). Native code (`--!native`) on 64-bit.
- **Modern rendering.** wgpu on Vulkan, with an OpenGL ES fallback; lighting,
  shadows, sky, atmosphere, materials, meshes and terrain. Automatic graphics
  quality adapts to the device's frame time.
- **32-bit and 64-bit.** One universal APK installs on `armeabi-v7a` and
  `arm64-v8a` devices; the Android installer picks the right library.
- **Your files, your places.** Open from the app's folder, from any Files app
  ("Open with"), or from Roblox when signed in. Rojo / Argon project folders
  and File Sync are supported.
- **Roblox account (optional).** Open, save and publish your places, use the
  Toolbox, load assets and avatars, DataStores and Team Create.
- **Plugins and MCP.** Studio plugins run in the editor, and an MCP server lets
  AI agents read and edit an open place.

## Supported devices

| ABI | Devices | Notes |
|---|---|---|
| `arm64-v8a` | 64-bit phones and tablets | Luau native code; Mesa Turnip / PanVK driver switch for Snapdragon (Adreno) and Mali GPUs |
| `armeabi-v7a` | 32-bit phones and tablets, and 64-bit phones that run a 32-bit Android | Luau runs interpreted (no native code on 32-bit); smaller texture caches; the device's own GPU driver |
| `x86_64` | Android emulator | for development |

Requires **Android 8.0 (API 26) or newer** and a GPU with Vulkan 1.0 or
OpenGL ES 3.0 (every Android 8.0+ device has the latter).

## Download and install

Download an APK from the **Releases** page of this repository:

| File | Use it when |
|---|---|
| `RobloxStudioMobile-universal.apk` | **Recommended.** Works on 32-bit and 64-bit devices. |
| `RobloxStudioMobile-arm64-v8a.apk` | You only need 64-bit devices (smaller download). |
| `RobloxStudioMobile-armeabi-v7a.apk` | You only need 32-bit devices (smaller download). |
| `RobloxStudioMobile-x86_64.apk` | The Android emulator. |

`SHA256SUMS-android` lists each file's checksum. Open the APK on the device and
allow *Install unknown apps* for your browser or Files app when asked, or use
adb:

```sh
adb install -r RobloxStudioMobile-universal.apk
```

Not sure which one a device runs? `adb shell getprop ro.product.cpu.abilist`
lists its ABIs.

### First launch

1. Open **Roblox Studio Mobile**. The Home screen lists templates; tap
   **New Experience** for a Baseplate, or open a place from a file.
2. The first **Play** downloads Roblox Studio's built-in content (default
   characters, player scripts, fonts; about 60 MB) from Roblox's own CDN.
3. Optional: sign in with the account button to open your own places and
   assets. Everything else works signed out.

Places live in the app's folder, `Android/data/dev.alfar988.robloxstudiomobile/files`.
Crash reports and logs can be copied to `Download/rustudio/` with
**Help > Copy Logs to Download**.

## What's different from upstream

Roblox Studio Mobile 0.5.2 is a fork of rustudio 0.5.2 with:

- **A new interface.** The "Midnight" theme (blue-black panels, violet accent,
  rounded corners and soft shadows), a redesigned Home screen with a banner
  and rounder cards, and a new original app icon.
- **A new identity.** App name, package id (`dev.alfar988.robloxstudiomobile`),
  window titles, About window and documentation.
- **32-bit support.** Library builds for `armeabi-v7a` (and `x86`), a universal
  APK, and the changes 32-bit needs: Luau's native code generator (64-bit only)
  is replaced by a stub, caches are sized for a 32-bit address space, and the
  library links against the minimum API level. Details in
  [docs/ANDROID.md](docs/ANDROID.md#32-bit-devices-armeabi-v7a-x86).

The 32-bit build is new. If something misbehaves on your device, please open an
issue with the device model, Android version, ABI and the crash report.

## Build from source

You need Rust 1.95 or newer, the Android NDK (r25 or newer) and, for APK
packaging, the Android SDK build-tools (`zipalign`, `apksigner`) with a JDK.

```sh
git clone <this repository's URL>
cd <the cloned folder>

# 64-bit APKs, built with xbuild
rustup target add aarch64-linux-android x86_64-linux-android
cargo install --git https://github.com/rust-mobile/xbuild \
  --rev e67b501cbe0e9ca5436c223aa7ec0fe5e27544d1 xbuild
tools/android/fetch-turnip.sh                      # optional: Mesa drivers for the arm64 APK
x build -p rustudio-android --platform android --arch arm64 --format apk --release

# 32-bit library (xbuild only knows the 64-bit ABIs), then one universal APK
rustup target add armv7-linux-androideabi
export ANDROID_NDK_HOME=/path/to/android-ndk
tools/android/build-lib32.sh armeabi-v7a release
python3 tools/android/merge-apk.py \
  --base target/x/release/android/rustudio-android.apk \
  --add armeabi-v7a=dist/lib/armeabi-v7a/librustudio_android.so \
  --out dist/roblox-studio-mobile-universal.apk
```

GitHub Actions builds all of this on every push (`.github/workflows/android.yml`)
and attaches the APKs to a release when you push a `v*` tag. A signing key can be
provided with the `ANDROID_SIGNING_PEM` secret; otherwise the debug key is used.

The desktop build (Linux, Windows, macOS) still works for development:

```sh
cargo build --release
./target/release/rustudio my_place.rbxl
```

## Repository layout

| Path | What is in it |
|---|---|
| `src/` | The editor (UI, panels, Home screen) and the Android glue in `src/android/` |
| `crates/` | Engine, core, renderer, physics, networking, account and the Android `cdylib` |
| `vendor/` | Patched upstream crates (Luau, mlua, egui, rapier, ...) |
| `tools/android/` | `build-lib32.sh`, `merge-apk.py`, `fetch-turnip.sh`, `build-dex.sh` |
| `tools/icons/` | `generate.py`, which draws the app icon set |
| `docs/` | Developer documentation |

## Documentation

- [ANDROID.md](docs/ANDROID.md): the Android app: building the APK, 32-bit devices, touch input, the soft keyboard, graphics on a phone
- [DEVELOPING.md](docs/DEVELOPING.md): workspace layout, command-line options and tests
- [ENGINE-GAPS.md](docs/ENGINE-GAPS.md): engine API that is still missing
- [AUTH.md](docs/AUTH.md): signing in
- [TEAMCREATE.md](docs/TEAMCREATE.md): Team Create
- [PROFILING.md](docs/PROFILING.md): profiler captures

## Credits

Roblox Studio Mobile is developed by **alfar988**.

It is built on [rustudio](https://github.com/rippelz/rustudio) (MIT OR
Apache-2.0, © rustudio contributors) and on open-source projects including
[egui](https://github.com/emilk/egui), [wgpu](https://github.com/gfx-rs/wgpu),
[Luau](https://github.com/luau-lang/luau) with [mlua](https://github.com/mlua-rs/mlua),
[rapier](https://rapier.rs), [rbx-dom](https://github.com/rojo-rbx/rbx-dom),
[Mesa](https://www.mesa3d.org) Turnip / PanVK, libadrenotools, [xbuild](https://github.com/rust-mobile/xbuild)
and [Tabler Icons](https://tabler.io/icons). See [CREDITS.md](CREDITS.md).

## Not affiliated with Roblox

Roblox Studio Mobile is an independent project. It is not made, endorsed or
supported by Roblox Corporation. "Roblox" and "Roblox Studio" are trademarks of
Roblox Corporation, used here only to say what the app works with.

This repository does not redistribute Roblox Studio or its content. Studio's
built-in content is downloaded from Roblox's own CDN onto your device at the
first Play.

## License

MIT OR Apache-2.0, at your option ([LICENSE-MIT](LICENSE-MIT),
[LICENSE-APACHE](LICENSE-APACHE)). Vendored crates in `vendor/` keep their own
licences.

<p align="center"><sub>Roblox Studio Mobile · by alfar988</sub></p>
