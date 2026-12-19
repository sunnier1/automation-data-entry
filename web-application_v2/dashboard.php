
<?php
require __DIR__ . '/config.php';
require_login();

$month = (int)date('n');
$year = (int)date('Y');
?>

<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">

    <title>DataHub | Dashboard</title>

    <link rel="stylesheet" href="assets/style.css">
    <link rel="stylesheet" href="assets/dashboard.css">
</head>

<body class="app-body">

<aside class="sidebar">

    <a class="side-brand" href="main.php">
        <span class="brand-mark small">D</span>
        <span>DataHub<small>Management</small></span>
    </a>

    <nav>
        <span class="nav-caption">MENU UTAMA</span>

        <a class="nav-link" href="main.php">
            <span>▦</span> Data utama
        </a>

        <a class="nav-link active" href="dashboard.php">
            <span>▥</span> Dashboard
        </a>
    </nav>

    <div class="sidebar-bottom">
        <div class="user-mini">
            <span class="mini-avatar">
                <?= strtoupper(substr(current_user_name(),0,1)) ?>
            </span>

            <span>
                <b><?= htmlspecialchars(current_user_name()) ?></b>
                <small>Pengguna aktif</small>
            </span>
        </div>

        <a class="logout-link" href="logout.php">↪ Keluar</a>
    </div>

</aside>

<div class="sidebar-backdrop" id="sidebarBackdrop"></div>

<main class="main-area dashboard-area">

    <header class="top-header">

        <div class="header-title">

            <button type="button" id="sidebarToggle"
                    class="menu-toggle">☰</button>

            <div>
                <p class="eyebrow">WORKSPACE / ANALYTICS</p>
                <h1>Dashboard</h1>
                <p class="muted">
                    Ringkasan penggunaan dan aktivitas data DataHub.
                </p>
            </div>

        </div>

        <div class="header-user">
            <span class="status-dot"></span>
            <?= htmlspecialchars(current_user_name()) ?>
        </div>

    </header>


    <!-- FILTER BULAN DAN TAHUN -->

    <section class="dashboard-filter">

        <div>
            <h3>Periode laporan</h3>
            <p class="muted">
                Pilih bulan dan tahun untuk melihat statistik.
            </p>
        </div>

        <div class="filter-controls">

            <select id="monthFilter">
                <?php
                $months = [
                    1=>'Januari', 2=>'Februari',
                    3=>'Maret', 4=>'April',
                    5=>'Mei', 6=>'Juni',
                    7=>'Juli', 8=>'Agustus',
                    9=>'September', 10=>'Oktober',
                    11=>'November', 12=>'Desember'
                ];

                foreach ($months as $number=>$name):
                ?>
                    <option value="<?= $number ?>"
                        <?= $number===$month?'selected':'' ?>>
                        <?= $name ?>
                    </option>
                <?php endforeach; ?>
            </select>

            <select id="yearFilter">
                <?php for($y=(int)date('Y')+1; $y>=2025; $y--): ?>
                    <option value="<?= $y ?>"
                        <?= $y===$year?'selected':'' ?>>
                        <?= $y ?>
                    </option>
                <?php endfor; ?>
            </select>

            <button type="button" class="btn btn-primary"
                    id="applyPeriod">
                Terapkan
            </button>

        </div>

    </section>


    <!-- OVERVIEW CARDS -->

    <section class="dashboard-cards">

        <div class="stat-card">
            <div class="stat-icon blue-icon">▤</div>
            <p>Total penggunaan</p>
            <h2 id="totalUsage">-</h2>
            <small>Seluruh pengguna pada periode ini</small>
        </div>

        <div class="stat-card">
            <div class="stat-icon green-icon">◎</div>
            <p>Penggunaan saya</p>
            <h2 id="myUsage">-</h2>
            <small>Total aktivitas akun Anda</small>
        </div>

        <div class="stat-card">
            <div class="stat-icon purple-icon">▣</div>
            <p>NIK unik digunakan</p>
            <h2 id="uniqueNik">-</h2>
            <small>NIK berbeda yang tercatat</small>
        </div>

        <div class="stat-card">
            <div class="stat-icon red-icon">⌫</div>
            <p>Data terhapus</p>
            <h2 id="deletedTotal">-</h2>
            <small>Penghapusan oleh seluruh pengguna</small>
        </div>

    </section>


    <!-- CHARTS -->

    <section class="dashboard-charts">

        <div class="dashboard-panel">

            <div class="dashboard-panel-heading">
                <div>
                    <h3>Penggunaan berdasarkan tabel</h3>
                    <p class="muted">Total transaksi setiap kategori.</p>
                </div>
            </div>

            <div id="tableChart" class="bar-chart">
                <p class="empty-state">Memuat grafik...</p>
            </div>

        </div>


        <div class="dashboard-panel">

            <div class="dashboard-panel-heading">
                <div>
                    <h3>Penggunaan berdasarkan pengguna</h3>
                    <p class="muted">Perbandingan seluruh akun.</p>
                </div>
            </div>

            <div id="userChart" class="bar-chart">
                <p class="empty-state">Memuat grafik...</p>
            </div>

        </div>

    </section>


    <!-- MY USAGE DETAILS -->

    <section class="dashboard-panel dashboard-section">

        <div class="dashboard-panel-heading">
            <div>
                <h3>Detail penggunaan saya</h3>
                <p class="muted">
                    Data yang pernah Anda gunakan melalui tombol Down.
                </p>
            </div>
        </div>

        <div class="detail-filters">

            <select id="detailTableFilter">
                <option value="all">Semua tabel</option>
                <option value="pmk">PMK</option>
                <option value="pb">PB</option>
                <option value="serumpun">Serumpun</option>
                <option value="sbk">SBK</option>
            </select>

            <label>
                <span>Mulai</span>
                <input type="date" id="detailStart">
            </label>

            <label>
                <span>Sampai</span>
                <input type="date" id="detailEnd">
            </label>

            <button class="btn btn-primary" id="applyDetail">
                Filter
            </button>

        </div>

        <div class="table-scroll">
            <table>
                <thead>
                    <tr>
                        <th>No</th>
                        <th>Nama</th>
                        <th>NIK</th>
                        <th>Tabel</th>
                        <th>Total penggunaan</th>
                        <th>Terakhir digunakan</th>
                    </tr>
                </thead>

                <tbody id="myDetailsBody">
                    <tr>
                        <td colspan="6" class="empty-state">
                            Memuat data...
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div class="dashboard-table-footer" id="myDetailsFooter"></div>

    </section>


    <!-- DELETED HISTORY -->

    <section class="dashboard-panel dashboard-section">

        <div class="dashboard-panel-heading">
            <div>
                <h3>Riwayat penghapusan data</h3>
                <p class="muted">
                    Seluruh data yang dihapus oleh semua pengguna.
                </p>
            </div>
        </div>

        <div class="table-scroll">
            <table>
                <thead>
                    <tr>
                        <th>No</th>
                        <th>Nama</th>
                        <th>NIK</th>
                        <th>Tabel</th>
                        <th>Alasan penghapusan</th>
                        <th>Dihapus oleh</th>
                        <th>Tanggal</th>
                    </tr>
                </thead>

                <tbody id="deletedBody">
                    <tr>
                        <td colspan="7" class="empty-state">
                            Memuat data...
                        </td>
                    </tr>
                </tbody>
            </table>
        </div>

        <div class="dashboard-table-footer" id="deletedFooter"></div>

    </section>


    <footer class="page-footer">
        DataHub <span>•</span> Dashboard & Analytics
    </footer>

</main>


<script>
window.DASHBOARD_MONTH = <?= $month ?>;
window.DASHBOARD_YEAR = <?= $year ?>;
</script>

<script src="assets/dashboard.js"></script>

</body>
</html>
