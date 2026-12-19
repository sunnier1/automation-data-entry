
<?php

require __DIR__ . '/config.php';
require_login();

// Load PhpSpreadsheet
$autoload = __DIR__ . '/vendor/autoload.php';

if (!is_file($autoload)) {
    exit('PhpSpreadsheet belum terpasang. Jalankan: composer require phpoffice/phpspreadsheet');
}

require $autoload;

use PhpOffice\PhpSpreadsheet\IOFactory;
use PhpOffice\PhpSpreadsheet\Shared\Date as ExcelDate;

// Tabel tujuan yang diperbolehkan
$allowed = [
    'pmk'      => 'PMK',
    'pb'       => 'PB',
    'sbk'      => 'SBK',
    'serumpun' => 'Serumpun'
];

$selected = (string)($_POST['target_table'] ?? $_GET['table'] ?? 'pmk');

if (!isset($allowed[$selected])) {
    $selected = 'pmk';
}

$report = null;
$error = '';


// =====================================
// NORMALISASI HEADER EXCEL
// =====================================
function normalize_header(string $value): string
{
    $value = mb_strtolower(trim($value));
    $value = str_replace(
        [' ', '-', '.', '/', '\\'],
        '_',
        $value
    );

    return preg_replace('/_+/', '_', $value);
}


// =====================================
// NORMALISASI TANGGAL EXCEL
// =====================================
function normalize_excel_date($value): ?string
{
    if ($value === null || trim((string)$value) === '') {
        return null;
    }

    // Format tanggal serial Excel
    if (is_numeric($value)) {
        try {
            return ExcelDate::excelToDateTimeObject(
                (float)$value
            )->format('Y-m-d');
        } catch (Throwable $e) {
            return null;
        }
    }

    $value = trim((string)$value);

    $formats = [
        'd/m/Y',
        'd-m-Y',
        'Y-m-d',
        'm/d/Y',
        'd.m.Y'
    ];

    foreach ($formats as $format) {
        $dt = DateTime::createFromFormat('!' . $format, $value);

        if ($dt && $dt->format($format) === $value) {
            return $dt->format('Y-m-d');
        }
    }

    $timestamp = strtotime($value);

    return $timestamp ? date('Y-m-d', $timestamp) : null;
}


// =====================================
// PROSES IMPORT
// =====================================
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['import'])) {

    try {

        // Validasi file
        if (
            !isset($_FILES['excel_file']) ||
            $_FILES['excel_file']['error'] !== UPLOAD_ERR_OK
        ) {
            throw new RuntimeException(
                'File Excel belum dipilih atau gagal diunggah.'
            );
        }

        $file = $_FILES['excel_file'];

        $ext = strtolower(
            pathinfo($file['name'], PATHINFO_EXTENSION)
        );

        if (!in_array($ext, ['xls', 'xlsx', 'csv'], true)) {
            throw new RuntimeException(
                'Format file harus XLS, XLSX, atau CSV.'
            );
        }

        if ($file['size'] > 10 * 1024 * 1024) {
            throw new RuntimeException(
                'Ukuran file maksimal 10 MB.'
            );
        }

        if (!is_uploaded_file($file['tmp_name'])) {
            throw new RuntimeException(
                'Upload file tidak valid.'
            );
        }


        // Baca Excel
        $spreadsheet = IOFactory::load($file['tmp_name']);

        $sheet = $spreadsheet->getActiveSheet();

        $data = $sheet->toArray('', true, true, true);

        if (count($data) < 2) {
            throw new RuntimeException(
                'File tidak memiliki baris data.'
            );
        }


        // =====================================
        // BACA HEADER
        // =====================================
        $headerRow = array_shift($data);

        $columns = [];

        foreach ($headerRow as $columnLetter => $heading) {

            $key = normalize_header((string)$heading);

            if ($key !== '') {
                $columns[$key] = $columnLetter;
            }
        }


        // Nama header yang didukung
        $aliases = [
            'id' => [
                'id',
                'nomor_id'
            ],

            'nama' => [
                'nama',
                'name',
                'nama_lengkap'
            ],

            'nik' => [
                'nik',
                'no_nik',
                'nomor_nik'
            ],

            'tempat_lahir' => [
                'tempat_lahir',
                'tempatlahir',
                'kota_lahir'
            ],

            'tanggal_lahir' => [
                'tanggal_lahir',
                'tanggallahir',
                'tgl_lahir',
                'dob'
            ]
        ];


        $found = [];

        foreach ($aliases as $field => $names) {

            foreach ($names as $name) {

                if (isset($columns[$name])) {
                    $found[$field] = $columns[$name];
                    break;
                }
            }
        }


        // NAMA dan NIK wajib
        if (!isset($found['nama']) || !isset($found['nik'])) {

            throw new RuntimeException(
                'Header wajib tidak ditemukan. Pastikan Excel memiliki kolom NAMA dan NIK.'
            );
        }


        // =====================================
        // MULAI TRANSAKSI DATABASE
        // =====================================
        $conn->begin_transaction();

        $inserted = 0;
        $duplicates = 0;
        $skipped = 0;
        $invalid = 0;

        $hasId = isset($found['id']);


        // Query insert
        if ($hasId) {

            $sql = "
                INSERT INTO `$selected`
                (
                    id,
                    nama,
                    nik,
                    tempat_lahir,
                    tanggal_lahir,
                    shuffle_order
                )
                VALUES (?, ?, ?, ?, ?, ?)
            ";

        } else {

            $sql = "
                INSERT INTO `$selected`
                (
                    nama,
                    nik,
                    tempat_lahir,
                    tanggal_lahir,
                    shuffle_order
                )
                VALUES (?, ?, ?, ?, ?)
            ";
        }


        $stmt = $conn->prepare($sql);


        // Cek NIK duplikat
        $checkNik = $conn->prepare(
            "SELECT id FROM `$selected` WHERE nik = ? LIMIT 1"
        );


        // Cek ID duplikat
        $checkId = $conn->prepare(
            "SELECT id FROM `$selected` WHERE id = ? LIMIT 1"
        );


        // =====================================
        // LOOP DATA EXCEL
        // =====================================
        foreach ($data as $row) {

            $get = static function (string $field) use ($found, $row): string {

                return isset($found[$field])
                    ? trim((string)($row[$found[$field]] ?? ''))
                    : '';
            };


            $nama = $get('nama');

            $nik = preg_replace(
                '/\s+/',
                '',
                $get('nik')
            );


            // Baris kosong
            if ($nama === '' && $nik === '') {
                $skipped++;
                continue;
            }


            // Nama atau NIK kosong
            if ($nama === '' || $nik === '') {
                $invalid++;
                continue;
            }


            // =================================
            // CEK NIK DUPLIKAT
            // =================================
            $checkNik->bind_param('s', $nik);

            $checkNik->execute();

            if ($checkNik->get_result()->num_rows > 0) {
                $duplicates++;
                continue;
            }


            // =================================
            // CEK ID
            // =================================
            $idText = $get('id');

            $id = null;

            if ($hasId && $idText !== '') {

                if (!ctype_digit($idText) || (int)$idText < 1) {
                    $invalid++;
                    continue;
                }

                $id = (int)$idText;

                $checkId->bind_param('i', $id);

                $checkId->execute();

                if ($checkId->get_result()->num_rows > 0) {
                    $duplicates++;
                    continue;
                }
            }


            // =================================
            // DATA TAMBAHAN
            // =================================
            $tempat = $get('tempat_lahir');

            $tanggalRaw = $get('tanggal_lahir');

            $tanggal = normalize_excel_date($tanggalRaw);

            if ($tanggalRaw !== '' && $tanggal === null) {
                $invalid++;
                continue;
            }

            $shuffle = 0;


            // =================================
            // INSERT DATA
            // =================================
            if ($id !== null) {

                $stmt->bind_param(
                    'issssi',
                    $id,
                    $nama,
                    $nik,
                    $tempat,
                    $tanggal,
                    $shuffle
                );

            } else {

                $stmt->bind_param(
                    'ssssi',
                    $nama,
                    $nik,
                    $tempat,
                    $tanggal,
                    $shuffle
                );
            }


            try {

                $stmt->execute();

                $inserted++;

            } catch (mysqli_sql_exception $e) {

                if ((int)$e->getCode() === 1062) {
                    $duplicates++;
                } else {
                    throw $e;
                }
            }
        }


        // =====================================
        // CATAT RIWAYAT IMPORT
        // =====================================
        $log = $conn->prepare("
            INSERT INTO import_logs
            (
                user_id,
                target_table,
                original_filename,
                inserted_count,
                duplicate_count,
                skipped_count,
                invalid_count
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ");

        $uid = current_user_id();

        $filename = basename($file['name']);

        $log->bind_param(
            'issiiii',
            $uid,
            $selected,
            $filename,
            $inserted,
            $duplicates,
            $skipped,
            $invalid
        );

        $log->execute();


        // Simpan transaksi
        $conn->commit();


        $report = compact(
            'inserted',
            'duplicates',
            'skipped',
            'invalid'
        );


    } catch (Throwable $e) {

        try {
            $conn->rollback();
        } catch (Throwable $ignored) {
        }

        $error = $e instanceof mysqli_sql_exception
            ? 'Terjadi kesalahan database. Periksa struktur tabel dan data Excel.'
            : $e->getMessage();
    }
}
?>

<!DOCTYPE html>
<html lang="id">

<head>
    <meta charset="UTF-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <title>Import Excel | DataHub</title>

    <link rel="stylesheet" href="assets/style.css">
</head>

<body class="app-body">

<main class="archive-page">

    <a
        class="back-link"
        href="main.php?table=<?= htmlspecialchars($selected) ?>"
    >
        ← Kembali ke data utama
    </a>


    <header class="top-header">

        <div>

            <p class="eyebrow">
                DATAHUB / DATA TOOLS
            </p>

            <h1>
                Import Excel
            </h1>

            <p class="muted">
                Tambahkan data dari file Excel ke tabel yang dipilih.
            </p>

        </div>

    </header>


    <section
        class="content-panel"
        style="max-width:760px;padding:26px"
    >


        <!-- PESAN ERROR -->
        <?php if ($error !== ''): ?>

            <div class="notice notice-error">
                <?= htmlspecialchars($error) ?>
            </div>

        <?php endif; ?>


        <!-- HASIL IMPORT -->
        <?php if ($report !== null): ?>

            <div class="notice notice-success">

                <strong>
                    Import selesai.
                </strong>

                <div class="import-stats">

                    <div>
                        <b><?= $report['inserted'] ?></b>
                        <span>Berhasil</span>
                    </div>

                    <div>
                        <b><?= $report['duplicates'] ?></b>
                        <span>Duplikat</span>
                    </div>

                    <div>
                        <b><?= $report['skipped'] ?></b>
                        <span>Kosong dilewati</span>
                    </div>

                    <div>
                        <b><?= $report['invalid'] ?></b>
                        <span>Tidak valid</span>
                    </div>

                </div>

            </div>

        <?php endif; ?>


        <!-- FORM IMPORT -->
        <form
            method="POST"
            enctype="multipart/form-data"
            class="import-form"
        >

            <label for="target_table">
                Tujuan tabel
            </label>


            <select
                name="target_table"
                id="target_table"
            >

                <?php foreach ($allowed as $key => $label): ?>

                    <option
                        value="<?= $key ?>"
                        <?= $selected === $key ? 'selected' : '' ?>
                    >
                        <?= $label ?> (<?= strtoupper($key) ?>)
                    </option>

                <?php endforeach; ?>

            </select>


            <label for="excel_file">
                Pilih file Excel
            </label>


            <input
                type="file"
                id="excel_file"
                name="excel_file"
                accept=".xls,.xlsx,.csv"
                required
            >


            <p class="muted">
                Format yang didukung: XLS, XLSX, CSV.
                Maksimal 10 MB.
            </p>


            <div class="import-guidance">

                <b>
                    Header kolom yang dikenali
                </b>

                <p>
                    NAMA dan NIK wajib.
                    ID, TEMPAT_LAHIR, dan TANGGAL_LAHIR opsional.
                    Jika ID tidak disertakan, MySQL akan membuat ID otomatis.
                </p>

                <p>
                    Baris dengan NIK yang sudah ada pada tabel tujuan
                    akan dilewati. Data lama tidak akan dihapus.
                </p>

            </div>


            <button
                class="btn btn-primary"
                type="submit"
                name="import"
                value="1"
            >
                ↑ Import data
            </button>

        </form>

    </section>

</main>

</body>
</html>
