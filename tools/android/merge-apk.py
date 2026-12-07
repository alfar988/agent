#!/usr/bin/env python3
"""Roblox Studio Mobile - puts native libraries of other ABIs into an APK.

xbuild builds the arm64-v8a and x86_64 APKs. The 32-bit library
(armeabi-v7a, tools/android/build-lib32.sh) is merged into the arm64-v8a APK
here, which gives one universal APK that installs on 32-bit and 64-bit
phones: Android picks lib/arm64-v8a on a 64-bit system and lib/armeabi-v7a
on a 32-bit one.

    # universal: arm64-v8a (with its Mesa drivers) + armeabi-v7a
    merge-apk.py --base arm64-v8a.apk --add armeabi-v7a=dist/lib/armeabi-v7a/librustudio_android.so \\
                 --out roblox-studio-mobile-universal.apk

    # 32-bit only: the arm64-v8a libraries are dropped
    merge-apk.py --base arm64-v8a.apk --drop arm64-v8a \\
                 --add armeabi-v7a=dist/lib/armeabi-v7a/librustudio_android.so \\
                 --out roblox-studio-mobile-armeabi-v7a.apk

What it does: copies the base APK's entries (leaving out its old signature
files and the ABIs to drop), adds lib/<abi>/<file> for every --add, then
zipaligns (resources.arsc must stay uncompressed and 4-byte aligned for API
30+) and signs with apksigner (APK Signature Scheme v2/v3), because changing
an APK breaks its signature.

Signing key, in this order: --pem (a PEM with the private key and the
certificate), --key + --cert, --keystore (+ --ks-alias, --ks-pass), else
the Android debug keystore (~/.android/debug.keystore, made with keytool
when it isn't there). --no-sign stops after the zipalign step.

zipalign and apksigner come from PATH or from the newest
$ANDROID_HOME/build-tools/<version>/.
"""

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

# The JAR signature files of an earlier signing; apksigner writes its own.
OLD_SIGNATURE = re.compile(r"^META-INF/([^/]+\.(SF|RSA|DSA|EC)|MANIFEST\.MF)$", re.I)
LIB_ENTRY = re.compile(r"^lib/([^/]+)/[^/]+$")
KNOWN_ABIS = {"armeabi-v7a", "arm64-v8a", "x86", "x86_64"}
# A fixed timestamp for the entries added here: the same inputs give the
# same APK bytes (before signing).
FIXED_DATE = (2026, 1, 1, 0, 0, 0)
# Past 2 GiB a zip needs ZIP64 (Python writes it, zipalign and Android do not
# read it). A debug build carries about a gigabyte of debug info per ABI, so
# two debug ABIs in one APK end up here: merge release builds.
MAX_APK_BYTES = int(os.environ.get("MERGE_APK_MAX_BYTES", 2**31 - 1))


def die(msg):
    print(f"merge-apk: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd, **kw):
    print("merge-apk: $ " + " ".join(str(c) for c in cmd), flush=True)
    try:
        subprocess.run(cmd, check=True, **kw)
    except FileNotFoundError:
        die(f"{cmd[0]} not found")
    except subprocess.CalledProcessError as e:
        die(f"{os.path.basename(str(cmd[0]))} failed (exit {e.returncode})")


def version_key(path):
    parts = re.findall(r"\d+", os.path.basename(os.path.dirname(path)))
    return tuple(int(p) for p in parts)


def sdk_tool(name):
    """A build-tools program: on PATH, else the newest in the SDK."""
    found = shutil.which(name)
    if found:
        return found
    sdk = os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
    if sdk:
        candidates = glob.glob(os.path.join(sdk, "build-tools", "*", name))
        if candidates:
            return sorted(candidates, key=version_key)[-1]
    return None


def merge(base, adds, drops, out):
    """Writes `out` (unsigned, unaligned): base's entries + the added libraries."""
    replaced = {abi for abi, _ in adds}
    with zipfile.ZipFile(base) as zin:
        names = zin.namelist()
        if "AndroidManifest.xml" not in names:
            die(f"{base} has no AndroidManifest.xml (is it an APK?)")
        # The added libraries are stored the way the APK stores its own
        # (xbuild's release APKs deflate them, so the installer extracts them
        # to the app's native library folder).
        ref = next((zin.getinfo(n) for n in names if LIB_ENTRY.match(n) and n.endswith(".so")), None)
        compress = ref.compress_type if ref else zipfile.ZIP_DEFLATED
        kept_abis = set()
        with zipfile.ZipFile(out, "w", allowZip64=True) as zout:
            for info in zin.infolist():
                name = info.filename
                if OLD_SIGNATURE.match(name):
                    continue
                m = LIB_ENTRY.match(name)
                if m:
                    abi = m.group(1)
                    if abi in drops or abi in replaced:
                        continue
                    kept_abis.add(abi)
                copy = zipfile.ZipInfo(name, date_time=info.date_time)
                copy.compress_type = info.compress_type
                copy.external_attr = info.external_attr
                zout.writestr(copy, zin.read(info))
            for abi, path in adds:
                entry = zipfile.ZipInfo(f"lib/{abi}/{os.path.basename(path)}", date_time=FIXED_DATE)
                entry.compress_type = compress
                entry.external_attr = 0o644 << 16
                with open(path, "rb") as f:
                    zout.writestr(entry, f.read())
    abis = sorted(kept_abis | replaced)
    if not abis:
        die("the result would have no native library at all")
    return abis


def sign_args(args, work):
    """apksigner's key arguments."""
    if args.pem:
        key = os.path.join(work, "key.pem")
        cert = os.path.join(work, "cert.pem")
        run(["openssl", "pkey", "-in", args.pem, "-out", key])
        run(["openssl", "x509", "-in", args.pem, "-out", cert])
        return ["--key", key, "--cert", cert]
    if args.key and args.cert:
        return ["--key", args.key, "--cert", args.cert]
    if args.keystore:
        pw = args.ks_pass or "android"
        return ["--ks", args.keystore, "--ks-key-alias", args.ks_alias, "--ks-pass", f"pass:{pw}", "--key-pass", f"pass:{pw}"]
    # The Android debug key.
    keystore = os.path.expanduser("~/.android/debug.keystore")
    if not os.path.exists(keystore):
        os.makedirs(os.path.dirname(keystore), exist_ok=True)
        run(
            [
                "keytool", "-genkeypair", "-keystore", keystore, "-storepass", "android", "-keypass", "android",
                "-alias", "androiddebugkey", "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
                "-dname", "CN=Android Debug,O=Android,C=US",
            ]
        )
    return ["--ks", keystore, "--ks-key-alias", "androiddebugkey", "--ks-pass", "pass:android", "--key-pass", "pass:android"]


def main():
    ap = argparse.ArgumentParser(description="Merge native libraries of other ABIs into an APK.")
    ap.add_argument("--base", required=True, help="the APK to start from (xbuild's arm64-v8a APK)")
    ap.add_argument("--out", required=True, help="the APK to write")
    ap.add_argument("--add", action="append", default=[], metavar="ABI=PATH", help="a library to add as lib/ABI/<file name>")
    ap.add_argument("--drop", action="append", default=[], metavar="ABI", help="an ABI whose libraries are left out")
    ap.add_argument("--pem", help="a PEM with the signing private key and certificate")
    ap.add_argument("--key", help="the signing private key (PKCS #8, PEM or DER)")
    ap.add_argument("--cert", help="the signing certificate (X.509, PEM or DER)")
    ap.add_argument("--keystore", help="a Java keystore to sign with")
    ap.add_argument("--ks-alias", default="androiddebugkey")
    ap.add_argument("--ks-pass", default=None)
    ap.add_argument("--no-sign", action="store_true", help="stop after the merge and the zipalign (the result is not installable)")
    args = ap.parse_args()

    adds = []
    for spec in args.add:
        abi, sep, path = spec.partition("=")
        if not sep or abi not in KNOWN_ABIS:
            die(f"--add wants ABI=PATH with an ABI of {sorted(KNOWN_ABIS)}, got '{spec}'")
        if not os.path.isfile(path):
            die(f"{path} does not exist")
        adds.append((abi, path))
    for abi in args.drop:
        if abi not in KNOWN_ABIS:
            die(f"--drop: unknown ABI '{abi}'")
    if not os.path.isfile(args.base):
        die(f"{args.base} does not exist")

    zipalign = sdk_tool("zipalign")
    apksigner = None if args.no_sign else sdk_tool("apksigner")
    if not zipalign:
        die("zipalign not found (put the SDK's build-tools on PATH or set ANDROID_HOME)")
    if not args.no_sign and not apksigner:
        die("apksigner not found (put the SDK's build-tools on PATH or set ANDROID_HOME)")

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        merged = os.path.join(work, "merged.apk")
        aligned = os.path.join(work, "aligned.apk")
        abis = merge(args.base, adds, set(args.drop), merged)
        print(f"merge-apk: ABIs in the result: {', '.join(abis)}")
        size = os.path.getsize(merged)
        if size > MAX_APK_BYTES:
            die(
                f"the merged APK is {size / 1e9:.2f} GB: past 2 GiB a zip needs ZIP64, which zipalign and "
                "Android cannot read. A debug build carries about a gigabyte of debug info per ABI; "
                "merge release builds (or strip the libraries first)."
            )
        run([zipalign, "-p", "-f", "4", merged, aligned])
        run([zipalign, "-c", "-p", "4", aligned])
        if args.no_sign:
            shutil.copyfile(aligned, args.out)
        else:
            run([apksigner, "sign", *sign_args(args, work), "--out", args.out, aligned])
            run([apksigner, "verify", "--verbose", args.out])

    with zipfile.ZipFile(args.out) as z:
        for info in z.infolist():
            if info.filename.startswith("lib/") and not info.filename.endswith("/"):
                print(f"merge-apk:   {info.filename}  {info.file_size / 1e6:.1f} MB")
    print(f"merge-apk: wrote {args.out} ({os.path.getsize(args.out) / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
