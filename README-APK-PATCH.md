# PvZ Hybrid translation patch assets

This repository now contains the two replacement translation dictionaries supplied for the PvZ Hybrid 0.34.0 Indonesia APK:

- `patch-assets/spanish_to_id.json`
- `patch-assets/translation_dict.json`

Both files were parsed as JSON before being committed. Their top-level entry counts are 8,522 and 8,518 respectively.

## Patch your own local APK

The full game APK is deliberately **not** committed or published here. Use your own legally obtained APK on your computer.

1. Install Python 3, a JDK, and Android SDK Build Tools (which provide `zipalign` and `apksigner`).
2. Clone this repository.
3. Run:

```bash
python3 patch_apk.py /path/to/original.apk /path/to/PvZ_Hybrid_Indonesia_fixed.apk
```

The script checks the APK ZIP CRC, validates both JSON files, and replaces only the two requested asset entries. It then zipaligns and signs the result with a newly generated local key.

Set `APK_STOREPASS` to a strong password before running, or pass `--storepass`. Keep the generated keystore safe. Since this is a new signing key, Android will not install it as an in-place update over an APK signed with a different key; back up saves and uninstall the old app first if needed.

To create an unsigned output (not recommended for installation), add `--unsigned`.

## Important limitations

This is a file-level patch only. It does not prove or repair server-side login failures such as a `Loading Failed` message. Those require runtime logs and testing against the service. The patch script does not modify network code or other game resources.
