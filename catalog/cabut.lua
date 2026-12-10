-- cabut.lua: daftar game yang DICABUT (revocation) dari toko SanagiOS.
-- Jangan diubah manual: ikut ditandatangani (catalog/cabut.lua.segel).
-- SanagiOS menolak memasang / menyembunyikan game yang id+versinya ada di
-- sini, walau segelnya sah. Dipakai bila sebuah game ternyata bermasalah
-- setelah terlanjur dirilis. Kosongkan (dicabut = {}) berarti tidak ada
-- yang dicabut.
return {
  format = 1,
  dibuat = "2026-12-11",
  dicabut = {
    -- { id = "nama_game", versi = "1.0.0", alasan = "penjelasan singkat" },
  },
}
