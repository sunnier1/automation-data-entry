
<?php
require __DIR__ . '/config.php';
require_login();

header('Content-Type: application/json; charset=utf-8');

function dashboard_error($message, $status = 400) {
    http_response_code($status);
    json_response([
        'success' => false,
        'message' => $message
    ]);
}

function dashboard_rows($stmt) {
    $result = $stmt->get_result();
    return $result->fetch_all(MYSQLI_ASSOC);
}

$month = (int)($_GET['month'] ?? date('n'));
$year  = (int)($_GET['year'] ?? date('Y'));

if ($month < 1 || $month > 12 ||
    $year < 2020 || $year > 2100) {
    dashboard_error('Periode bulan atau tahun tidak valid.');
}

$start = sprintf('%04d-%02d-01', $year, $month);
$end = date('Y-m-d', strtotime($start . ' +1 month'));

$startDate = $_GET['start_date'] ?? $start;
$endDate   = $_GET['end_date'] ?? date('Y-m-d', strtotime($end . ' -1 day'));

$table = (string)($_GET['table'] ?? 'all');

$allowedTables = ['all', 'pmk', 'pb', 'sbk', 'serumpun'];

if (!in_array($table, $allowedTables, true)) {
    dashboard_error('Filter tabel tidak valid.');
}

if (
    !preg_match('/^\d{4}-\d{2}-\d{2}$/', $startDate) ||
    !preg_match('/^\d{4}-\d{2}-\d{2}$/', $endDate) ||
    $startDate > $endDate
) {
    dashboard_error('Rentang tanggal tidak valid.');
}

try {

    $uid = current_user_id();

    /*
    =========================================
    DATA SOURCE
    Gabungkan bulan berjalan dan histori
    =========================================
    */

    $usage = "
        (
            SELECT
                id,
                data_table,
                data_id,
                nama_snapshot,
                nik_snapshot,
                user_id,
                used_at
            FROM used_data

            UNION ALL

            SELECT
                id,
                data_table,
                data_id,
                nama_snapshot,
                nik_snapshot,
                user_id,
                used_at
            FROM historic_data
        ) u
    ";

    /*
    =========================================
    NIK LOOKUP
    Untuk transaksi lama yang belum memiliki
    nik_snapshot.
    =========================================
    */

    $nikLookup = "
        (
            SELECT source_table, source_id, nik
            FROM (
                SELECT 'pmk' AS source_table, id AS source_id, nik
                FROM pmk

                UNION ALL

                SELECT 'pb', id, nik FROM pb

                UNION ALL

                SELECT 'sbk', id, nik FROM sbk

                UNION ALL

                SELECT 'serumpun', id, nik FROM serumpun

                UNION ALL

                SELECT source_table, source_id, MAX(nik) AS nik
                FROM archive_data

                UNION ALL

                SELECT source_table, source_id, MAX(nik) AS nik
                FROM data_deleted
            ) records
            GROUP BY source_table, source_id
        ) n
    ";

    /*
    =========================================
    1. MONTHLY OVERVIEW
    =========================================
    */

    $sql = "
        SELECT
            COUNT(*) AS total_usage,

            COUNT(DISTINCT
                CASE
                    WHEN COALESCE(
                        NULLIF(u.nik_snapshot, ''),
                        n.nik
                    ) IS NOT NULL
                    AND COALESCE(
                        NULLIF(u.nik_snapshot, ''),
                        n.nik
                    ) <> ''
                    THEN COALESCE(
                        NULLIF(u.nik_snapshot, ''),
                        n.nik
                    )
                END
            ) AS unique_nik

        FROM $usage

        LEFT JOIN $nikLookup
        ON n.source_table = u.data_table
        AND n.source_id = u.data_id

        WHERE u.used_at >= ?
        AND u.used_at < ?
    ";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param('ss', $start, $end);
    $stmt->execute();

    $overview = $stmt->get_result()->fetch_assoc();

    /*
    =========================================
    2. MY USAGE
    =========================================
    */

    $sql = "
        SELECT COUNT(*) AS total
        FROM $usage
        WHERE u.user_id = ?
        AND u.used_at >= ?
        AND u.used_at < ?
    ";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param('iss', $uid, $start, $end);
    $stmt->execute();

    $myUsage = (int)$stmt->get_result()
        ->fetch_assoc()['total'];

    /*
    =========================================
    3. USAGE PER TABLE
    =========================================
    */

    $sql = "
        SELECT
            u.data_table,
            COUNT(*) AS total

        FROM $usage

        WHERE u.used_at >= ?
        AND u.used_at < ?

        GROUP BY u.data_table
    ";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param('ss', $start, $end);
    $stmt->execute();

    $tableUsage = dashboard_rows($stmt);

    /*
    =========================================
    4. USAGE PER USER
    Termasuk user dengan penggunaan nol
    =========================================
    */

    $sql = "
        SELECT
            users.id,
            users.nama,
            COUNT(u.id) AS total

        FROM users

        LEFT JOIN $usage
        ON u.user_id = users.id
        AND u.used_at >= ?
        AND u.used_at < ?

        GROUP BY users.id, users.nama
        ORDER BY total DESC, users.nama ASC
    ";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param('ss', $start, $end);
    $stmt->execute();

    $userUsage = dashboard_rows($stmt);

  
/*
=========================================
5. MY USAGE DETAILS
Rekap penggunaan berdasarkan data
=========================================
*/

$detailEnd = date(
    'Y-m-d',
    strtotime($endDate . ' +1 day')
);

$sql = "
    SELECT
        u.data_table,
        u.data_id,
        u.nama_snapshot AS nama,

        COALESCE(
            NULLIF(u.nik_snapshot, ''),
            n.nik,
            '-'
        ) AS nik,

        COUNT(*) AS total_usage,
        MAX(u.used_at) AS last_used

    FROM $usage

    LEFT JOIN $nikLookup
    ON n.source_table = u.data_table
    AND n.source_id = u.data_id

    WHERE u.user_id = ?
    AND u.used_at >= ?
    AND u.used_at < ?

    " . ($table !== 'all' ? "AND u.data_table = ? " : "") . "

    GROUP BY
        u.data_table,
        u.data_id,
        u.nama_snapshot,
        nik

    ORDER BY total_usage DESC

    LIMIT 500
";

$stmt = $conn->prepare($sql);

if ($table !== 'all') {

    $stmt->bind_param(
        'isss',
        $uid,
        $startDate,
        $detailEnd,
        $table
    );

} else {

    $stmt->bind_param(
        'iss',
        $uid,
        $startDate,
        $detailEnd
    );

}

$stmt->execute();

$myDetails = dashboard_rows($stmt);

    /*
    =========================================
    6. TOTAL DELETED DATA
    =========================================
    */

    $sql = "
        SELECT COUNT(*) AS total
        FROM data_deleted
        WHERE deleted_at >= ?
        AND deleted_at < ?
    ";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param('ss', $start, $end);
    $stmt->execute();

    $deletedTotal = (int)$stmt->get_result()
        ->fetch_assoc()['total'];

    /*
    =========================================
    7. DELETED DATA DETAILS
    Semua pengguna
    =========================================
    */

    $sql = "
        SELECT
            d.id,
            d.source_table,
            d.source_id,
            d.nama,
            d.nik,
            d.deletion_reason,
            d.deleted_by,
            COALESCE(d.deleted_by_name, u.nama) AS deleted_by_name,
            d.deleted_at

        FROM data_deleted d

        LEFT JOIN users u ON u.id = d.deleted_by

        WHERE d.deleted_at >= ?
        AND d.deleted_at < ?

        ORDER BY d.deleted_at DESC
        LIMIT 500
    ";

    $stmt = $conn->prepare($sql);
    $stmt->bind_param('ss', $start, $end);
    $stmt->execute();

    $deletedDetails = dashboard_rows($stmt);

    /*
    =========================================
    RESPONSE
    =========================================
    */

    json_response([
        'success' => true,

        'period' => [
            'month' => $month,
            'year' => $year,
            'start' => $start,
            'end' => date(
                'Y-m-d',
                strtotime($end . ' -1 day')
            )
        ],

        'overview' => [
            'total_usage' => (int)$overview['total_usage'],
            'unique_nik' => (int)$overview['unique_nik'],
            'my_usage' => $myUsage,
            'deleted_total' => $deletedTotal
        ],

        'table_usage' => $tableUsage,
        'user_usage' => $userUsage,
        'my_details' => $myDetails,
        'deleted_details' => $deletedDetails
    ]);

} catch (Throwable $e) {

    error_log('Dashboard error: ' . $e->getMessage());

    dashboard_error(
        'Gagal memuat Dashboard. Periksa konfigurasi database.',
        500
    );
}
