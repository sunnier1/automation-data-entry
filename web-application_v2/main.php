<?php
require __DIR__ . '/config.php'; require_login();
$table = (string)($_GET['table'] ?? 'pmk');
if (!allowed_table($table)) $table='pmk';
$labels=['pmk'=>'Anton','pb'=>'Hariadi','sbk'=>'Ofendi','serumpun'=>'Saari'];
?>
<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DataHub | Main Page</title><link rel="stylesheet" href="assets/style.css"></head><body class="app-body">
<aside class="sidebar"><a class="side-brand" href="main.php"><span class="brand-mark small">D</span><span>DataHub<small>Management</small></span></a>
<nav><span class="nav-caption">MENU UTAMA</span><a class="nav-link active" href="main.php"><span>▦</span> Data utama</a><a class="nav-link" href="dashboard.php" id="dashboardButton"><span>▥</span> Dashboard </a></nav>
<div class="sidebar-bottom"><div class="user-mini"><span class="mini-avatar"><?= strtoupper(substr(current_user_name(),0,1)) ?></span><span><b><?= htmlspecialchars(current_user_name()) ?></b><small>Pengguna aktif</small></span></div><a class="logout-link" href="logout.php">↪ Keluar</a></div>
</aside>
<div class="sidebar-backdrop" id="sidebarBackdrop"></div>
<main class="main-area">
<header class="top-header">
    <div class="header-title">
        <button type="button" id="sidebarToggle" class="menu-toggle">
            ☰
        </button>

        <div>
            <p class="eyebrow">WORKSPACE / DATA</p>
            <h1>Data Management</h1>
            <p class="muted">Kelola dan catat penggunaan data Anda.</p>
        </div>
    </div>

    <div class="header-user">
        <span class="status-dot"></span>
        <?= htmlspecialchars(current_user_name()) ?>
    </div>
</header>
<section class="content-panel">
 <div class="panel-heading"><div><h2>Daftar Data</h2><p class="muted">Pilih kategori data yang ingin ditampilkan.</p></div><button class="btn btn-outline" id="shuffleButton">⤨ <span>Shuffle</span></button></div>
 <div class="top-bar"><div class="table-tabs">
 <?php foreach($labels as $key=>$label): ?><a class="table-tab <?= $table===$key?'active':'' ?>" href="?table=<?= $key ?>"><?= $label ?></a><?php endforeach; ?>
 </div><div class="table-meta">Tabel aktif: <b><?= strtoupper($table) ?></b></div></div>
 <div class="table-tools"><div class="search-box">⌕ <input id="searchInput" placeholder="Cari nama atau NIK..."></div><span id="rowCount" class="muted small-text">Memuat data...</span></div>
 <div class="table-scroll"><table><thead><tr><th>Action</th><th>No</th><th>Nama</th><th>NIK</th><th>Tempat lahir</th><th>Tanggal lahir</th><th>Copy</th><th>Down</th><th>Archive</th><th>Count</th></tr></thead><tbody id="dataBody"><tr><td colspan="10" class="empty-state">Memuat data...</td></tr></tbody></table></div>
 <div class="table-footer"><span class="muted">Count menunjukkan jumlah klik Down sepanjang waktu.</span><a href="archive.php">Lihat arsip →</a></div>
</section>
<footer class="page-footer">DataHub <span>•</span> Sistem pencatatan penggunaan data</footer>
</main>

<div class="modal-backdrop" id="editModal" hidden><section class="modal edit-modal" role="dialog" aria-modal="true" aria-labelledby="editTitle">
<button class="modal-close" data-close="editModal">×</button><p class="eyebrow">UBAH INFORMASI</p><h2 id="editTitle">Edit data</h2>
<form id="editForm"><input type="hidden" name="action" value="edit"><input type="hidden" name="table" value="<?= $table ?>"><input type="hidden" name="old_id" id="editOldId">
<div class="form-grid"><div><label>ID</label><input name="id" id="editId" type="number" required></div><div><label>Nama</label><input name="nama" id="editNama" required maxlength="150"></div><div><label>NIK</label><input name="nik" id="editNik" required maxlength="32"></div><div><label>Tempat lahir</label><input name="tempat_lahir" id="editTempat"></div><div class="full-span"><label>Tanggal lahir</label><input name="tanggal_lahir" id="editTanggal" type="date"></div></div>
<p class="form-error" id="editError"></p><div class="modal-actions"><button type="button" class="btn btn-outline" data-close="editModal">Batal</button><button class="btn btn-primary" type="submit">Simpan perubahan</button></div></form></section></div>
<div class="scroll-navigation">
    <button type="button" id="scrollTop" title="Ke bagian atas">
        ↑
    </button>

    <button type="button" id="scrollBottom" title="Ke bagian bawah">
        ↓
    </button>
</div>
<!-- ARCHIVE CONFIRMATION MODAL -->
<div class="modal-backdrop" id="archiveModal" hidden>
    <section class="modal edit-modal"
             role="dialog"
             aria-modal="true"
             aria-labelledby="archiveTitle">

        <button class="modal-close"
                type="button"
                data-close="archiveModal">×</button>

        <p class="eyebrow">KONFIRMASI ARSIP</p>

        <h2 id="archiveTitle">Arsipkan data pelanggan?</h2>

        <p class="muted">
            Data berikut akan dipindahkan dari tabel utama ke arsip.
            Data tidak akan dihapus secara permanen.
        </p>

        <div class="delete-preview">
            <div>
                <span>Nama</span>
                <b id="archiveNama">-</b>
            </div>

            <div>
                <span>NIK</span>
                <b id="archiveNik">-</b>
            </div>

            <div>
                <span>Tempat lahir</span>
                <b id="archiveTempat">-</b>
            </div>

            <div>
                <span>Tanggal lahir</span>
                <b id="archiveTanggal">-</b>
            </div>

            <div>
                <span>Tabel sumber</span>
                <b id="archiveTable">-</b>
            </div>

            <div>
                <span>Total penggunaan</span>
                <b id="archiveCount">0</b>
            </div>
        </div>

        <p id="archiveError" class="form-error"></p>

        <div class="modal-actions">

            <button type="button"
                    class="btn btn-outline"
                    data-close="archiveModal">
                Batal
            </button>

            <button type="button"
                    class="btn btn-primary"
                    id="confirmArchiveButton"
                    style="background:#c74750">
                Ya, arsipkan
            </button>

        </div>

    </section>
</div>
<!-- DELETE CONFIRMATION MODAL -->
<div class="modal-backdrop" id="deleteModal" hidden>
    <section class="modal edit-modal" role="dialog"
             aria-modal="true" aria-labelledby="deleteTitle">

        <button class="modal-close" type="button"
                data-close="deleteModal">×</button>

        <p class="eyebrow">KONFIRMASI PENGHAPUSAN</p>
        <h2 id="deleteTitle">Hapus data pelanggan?</h2>

        <p class="muted">
            Periksa informasi berikut sebelum melanjutkan.
            Data yang dihapus akan masuk ke riwayat penghapusan.
        </p>

        <div class="delete-preview">
            <div><span>Nama</span><b id="deleteNama">-</b></div>
            <div><span>NIK</span><b id="deleteNik">-</b></div>
            <div><span>Tempat lahir</span><b id="deleteTempat">-</b></div>
            <div><span>Tanggal lahir</span><b id="deleteTanggal">-</b></div>
            <div><span>Tabel sumber</span><b id="deleteTable">-</b></div>
        </div>

        <form id="deleteForm">
            <input type="hidden" id="deleteId" name="id">

            <div style="margin-top:20px">
                <label for="deleteReason">Alasan penghapusan</label>
                <select id="deleteReason" name="reason" required>
                    <option value="">Pilih alasan penghapusan</option>
                    <option>Pelanggan tidak terdaftar</option>
                    <option>Pelanggan meninggal</option>
                    <option>Pelanggan merupakan UMKM</option>
                    <option>Pelanggan harus update data</option>
                    <option>Pelanggan masih dibawah umur</option>
                    <option>Pelanggan melewati batas umur</option>
                </select>
            </div>

            <div style="margin-top:15px">
                <label for="deletePassword">
                    Password akun aktif
                </label>
                <input type="password" id="deletePassword"
                       name="password"
                       placeholder="Masukkan password Anda"
                       required autocomplete="current-password">
            </div>

            <p id="deleteError" class="form-error"></p>

            <div class="modal-actions">
                <button type="button" class="btn btn-outline"
                        data-close="deleteModal">Batal</button>

                <button type="submit" class="btn btn-primary"
                        style="background:#c74750">
                    Hapus data
                </button>
            </div>
        </form>
    </section>
</div>

<script>window.ACTIVE_TABLE=<?= json_encode($table) ?>;</script><script src="assets/main.js"></script></body></html>