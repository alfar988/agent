<p align="center">
  <img src="assets/icons/rustudio-256.png" width="128" alt="Ikon Roblox Studio Mobile">
</p>

<h1 align="center">Roblox Studio Mobile</h1>

<p align="center">
  <b>Roblox Studio native untuk ponsel dan tablet Android, mendukung 32-bit dan 64-bit.</b><br>
  Buka, edit, dan uji place Roblox lewat layar sentuh, dengan Luau, fisika, dan rendering yang sungguhan. Tanpa Wine, tanpa emulator.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Android-8.0%2B-3DDC84?logo=android&logoColor=white" alt="Android 8.0+">
  <img src="https://img.shields.io/badge/ABI-armeabi--v7a%20%C2%B7%20arm64--v8a%20%C2%B7%20x86__64-7C5CFF" alt="ABI">
  <img src="https://img.shields.io/badge/Rust-1.95%2B-DEA584?logo=rust&logoColor=white" alt="Rust 1.95+">
  <img src="https://img.shields.io/badge/Lisensi-MIT%20OR%20Apache--2.0-2B7BFF" alt="Lisensi">
  <img src="https://img.shields.io/badge/Developer-alfar988-7C5CFF" alt="Developer: alfar988">
</p>

<p align="center">
  <a href="README.md">English</a> · Bahasa Indonesia
</p>

---

## Ringkasan

Roblox Studio Mobile adalah editor place lengkap yang berjalan sebagai aplikasi
Android biasa. Aplikasi ini membaca dan menulis place `.rbxl` / `.rbxlx` dan
model `.rbxm` / `.rbxmx`, menjalankannya dengan Luau VM asli, dan seluruh editor
dikendalikan dengan jari: ketuk, tahan untuk menyeret, kamera dua jari, tekan
lama untuk menu, serta keyboard layar dengan bilah Cut / Copy / Paste sendiri.

Aplikasi ini dibuat dengan Rust di atas mesin sumber terbuka
[rustudio](https://github.com/rippelz/rustudio) dan dikembangkan oleh
**alfar988**, dengan antarmuka baru, identitas baru, serta dukungan perangkat
32-bit (`armeabi-v7a`) di samping 64-bit. Lihat [Perbedaan dari upstream](#perbedaan-dari-upstream).

## Fitur utama

- **Editor lengkap di ponsel.** Explorer, Properties, Output, editor skrip
  dengan pelengkapan Luau, alat move / scale / rotate, kuas terrain, panel
  pop-out, undo / redo, dan menu ala Studio.
- **Play dan Run.** Server dan klien terpisah, remote, fisika mengikuti solver
  Studio, karakter R15 / R6, suara, tween, GUI 2D dan 3D, dan kontrol sentuh
  bawaan game.
- **Luau sungguhan.** Luau VM dengan sebagian besar API engine yang dipakai game
  nyata ([yang belum ada](docs/ENGINE-GAPS.md)). Kode native (`--!native`) di 64-bit.
- **Rendering modern.** wgpu di Vulkan dengan cadangan OpenGL ES; pencahayaan,
  bayangan, langit, atmosfer, material, mesh, dan terrain. Kualitas grafis
  Automatic menyesuaikan diri dengan waktu per frame perangkat.
- **32-bit dan 64-bit.** Satu APK universal terpasang di perangkat
  `armeabi-v7a` dan `arm64-v8a`; Android memilih pustaka yang tepat.
- **File dan place Anda.** Buka dari folder aplikasi, dari aplikasi File mana
  pun ("Buka dengan"), atau dari Roblox saat masuk akun. Folder proyek
  Rojo / Argon dan File Sync didukung.
- **Akun Roblox (opsional).** Buka, simpan, dan publikasikan place Anda, pakai
  Toolbox, muat aset dan avatar, DataStore, dan Team Create.
- **Plugin dan MCP.** Plugin Studio berjalan di editor, dan server MCP
  memungkinkan agen AI membaca dan mengedit place yang terbuka.

## Perangkat yang didukung

| ABI | Perangkat | Catatan |
|---|---|---|
| `arm64-v8a` | Ponsel dan tablet 64-bit | Kode native Luau; pilihan driver Mesa Turnip / PanVK untuk GPU Snapdragon (Adreno) dan Mali |
| `armeabi-v7a` | Ponsel dan tablet 32-bit, dan ponsel 64-bit yang memakai Android 32-bit | Luau berjalan sebagai interpreter (tanpa kode native di 32-bit); cache tekstur lebih kecil; memakai driver GPU bawaan perangkat |
| `x86_64` | Emulator Android | untuk pengembangan |

Membutuhkan **Android 8.0 (API 26) atau lebih baru** dan GPU dengan Vulkan 1.0
atau OpenGL ES 3.0 (semua perangkat Android 8.0+ memiliki yang terakhir).

## Unduh dan pasang

Unduh APK dari halaman **Releases** repositori ini:

| File | Pakai bila |
|---|---|
| `RobloxStudioMobile-universal.apk` | **Disarankan.** Berjalan di perangkat 32-bit dan 64-bit. |
| `RobloxStudioMobile-arm64-v8a.apk` | Hanya untuk perangkat 64-bit (unduhan lebih kecil). |
| `RobloxStudioMobile-armeabi-v7a.apk` | Hanya untuk perangkat 32-bit (unduhan lebih kecil). |
| `RobloxStudioMobile-x86_64.apk` | Emulator Android. |

`SHA256SUMS-android` berisi checksum tiap file. Buka APK di perangkat dan izinkan
*Pasang aplikasi tidak dikenal* untuk browser atau aplikasi File Anda, atau
pakai adb:

```sh
adb install -r RobloxStudioMobile-universal.apk
```

Tidak tahu ABI perangkat Anda? `adb shell getprop ro.product.cpu.abilist`
menampilkannya.

### Peluncuran pertama

1. Buka **Roblox Studio Mobile**. Layar Home menampilkan template; ketuk
   **New Experience** untuk Baseplate, atau buka place dari file.
2. **Play** pertama mengunduh konten bawaan Roblox Studio (karakter default,
   skrip pemain, font; sekitar 60 MB) dari CDN resmi Roblox.
3. Opsional: masuk lewat tombol akun untuk membuka place dan aset Anda sendiri.
   Semua hal lain berfungsi tanpa masuk akun.

Place disimpan di folder aplikasi, `Android/data/dev.alfar988.robloxstudiomobile/files`.
Laporan crash dan log dapat disalin ke `Download/rustudio/` lewat
**Help > Copy Logs to Download**.

## Perbedaan dari upstream

Roblox Studio Mobile 0.5.2 adalah fork dari rustudio 0.5.2 dengan:

- **Antarmuka baru.** Tema "Midnight" (panel biru-hitam, aksen violet, sudut
  membulat, dan bayangan lembut), layar Home yang didesain ulang dengan banner
  dan kartu lebih membulat, serta ikon aplikasi orisinal yang baru.
- **Identitas baru.** Nama aplikasi, package id (`dev.alfar988.robloxstudiomobile`),
  judul jendela, jendela About, dan dokumentasi.
- **Dukungan 32-bit.** Build pustaka untuk `armeabi-v7a` (dan `x86`), APK
  universal, dan perubahan yang dibutuhkan 32-bit: generator kode native Luau
  (hanya 64-bit) diganti stub, ukuran cache disesuaikan dengan ruang alamat
  32-bit, dan pustaka di-link terhadap level API minimum. Rinciannya ada di
  [docs/ANDROID.md](docs/ANDROID.md#32-bit-devices-armeabi-v7a-x86).

Build 32-bit ini baru. Jika ada yang tidak berjalan baik di perangkat Anda,
buka issue dengan model perangkat, versi Android, ABI, dan laporan crash.

## Build dari source

Anda membutuhkan Rust 1.95 atau lebih baru, Android NDK (r25 atau lebih baru),
dan untuk pengemasan APK, build-tools Android SDK (`zipalign`, `apksigner`)
beserta JDK.

```sh
git clone <URL repositori ini>
cd <folder hasil clone>

# APK 64-bit, dibuat dengan xbuild
rustup target add aarch64-linux-android x86_64-linux-android
cargo install --git https://github.com/rust-mobile/xbuild \
  --rev e67b501cbe0e9ca5436c223aa7ec0fe5e27544d1 xbuild
tools/android/fetch-turnip.sh                      # opsional: driver Mesa untuk APK arm64
x build -p rustudio-android --platform android --arch arm64 --format apk --release

# pustaka 32-bit (xbuild hanya mengenal ABI 64-bit), lalu satu APK universal
rustup target add armv7-linux-androideabi
export ANDROID_NDK_HOME=/path/ke/android-ndk
tools/android/build-lib32.sh armeabi-v7a release
python3 tools/android/merge-apk.py \
  --base target/x/release/android/rustudio-android.apk \
  --add armeabi-v7a=dist/lib/armeabi-v7a/librustudio_android.so \
  --out dist/roblox-studio-mobile-universal.apk
```

GitHub Actions membangun semuanya pada setiap push (`.github/workflows/android.yml`)
dan melampirkan APK ke release ketika Anda mendorong tag `v*`. Kunci tanda tangan
dapat diberikan lewat secret `ANDROID_SIGNING_PEM`; tanpa itu dipakai kunci debug.

Build desktop (Linux, Windows, macOS) tetap bisa dipakai untuk pengembangan:

```sh
cargo build --release
./target/release/rustudio my_place.rbxl
```

## Struktur repositori

| Path | Isi |
|---|---|
| `src/` | Editor (UI, panel, layar Home) dan glue Android di `src/android/` |
| `crates/` | Engine, core, renderer, fisika, jaringan, akun, dan `cdylib` Android |
| `vendor/` | Crate upstream yang dipatch (Luau, mlua, egui, rapier, ...) |
| `tools/android/` | `build-lib32.sh`, `merge-apk.py`, `fetch-turnip.sh`, `build-dex.sh` |
| `tools/icons/` | `generate.py`, yang menggambar set ikon aplikasi |
| `docs/` | Dokumentasi pengembang |

## Dokumentasi

- [ANDROID.md](docs/ANDROID.md): aplikasi Android: membangun APK, perangkat 32-bit, input sentuh, keyboard layar, grafis di ponsel
- [DEVELOPING.md](docs/DEVELOPING.md): tata letak workspace, opsi baris perintah, dan tes
- [ENGINE-GAPS.md](docs/ENGINE-GAPS.md): API engine yang masih belum ada
- [AUTH.md](docs/AUTH.md): masuk akun
- [TEAMCREATE.md](docs/TEAMCREATE.md): Team Create
- [PROFILING.md](docs/PROFILING.md): tangkapan profiler

## Kredit

Roblox Studio Mobile dikembangkan oleh **alfar988**.

Dibangun di atas [rustudio](https://github.com/rippelz/rustudio) (MIT OR
Apache-2.0, © kontributor rustudio) dan proyek sumber terbuka lain termasuk
[egui](https://github.com/emilk/egui), [wgpu](https://github.com/gfx-rs/wgpu),
[Luau](https://github.com/luau-lang/luau) dengan [mlua](https://github.com/mlua-rs/mlua),
[rapier](https://rapier.rs), [rbx-dom](https://github.com/rojo-rbx/rbx-dom),
[Mesa](https://www.mesa3d.org) Turnip / PanVK, libadrenotools, [xbuild](https://github.com/rust-mobile/xbuild)
dan [Tabler Icons](https://tabler.io/icons). Lihat [CREDITS.md](CREDITS.md).

## Tidak berafiliasi dengan Roblox

Roblox Studio Mobile adalah proyek independen. Proyek ini tidak dibuat, didukung,
atau disokong oleh Roblox Corporation. "Roblox" dan "Roblox Studio" adalah merek
dagang Roblox Corporation, dipakai di sini hanya untuk menyebut apa yang
didukung aplikasi ini.

Repositori ini tidak mendistribusikan ulang Roblox Studio maupun kontennya.
Konten bawaan Studio diunduh dari CDN resmi Roblox ke perangkat Anda pada
Play pertama.

## Lisensi

MIT OR Apache-2.0, sesuai pilihan Anda ([LICENSE-MIT](LICENSE-MIT),
[LICENSE-APACHE](LICENSE-APACHE)). Crate di `vendor/` tetap memakai lisensinya masing-masing.

<p align="center"><sub>Roblox Studio Mobile · oleh alfar988</sub></p>
