<?php
require __DIR__ . '/config.php';
$users = [
    ['Hariadi', 'adi123#'],
    ['Saari', 'papa123#'],
    ['Ofendi', 'pendi123#'],
    ['Anton sujarwo', 'siati123#'],
];
$stmt = $conn->prepare("INSERT INTO users (nama,password_hash) VALUES (?,?)
    ON DUPLICATE KEY UPDATE password_hash=VALUES(password_hash)");
foreach ($users as [$name, $password]) {
    $hash = password_hash($password, PASSWORD_DEFAULT);
    $stmt->bind_param('ss', $name, $hash);
    $stmt->execute();
}
echo 'Empat akun berhasil dibuat/diperbarui. Hapus atau lindungi seed_users.php setelah digunakan.';
