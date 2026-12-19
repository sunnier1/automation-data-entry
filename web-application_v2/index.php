<?php
require __DIR__ . '/config.php';
if (!empty($_SESSION['user_id'])) { header('Location: main.php'); exit; }
$users = [
 ['id'=>1,'name'=>'Hariadi','number'=>'01','initial'=>'H','tone'=>'blue'],
 ['id'=>2,'name'=>'Saari','number'=>'02','initial'=>'S','tone'=>'violet'],
 ['id'=>3,'name'=>'Ofendi','number'=>'03','initial'=>'O','tone'=>'orange'],
 ['id'=>4,'name'=>'Anton sujarwo','number'=>'04','initial'=>'A','tone'=>'green'],
];
?>
<!doctype html><html lang="id"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pilih Identitas | DataHub</title><link rel="stylesheet" href="assets/style.css">
</head><body class="login-body">
<main class="login-wrap">
  <div class="brand-mark">D</div>
  <p class="eyebrow">DATA MANAGEMENT SYSTEM</p>
  <h1>Selamat datang</h1>
  <p class="muted intro">Pilih identitas Anda untuk melanjutkan ke sistem.</p>
  <section class="identity-grid">
  <?php foreach($users as $u): ?>
    <button class="identity-card" data-user="<?= $u['id'] ?>" data-name="<?= htmlspecialchars($u['name'],ENT_QUOTES) ?>">
      <span class="identity-number"><?= $u['number'] ?></span>
      <span class="avatar <?= $u['tone'] ?>"><?= $u['initial'] ?></span>
      <strong><?= htmlspecialchars($u['name']) ?></strong>
      <span class="card-hint">Klik untuk masuk <span aria-hidden="true">→</span></span>
    </button>
  <?php endforeach; ?>
  </section>
  <p class="login-foot">Akses terbatas · Gunakan akun yang telah diberikan</p>
</main>

<div class="modal-backdrop" id="passwordModal" hidden>
 <section class="modal login-modal" role="dialog" aria-modal="true" aria-labelledby="modalTitle">
  <button class="modal-close" id="closeModal" aria-label="Tutup">×</button>
  <div class="modal-symbol">🔐</div><p class="eyebrow">VERIFIKASI AKUN</p>
  <h2 id="modalTitle">Masuk sebagai pengguna</h2>
  <p class="muted">Masukkan password untuk melanjutkan.</p>
  <form id="loginForm">
    <input type="hidden" name="user_id" id="userId">
    <label for="password">Password</label>
    <div class="password-field"><input type="password" name="password" id="password" placeholder="Masukkan password" required autocomplete="current-password"><button type="button" id="togglePassword">Lihat</button></div>
    <p class="form-error" id="loginError" role="alert"></p>
    <button class="btn btn-primary full" type="submit" id="loginSubmit">Masuk ke Dashboard <span>→</span></button>
  </form>
 </section>
</div>
<script src="assets/app.js"></script></body></html>
