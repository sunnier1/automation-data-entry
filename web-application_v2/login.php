<?php
require __DIR__ . '/config.php';
if ($_SERVER['REQUEST_METHOD'] !== 'POST') json_response(['success'=>false,'message'=>'Metode tidak diizinkan.'],405);
$userId = filter_input(INPUT_POST, 'user_id', FILTER_VALIDATE_INT);
$password = (string)($_POST['password'] ?? '');
if (!$userId || $password === '') json_response(['success'=>false,'message'=>'Identitas dan password wajib diisi.'],422);
$stmt = $conn->prepare('SELECT id,nama,password_hash FROM users WHERE id=?');
$stmt->bind_param('i',$userId); $stmt->execute();
$user = $stmt->get_result()->fetch_assoc();
if (!$user || !password_verify($password,$user['password_hash'])) {
    json_response(['success'=>false,'message'=>'Password salah. Silakan coba kembali.'],401);
}
session_regenerate_id(true);
$_SESSION['user_id']=(int)$user['id'];
$_SESSION['user_name']=$user['nama'];
json_response(['success'=>true,'redirect'=>'main.php']);
