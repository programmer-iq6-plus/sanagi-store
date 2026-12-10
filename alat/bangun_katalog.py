#!/usr/bin/env python3
# =====================================================================
# bangun_katalog.py — Bangun (dan tandatangani) katalog toko
# =====================================================================
# Membaca semua paket game bersegel di paket/*.sanagi, mengambil datanya,
# lalu menulis catalog/katalog.json. SanagiOS kelak mengunduh katalog ini,
# memeriksa tanda tangannya, lalu menampilkan daftar game di Game Store.
#
# Analogi: katalog = buku daftar menu toko. Supaya tidak ada yang memalsukan
# menu, bukunya diberi cap (tanda tangan). Tiap paket game juga sudah punya
# capnya sendiri (paket.segel) yang diperiksa SanagiOS saat memasang.
#
# Cara pakai:
#   python3 alat/bangun_katalog.py            # bangun katalog
#   python3 alat/bangun_katalog.py --tanda    # bangun + tandatangani
#                                             #   (butuh kunci rahasia toko)
# Data tiap game dibaca dari info.lua di dalam paket. Login kreator dibaca
# dari paket/<id>.json opsional: {"kreator": "login-github"}.
# =====================================================================
import datetime
import hashlib
import json
import os
import re
import sys
import zipfile

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_PAKET = os.path.join(AKAR, "paket")
KATALOG = os.path.join(AKAR, "catalog", "katalog.json")
RANAH_KATALOG = "sanagi-katalog-1"

sys.path.insert(0, os.path.join(AKAR, "alat"))
import sanagi_kripto as sk                              # noqa: E402


def _ambil(info, kunci, bawaan=None):
    """Ambil nilai string/angka sederhana dari tabel Lua info.lua."""
    m = re.search(rf'\b{kunci}\b\s*=\s*"([^"]*)"', info)        # string
    if m:
        return m.group(1)
    m = re.search(rf'\b{kunci}\b\s*=\s*(0x[0-9a-fA-F]+|\d+)', info)   # angka
    if m:
        return int(m.group(1), 0)
    return bawaan


def baca_paket(path):
    """Kembalikan dict data game dari satu paket .sanagi."""
    with zipfile.ZipFile(path) as z:
        nama = z.namelist()
        if "info.lua" not in nama or "paket.lua" not in nama:
            sys.exit(f"Berhenti: {path} bukan paket SanagiOS (tidak ada info.lua/paket.lua)")
        info = z.read("info.lua").decode("utf-8", "replace")
        surat = z.read("paket.lua").decode("utf-8", "replace")
    m = re.search(r'\bfolder\s*=\s*"([a-z0-9_]+)"', surat)
    folder = m.group(1) if m else os.path.splitext(os.path.basename(path))[0]
    with open(path, "rb") as f:
        isi = f.read()

    sidecar = os.path.splitext(path)[0] + ".json"
    kreator = ""
    if os.path.isfile(sidecar):
        with open(sidecar, encoding="utf-8") as f:
            kreator = json.load(f).get("kreator", "")

    return {
        "id": folder,
        "nama": _ambil(info, "nama", folder),
        "deskripsi": _ambil(info, "deskripsi", ""),
        "jenjang": _ambil(info, "jenjang", ""),
        "topik": _ambil(info, "topik", ""),
        "ikon_emoji": _ambil(info, "ikon_emoji", ""),
        "warna": _ambil(info, "warna", 0),
        "versi": _ambil(info, "versi", ""),
        "api": _ambil(info, "api", 0),
        "berkas": "paket/" + os.path.basename(path),
        "ukuran": len(isi),
        "sha256": hashlib.sha256(isi).hexdigest(),
        "kreator": kreator,
    }


def main():
    paket = sorted(f for f in os.listdir(DIR_PAKET) if f.endswith(".sanagi")) \
        if os.path.isdir(DIR_PAKET) else []
    game = [baca_paket(os.path.join(DIR_PAKET, f)) for f in paket]
    katalog = {
        "format": 1,
        "dibuat": datetime.date.today().isoformat(),
        "game": game,
    }
    os.makedirs(os.path.dirname(KATALOG), exist_ok=True)
    with open(KATALOG, "w", encoding="utf-8", newline="\n") as f:
        json.dump(katalog, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"Katalog dibangun: {len(game)} game -> catalog/katalog.json")

    if "--tanda" in sys.argv:
        if not sk.uji_rfc():
            sys.exit("Berhenti: uji mandiri Ed25519 GAGAL")
        from tandatangani import lokasi_kunci
        benih = sk.baca_kunci(lokasi_kunci(sys.argv))
        umum = sk.tandatangani_berkas(KATALOG, benih, RANAH_KATALOG)
        print(f"Katalog ditandatangani: catalog/katalog.json.segel (kunci {umum[:16]}...)")
    else:
        print("Belum ditandatangani. Jalankan dengan --tanda sebelum rilis.")


if __name__ == "__main__":
    main()
