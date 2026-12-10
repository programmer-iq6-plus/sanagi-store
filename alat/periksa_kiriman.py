#!/usr/bin/env python3
# =====================================================================
# periksa_kiriman.py — Pemeriksa dasar kiriman game kreator
# =====================================================================
# Dipakai oleh CI (lihat .github/workflows/periksa.yml) setiap kali ada PR
# yang menambah/mengubah folder di kiriman/. Memeriksa hal-hal dasar supaya
# PR yang jelas salah langsung ketahuan tanpa menjalankan simulator:
#   - nama folder sah (huruf kecil, angka, _; maks 48)
#   - ada main.lua dan info.lua
#   - info.lua menyebut nama, versi, dan api (>= API minimum)
#   - jumlah & ukuran file wajar; tidak ada jenis file terlarang (kode biner,
#     kode C, dll.) — game hanya boleh berisi skrip Lua + aset
#
# CATATAN: ini pemeriksaan DASAR. Pemeriksaan penuh (apakah game benar-benar
# jalan, aman, dan mengikuti kontrak API) dilakukan pengurus toko dengan
# menjalankan simulator kit SanagiOS: `sanagi-simulator --periksa <folder>`.
#
# Cara pakai: python3 alat/periksa_kiriman.py kiriman/<id> [kiriman/<id> ...]
# Kode keluar 0 = semua lolos, 1 = ada yang gagal.
# =====================================================================
import os
import re
import sys

API_MINIMUM = 7                         # = GAME_API_MIN di SanagiOS (Edisi Stabil)
MAKS_FILE = 300                         # jumlah file maksimum per game
MAKS_UKURAN_FILE = 16 * 1024 * 1024     # 16 MB per file
MAKS_UKURAN_TOTAL = 64 * 1024 * 1024    # 64 MB per game
# Jenis file yang BOLEH ada di dalam game (selain ini = ditolak).
EKSTENSI_BOLEH = {
    ".lua", ".png", ".jpg", ".jpeg", ".bmp", ".gif",
    ".wav", ".ogg", ".mp3", ".mpg", ".txt", ".json", ".csv", ".md",
}


def periksa_satu(folder):
    salah = []
    nama_folder = os.path.basename(os.path.normpath(folder))
    if not re.fullmatch(r"[a-z0-9_]{1,48}", nama_folder):
        salah.append(f"nama folder '{nama_folder}' harus huruf kecil/angka/_ (maks 48)")
    if not os.path.isfile(os.path.join(folder, "main.lua")):
        salah.append("tidak ada main.lua")

    info_path = os.path.join(folder, "info.lua")
    if not os.path.isfile(info_path):
        salah.append("tidak ada info.lua")
    else:
        with open(info_path, encoding="utf-8", errors="replace") as f:
            info = f.read()
        for kunci in ("nama", "versi", "api"):
            if not re.search(rf"\b{kunci}\b\s*=", info):
                salah.append(f"info.lua tidak menyebut '{kunci}'")
        m = re.search(r"\bapi\b\s*=\s*(\d+)", info)
        if m and int(m.group(1)) < API_MINIMUM:
            salah.append(f"api = {m.group(1)}, minimum {API_MINIMUM}")

    n_file, total = 0, 0
    for akar, _, berkas in os.walk(folder):
        for nama in berkas:
            penuh = os.path.join(akar, nama)
            n_file += 1
            uk = os.path.getsize(penuh)
            total += uk
            ext = os.path.splitext(nama)[1].lower()
            if ext not in EKSTENSI_BOLEH:
                salah.append(f"jenis file tidak diperbolehkan: {os.path.relpath(penuh, folder)}")
            if uk > MAKS_UKURAN_FILE:
                salah.append(f"file terlalu besar (> 16 MB): {os.path.relpath(penuh, folder)}")
    if n_file > MAKS_FILE:
        salah.append(f"terlalu banyak file ({n_file} > {MAKS_FILE})")
    if total > MAKS_UKURAN_TOTAL:
        salah.append(f"game terlalu besar ({total // 1024 // 1024} MB > 64 MB)")
    return salah


def main():
    folder_list = [a for a in sys.argv[1:] if os.path.isdir(a)]
    if not folder_list:
        print("Tidak ada folder kiriman untuk diperiksa.")
        return 0
    gagal = 0
    for folder in folder_list:
        salah = periksa_satu(folder)
        if salah:
            gagal += 1
            print(f"✗ {folder}: {len(salah)} masalah")
            for s in salah:
                print(f"    - {s}")
        else:
            print(f"✓ {folder}: lolos pemeriksaan dasar")
    if gagal:
        print(f"\n{gagal} kiriman bermasalah. Perbaiki lalu perbarui PR.")
        return 1
    print("\nSemua kiriman lolos pemeriksaan dasar. Pengurus toko akan "
          "menjalankan simulator untuk pemeriksaan penuh.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
