# DataHub — PHP Native + MySQL

## Instalasi (XAMPP)
1. Salin folder `website_data_manager` ke `htdocs`.
2. Jalankan Apache dan MySQL.
3. Buka phpMyAdmin, import `schema.sql`.
4. Sesuaikan host, nama database, username, dan password pada `config.php`.
5. Buka `http://localhost/website_data_manager/seed_users.php` satu kali untuk membuat 4 akun.
6. Setelah berhasil, hapus `seed_users.php` dari server.
7. Buka `http://localhost/website_data_manager/`.

## Akun awal
- Hariadi — `adi123#`
- Saari — `papa123#`
- Ofendi — `pendi123#`
- Anton sujarwo — `siati123#`

Password disimpan sebagai hash menggunakan `password_hash()`, bukan plaintext.

## Mengisi data awal
Import data ke tabel `pmk`, `pb`, `sbk`, dan `serumpun`. Kolom yang diperlukan:
`id`, `nama`, `nik`, `tempat_lahir`, `tanggal_lahir`, `shuffle_order`.
`tanggal_lahir` memakai format `YYYY-MM-DD`. `shuffle_order` dapat diisi 0 untuk semua data.

## Fitur
- Login dengan pilihan identitas dan PHP Session.
- Tabel PMK, PB, SBK, Serumpun.
- Edit melalui modal, hapus, copy data, Down, shuffle, archive.
- `used_data` menyimpan satu baris per klik Down: identitas, tabel, ID data, nama snapshot, waktu.
- Count pada tabel adalah jumlah seluruh klik Down untuk data tersebut.
- Archive menyimpan total count sebelum data dihapus dari tabel sumber.
- `archive.php` menampilkan daftar arsip.

## Catatan penting
- Sesuaikan label tombol empat tabel di `main.php` bila urutan nama/jenis tabel berbeda.
- `archive_data` adalah tabel arsip tunggal, bukan `stuck_table_name` terpisah.
- `used_data` merupakan log per kejadian; laporan bulanan dapat dibuat dengan `GROUP BY YEAR(used_at), MONTH(used_at), user_id, data_table, data_id`.
- Untuk produksi, aktifkan HTTPS, gunakan user database dengan hak akses terbatas, lindungi file konfigurasi, dan tambahkan CSRF token serta pembatasan percobaan login.
- Data tabel utama diasumsikan memakai `id` unik dan `nik` tidak boleh duplikat saat edit.
