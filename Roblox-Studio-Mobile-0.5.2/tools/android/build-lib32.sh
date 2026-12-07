#!/bin/bash
# Roblox Studio Mobile — builds the native library for a 32-bit Android ABI.
#
#   tools/android/build-lib32.sh armeabi-v7a [release|debug]
#   tools/android/build-lib32.sh x86         [release|debug]
#
# xbuild (what builds the arm64-v8a and x86_64 APKs) only knows 64-bit
# targets, so the 32-bit library is built here with plain cargo and the
# Android NDK's clang, then tools/android/merge-apk.py puts it into an APK
# next to the 64-bit one (one universal APK for 32- and 64-bit phones).
#
# Result: dist/lib/<abi>/librustudio_android.so
#
# Needs:
#   * Rust with the target installed:
#       rustup target add armv7-linux-androideabi    (armeabi-v7a)
#       rustup target add i686-linux-android         (x86)
#   * the Android NDK (r25 or newer): ANDROID_NDK_HOME, ANDROID_NDK_ROOT or
#     ANDROID_NDK_LATEST_HOME points at it.
# Optional environment:
#   ANDROID_API   the API level the library is compiled and linked against
#                 (default 26 = manifest.yaml's min_sdk_version: a symbol
#                 newer than that is then a link error here, not a crash on
#                 an old phone)
#   STRIP=1       llvm-strip --strip-unneeded the library (smaller APK; the
#                 crash reports' function names are lost)
#   CARGO_PROFILE_RELEASE_LTO   (default: thin, as the 64-bit APK builds)
set -euo pipefail

abi="${1:-armeabi-v7a}"
profile="${2:-release}"

case "$abi" in
    armeabi-v7a)
        triple=armv7-linux-androideabi
        clang_triple=armv7a-linux-androideabi
        ;;
    x86)
        triple=i686-linux-android
        clang_triple=i686-linux-android
        ;;
    *)
        echo "build-lib32: unknown ABI '$abi' (armeabi-v7a or x86; the 64-bit ones are built by xbuild)" >&2
        exit 2
        ;;
esac
case "$profile" in
    release|debug) ;;
    *) echo "build-lib32: profile must be release or debug" >&2; exit 2 ;;
esac

here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/../.." && pwd)
cd "$root"

ndk="${ANDROID_NDK_HOME:-${ANDROID_NDK_ROOT:-${ANDROID_NDK_LATEST_HOME:-}}}"
if [ -z "$ndk" ] || [ ! -d "$ndk" ]; then
    echo "build-lib32: no Android NDK (set ANDROID_NDK_HOME)" >&2
    exit 1
fi
case "$(uname -s)" in
    Linux)  host_tag=linux-x86_64 ;;
    Darwin) host_tag=darwin-x86_64 ;;
    *) echo "build-lib32: build on Linux or macOS" >&2; exit 1 ;;
esac
bin="$ndk/toolchains/llvm/prebuilt/$host_tag/bin"
api="${ANDROID_API:-26}"
cc="$bin/${clang_triple}${api}-clang"
cxx="$bin/${clang_triple}${api}-clang++"
ar="$bin/llvm-ar"
for tool in "$cc" "$cxx" "$ar"; do
    [ -x "$tool" ] || { echo "build-lib32: $tool not found in the NDK ($ndk)" >&2; exit 1; }
done

# cargo / cc-rs read these per target (triple with '-' as '_', upper-cased
# for the linker variable).
env_triple="${triple//-/_}"
env_upper=$(echo "$env_triple" | tr '[:lower:]' '[:upper:]')
export "CC_${env_triple}=$cc"
export "CXX_${env_triple}=$cxx"
export "AR_${env_triple}=$ar"
export "CARGO_TARGET_${env_upper}_LINKER=$cc"
# (.cargo/config.toml sets this too; the Luau C++ links the NDK's static libc++.)
export "CXXSTDLIB_${env_triple}=c++_static"
export CARGO_PROFILE_RELEASE_LTO="${CARGO_PROFILE_RELEASE_LTO:-thin}"

# A Rust link doesn't bring in clang's compiler runtime (libclang_rt.builtins),
# which clang's own link would. Add it as a last resort for any helper (an
# __aeabi_* routine, say) that the C and C++ code references and Rust's
# compiler_builtins doesn't define. lld only takes an archive member for a
# symbol that is still undefined, and compiler_builtins' symbols are weak, so
# nothing is defined twice.
builtins=$("$cc" --print-libgcc-file-name 2>/dev/null || true)
if [ -n "$builtins" ] && [ -f "$builtins" ]; then
    export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=$builtins"
    echo "build-lib32: compiler runtime as a fallback: $builtins"
fi

args=(build -p rustudio-android --target "$triple")
if [ "$profile" = release ]; then
    args+=(--release)
fi
echo "build-lib32: cargo ${args[*]} (NDK ${ndk##*/}, API $api, $abi)"
cargo "${args[@]}"

lib="${CARGO_TARGET_DIR:-target}/$triple/$profile/librustudio_android.so"
[ -f "$lib" ] || { echo "build-lib32: $lib was not produced" >&2; exit 1; }

out="dist/lib/$abi"
mkdir -p "$out"
cp "$lib" "$out/librustudio_android.so"
if [ "${STRIP:-0}" = 1 ]; then
    "$bin/llvm-strip" --strip-unneeded "$out/librustudio_android.so"
fi

# A last look at what the phone's dlopen will ask for: the library must
# name only the NDK's own system libraries (the link already refused
# undefined symbols, crates/rustudio-android/build.rs).
if [ -x "$bin/llvm-readelf" ]; then
    echo "build-lib32: NEEDED libraries:"
    "$bin/llvm-readelf" -d "$out/librustudio_android.so" | grep NEEDED || true
fi
ls -l "$out/librustudio_android.so"
echo "build-lib32: $abi -> $out/librustudio_android.so"
