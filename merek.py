"""Ganti nama (dan ikon, bila ada branding/icon.png) pada kode sumber RustDesk."""
import pathlib
import re
import sys

name = sys.argv[1]
if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{2,19}", name):
    sys.exit("Nama harus 3-20 huruf/angka, tanpa spasi, diawali huruf.")

EDITS = [
    ("libs/hbb_common/src/config.rs", r'(APP_NAME: RwLock<String> = RwLock::new\(")[^"]*'),
    ("flutter/android/app/src/main/AndroidManifest.xml", r'(android:label=")RustDesk(?=")'),
    ("flutter/android/app/src/main/res/values/strings.xml", r'(<string name="app_name">)[^<]*'),
    ("flutter/windows/runner/Runner.rc", r'(VALUE "(?:ProductName|FileDescription)", ")[^"]*'),
]
for path, pattern in EDITS:
    p = pathlib.Path(path)
    text, n = re.subn(pattern, lambda m: m.group(1) + name, p.read_text(encoding="utf-8"))
    if n == 0:
        sys.exit(f"Pola tidak ditemukan di {path}; kode RustDesk mungkin sudah berubah.")
    p.write_bytes(text.encode("utf-8"))
    print(f"{path}: {n} diganti")

icon = pathlib.Path("branding/icon.png")
if icon.exists():
    from PIL import Image

    src = Image.open(icon).convert("RGBA")
    res = pathlib.Path("flutter/android/app/src/main/res")
    pngs = [pathlib.Path("res") / f for f in ("32x32.png", "64x64.png", "128x128.png", "128x128@2x.png", "icon.png")]
    pngs += res.glob("mipmap-*/ic_launcher*.png")
    for p in pngs:
        with Image.open(p) as old:
            size = old.size
        src.resize(size, Image.LANCZOS).save(p)
    for p in ("res/icon.ico", "res/tray-icon.ico", "flutter/windows/runner/resources/app_icon.ico"):
        src.resize((256, 256), Image.LANCZOS).save(p, sizes=[(s, s) for s in (16, 32, 48, 64, 128, 256)])
    print("Ikon diganti")
