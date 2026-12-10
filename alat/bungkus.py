#!/usr/bin/env python3
# =====================================================================
# buat_paket.py — Membungkus satu folder game menjadi paket .sanagi
# =====================================================================
# Paket .sanagi = file ZIP berisi semua file game + paket.lua ("surat
# jalan") yang mencatat setiap file beserta ukuran dan sidik jari
# SHA-256-nya. SanagiOS mencocokkan semuanya sebelum memasang; satu
# byte berubah = paket ditolak.
#
# Skrip ini dipakai di proyek SanagiOS (scripts/) dan ikut dibagikan di
# kit pengembang (alat/). Karena itu komentarnya tidak menyebut kode
# internal platform.
#
# Cara pakai (Linux/WSL, hanya butuh Python 3):
#   python3 buat_paket.py folder/hitung_buah
#   python3 buat_paket.py folder/hitung_buah keluaran/hitung_buah.sanagi
# Tanpa nama keluaran: <nama_folder>.sanagi di folder saat ini.
#
# Alur:
#   1. periksa folder: ada main.lua, nama folder sah (huruf kecil, angka, _)
#   2. kumpulkan semua file (file/folder tersembunyi ".xxx" dan symlink
#      dilewati / ditolak), urutkan supaya hasilnya selalu sama
#   3. hitung ukuran + SHA-256 setiap file, tulis paket.lua
#   4. tulis ZIP: paket.lua dulu, lalu semua file (dimampatkan)
# Hanya memakai pustaka bawaan Python, tidak perlu memasang apa pun.
# =====================================================================
import hashlib
import os
import re
import sys
import zipfile

MAKS_JALUR = 200          # panjang jalur file maksimum yang diterima SanagiOS


def kumpulkan(folder):
    """Daftar jalur relatif semua file game, terurut. Symlink = berhenti."""
    hasil = []
    for akar, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for nama in sorted(files):
            if nama.startswith(".") or nama == "paket.lua":
                continue
            penuh = os.path.join(akar, nama)
            if os.path.islink(penuh):
                sys.exit(f"Berhenti: {penuh} adalah symlink (tidak boleh ada di paket)")
            rel = os.path.relpath(penuh, folder).replace(os.sep, "/")
            if len(rel) > MAKS_JALUR:
                sys.exit(f"Berhenti: nama file terlalu panjang: {rel}")
            hasil.append(rel)
    return hasil


def tulis_lua_string(s):
    """Teks sebagai string Lua yang aman (kutip dan garis miring diberi \\)."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__ or "pakai: buat_paket.py <folder_game> [keluaran.sanagi]")
    folder = sys.argv[1].rstrip("/")
    nama_folder = os.path.basename(os.path.abspath(folder))
    keluaran = sys.argv[2] if len(sys.argv) > 2 else nama_folder + ".sanagi"

    # 1. Periksa folder.
    if not re.fullmatch(r"[a-z0-9_]{1,48}", nama_folder):
        sys.exit(f"Berhenti: nama folder '{nama_folder}' harus huruf kecil, angka, atau _ (maks 48)")
    if not os.path.isfile(os.path.join(folder, "main.lua")):
        sys.exit(f"Berhenti: {folder}/main.lua tidak ada")

    # 2-3. Daftar file + surat jalan.
    berkas = kumpulkan(folder)
    baris = ["-- paket.lua: surat jalan paket SanagiOS (dibuat buat_paket.py).",
             "-- Jangan diubah manual: setiap file dicocokkan ukuran dan SHA-256-nya.",
             "return {",
             "  format = 1,",
             f"  folder = {tulis_lua_string(nama_folder)},",
             "  file = {"]
    for rel in berkas:
        with open(os.path.join(folder, rel), "rb") as f:
            isi = f.read()
        baris.append(f"    [{tulis_lua_string(rel)}] = {{ukuran = {len(isi)}, "
                     f"sha256 = \"{hashlib.sha256(isi).hexdigest()}\"}},")
    baris += ["  },", "}", ""]
    manifest = "\n".join(baris)

    # 4. Tulis ZIP.
    with zipfile.ZipFile(keluaran, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("paket.lua", manifest)
        for rel in berkas:
            z.write(os.path.join(folder, rel), rel)
    print(f"Paket dibuat: {keluaran} ({len(berkas)} file, {os.path.getsize(keluaran)} byte)")


if __name__ == "__main__":
    main()
