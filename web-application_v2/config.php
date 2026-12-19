<?php
declare(strict_types=1);
session_start();

$DB_HOST = 'localhost';
$DB_NAME = 'data_manager';
$DB_USER = 'root';
$DB_PASS = '';

mysqli_report(MYSQLI_REPORT_ERROR | MYSQLI_REPORT_STRICT);
try {
    $conn = new mysqli($DB_HOST, $DB_USER, $DB_PASS, $DB_NAME);
    $conn->set_charset('utf8mb4');
} catch (Throwable $e) {
    http_response_code(500);
    exit('Koneksi database gagal. Periksa pengaturan config.php.');
}

function json_response(array $data, int $status = 200): never {
    http_response_code($status);
    header('Content-Type: application/json; charset=utf-8');
    echo json_encode($data, JSON_UNESCAPED_UNICODE);
    exit;
}
function require_login(): void {
    if (empty($_SESSION['user_id'])) {
        if (str_contains($_SERVER['SCRIPT_NAME'] ?? '', 'api.php')) {
            json_response(['success'=>false,'message'=>'Sesi berakhir. Silakan login kembali.'], 401);
        }
        header('Location: index.php');
        exit;
    }
}
function current_user_id(): int { return (int)($_SESSION['user_id'] ?? 0); }
function current_user_name(): string { return (string)($_SESSION['user_name'] ?? ''); }
function allowed_table(string $table): bool {
    return in_array($table, ['pmk','pb','sbk','serumpun'], true);
}
