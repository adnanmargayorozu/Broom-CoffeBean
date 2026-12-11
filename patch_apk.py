#!/usr/bin/env python3
"""Replace only the two translation JSON assets in a local APK."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import zipfile

TARGETS = {
    "assets/spanish_to_id.json": "patch-assets/spanish_to_id.json",
    "assets/translation_dict.json": "patch-assets/translation_dict.json",
}

def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("input_apk")
    p.add_argument("output_apk")
    p.add_argument("--unsigned", action="store_true", help="Do not zipalign/sign; output remains unsigned or retains invalidated original signature")
    p.add_argument("--keystore", default="pvz-hybrid-local.keystore")
    p.add_argument("--alias", default="pvz-hybrid")
    p.add_argument("--storepass", default=os.environ.get("APK_STOREPASS", "change-this-password"))
    args = p.parse_args()

    root = os.path.dirname(os.path.abspath(__file__))
    replacements = {}
    for target, source in TARGETS.items():
        path = os.path.join(root, source)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        replacements[target] = open(path, "rb").read()
        print(f"Validated {source}: {len(data)} top-level entries")

    if not zipfile.is_zipfile(args.input_apk):
        raise SystemExit("Input is not a valid ZIP/APK")
    with zipfile.ZipFile(args.input_apk, "r") as src:
        bad = src.testzip()
        if bad:
            raise SystemExit(f"Input APK CRC failure: {bad}")
        names = set(src.namelist())
        missing = set(TARGETS) - names
        if missing:
            raise SystemExit(f"APK missing expected entries: {sorted(missing)}")
        temp = args.output_apk + ".unsigned.tmp"
        with zipfile.ZipFile(temp, "w") as dst:
            dst.comment = src.comment
            for info in src.infolist():
                if info.filename in replacements:
                    dst.writestr(info, replacements[info.filename])
                else:
                    dst.writestr(info, src.read(info.filename))
    print("Replaced only the two requested APK entries.")

    if args.unsigned:
        shutil.move(temp, args.output_apk)
        print("Wrote unsigned APK:", args.output_apk)
        return

    zipalign = shutil.which("zipalign")
    apksigner = shutil.which("apksigner")
    keytool = shutil.which("keytool")
    if not (zipalign and apksigner and keytool):
        raise SystemExit("zipalign, apksigner and keytool must be on PATH (install Android SDK Build Tools and a JDK).")

    aligned = args.output_apk + ".aligned"
    run([zipalign, "-f", "-p", "4", temp, aligned])
    os.remove(temp)

    if not os.path.exists(args.keystore):
        run([keytool, "-genkeypair", "-v", "-keystore", args.keystore,
             "-alias", args.alias, "-keyalg", "RSA", "-keysize", "2048",
             "-validity", "10000", "-storepass", args.storepass,
             "-keypass", args.storepass, "-dname", "CN=Local APK Build"])
    run([apksigner, "sign", "--ks", args.keystore, "--ks-key-alias", args.alias,
         "--ks-pass", "pass:" + args.storepass, "--key-pass", "pass:" + args.storepass,
         "--out", args.output_apk, aligned])
    run([apksigner, "verify", "--verbose", args.output_apk])
    os.remove(aligned)
    print("Signed APK created:", args.output_apk)
    print("Keep the keystore and password safe: future updates must use the same signing key.")

if __name__ == "__main__":
    main()
